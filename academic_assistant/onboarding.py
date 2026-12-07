"""Guided setup state and write-only calendar connection, outside Git."""
import json
import os
import threading
import uuid
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler,build_opener
from .profile import data_directory,load_profile
from . import calendar_feed,materials,drive_sync,google_connection

_LOCK=threading.RLock()

class SetupError(ValueError): pass

def _path():return data_directory()/'onboarding.json'

def status():
    with _LOCK:
        p=_path()
        if not p.exists():return {'complete':False,'step':1}
        if p.is_symlink():raise SetupError('Setup could not be loaded safely.')
        value=json.loads(p.read_text())
        return {'complete':bool(value.get('complete')),'step':max(1,min(5,int(value.get('step',1))))}

def save(step=None,complete=False):
    with _LOCK:
        current=status()
        if step is not None:
            if type(step) is not int or not 1<=step<=5:raise SetupError('Choose a setup step.')
            if step>1 and not load_profile():raise SetupError('Save your goals before connecting sources.')
            current['step']=step
        if complete:
            if not load_profile():raise SetupError('Save your goals first.')
            current.update(complete=True,step=5)
        p=_path();p.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        tmp=p.with_name('onboarding-'+uuid.uuid4().hex+'.tmp')
        fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'w') as f:json.dump(current,f)
        tmp.replace(p)
        return current

def validate_calendar_link(value):
    if not isinstance(value,str) or not value.strip() or len(value)>8192:raise SetupError('Paste your Brightspace calendar subscription link.')
    value=value.strip()
    if any(c in value for c in '\r\n\x00'):raise SetupError('Paste one calendar link, without extra lines.')
    if value.lower().startswith('webcal://'):value='https://'+value[9:]
    try:
        url=urlsplit(value)
        if url.scheme!='https' or url.hostname!='brightspace.nyu.edu' or url.port not in (None,443) or url.username or url.password or url.fragment or not url.path.startswith('/d2l/'):
            raise ValueError()
    except ValueError:raise SetupError('Use the calendar subscription link from NYU Brightspace, not a course homepage or another website.') from None
    if '/calendar/' not in url.path.lower():raise SetupError('This looks like a course link. Open Calendar → Subscribe in Brightspace and copy the subscription link.')
    return value

class _NYURedirect(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        validate_calendar_link(newurl)
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def _store_calendar_link(url):
    p=data_directory()/'secrets.env';p.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    if p.is_symlink():raise SetupError('The local connection settings could not be saved safely.')
    old=p.read_text() if p.exists() else ''
    lines=[line for line in old.splitlines() if line.partition('=')[0].strip()!=calendar_feed.FEED_ENV]
    lines.append(calendar_feed.FEED_ENV+'='+url)
    tmp=p.with_name('connection-'+uuid.uuid4().hex+'.tmp')
    fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'w') as f:f.write('\n'.join(lines)+'\n')
    tmp.replace(p)
    os.environ[calendar_feed.FEED_ENV]=url

def connect_calendar(value,opener=None):
    url=validate_calendar_link(value)
    try:
        text=calendar_feed.fetch_feed(url,opener=opener or build_opener(_NYURedirect()).open)
        result=calendar_feed.import_calendar(text,'brightspace',estimate_effort=False)
        materials.calendar_courses(result['items'])
        with _LOCK:_store_calendar_link(url)
        result['connected']=True
        return result
    except (calendar_feed.CalendarError,OSError,ValueError):
        raise SetupError('We couldn’t import this calendar. Check that Calendar subscription is enabled, copy a fresh link and try again. You can also import a calendar file or continue without connecting.') from None

def drive_setup_status():
    status=drive_sync.status();key=data_directory()/'drive_service_account.json'
    status['google']=google_connection.status()
    status['app_ready']=status['google']['authorized']
    status['sharing_email']=None
    if key.exists() and not key.is_symlink():
        try:
            info=json.loads(key.read_text())
            email=info.get('client_email','')
            if info.get('type')=='service_account' and email.endswith('.gserviceaccount.com'):
                status['app_ready']=True;status['sharing_email']=email
        except (ValueError,OSError):pass
    return status

def configure_drive_folder(link):
    if not isinstance(link,str) or len(link)>1000:raise SetupError('Paste the link to your dedicated transcript folder.')
    if not drive_setup_status()['app_ready']:raise SetupError('Google Drive setup is not ready on this computer. Ask the app owner to finish the connection, or continue without Drive for now.')
    try:
        drive_sync.configure(link.strip())
        return drive_sync.sync()
    except (drive_sync.DriveError,OSError):
        raise SetupError('We couldn’t read the transcript folder. Check that it is shared as Viewer with the address shown, then try again. Your last saved notes are kept.') from None
