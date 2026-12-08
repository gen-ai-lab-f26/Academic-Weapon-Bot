"""Student-owned Google scheduler pairing; no project-owner account or mail key."""
import hashlib
import json
import os
import re
import secrets
import threading
import uuid
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request,build_opener,HTTPRedirectHandler
from .profile import data_directory

_LOCK=threading.RLock()
class StudentReminderError(ValueError):pass

def _path():return data_directory()/'student_reminders.json'
def _load():
    p=_path()
    if p.is_symlink() or p.exists() and p.stat().st_size>20000:raise StudentReminderError('Invalid private reminder connection.')
    return json.loads(p.read_text()) if p.exists() else {}
def _save(row):
    p=_path();p.parent.mkdir(parents=True,exist_ok=True,mode=0o700);tmp=p.with_name('student-reminder-'+uuid.uuid4().hex+'.tmp')
    try:
        fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'w') as f:json.dump(row,f)
        tmp.replace(p)
    finally:tmp.unlink(missing_ok=True)
def prepare():
    with _LOCK:
        row=_load()
        if not row.get('key'):row['key']=secrets.token_urlsafe(32);_save(row)
        text=(Path(__file__).parent.parent/'student-notifications'/'Code.gs').read_text()
        return {'script':text.replace('__PAIRING_KEY__',row['key'])}
def _url(value):
    if not isinstance(value,str) or not re.fullmatch(r'https://script\.google\.com/macros/s/[-_A-Za-z0-9]{20,}/exec',value):raise StudentReminderError('Paste your deployed Google web-app URL ending in /exec.')
    return value
class GoogleRedirect(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        target=urlsplit(newurl)
        if code not in (302,303) or target.scheme!='https' or target.hostname!='script.googleusercontent.com' or target.username or target.password or target.port not in (None,443):
            raise StudentReminderError('Google did not confirm access. Deploy your own script as a web app executing as you, with endpoint access Anyone. The private pairing key protects every sync.')
        # ContentService redirects to a Google response document. Never forward the POST/key.
        return Request(newurl,headers={'Accept':'application/json'},method='GET')
def _request(action,body=None,row=None):
    row=row or _load()
    if not row.get('key') or not row.get('url'):raise StudentReminderError('Connect your own Google reminder script first.')
    data=json.dumps({'action':action,'key':row['key'],**(body or {})}).encode()
    try:
        req=Request(_url(row['url']),data=data,headers={'Content-Type':'application/json'},method='POST')
        with build_opener(GoogleRedirect()).open(req,timeout=25) as response:
            raw=response.read(30001)
        if len(raw)>30000:raise ValueError()
        result=json.loads(raw)
        if not isinstance(result,dict) or result.get('error'):raise ValueError()
        expected=hashlib.sha256(row['key'].encode()).digest()
        import base64
        if result.get('installation')!=base64.urlsafe_b64encode(expected).decode().rstrip('=')[:16]:raise ValueError()
        if result.get('service')!='student-owned-google':raise ValueError()
        return result
    except StudentReminderError:raise
    except Exception:raise StudentReminderError('Google did not confirm the action. Check deployment, authorization, quota and delivery status before retrying a test.') from None

def status():
    with _LOCK:r=_load()
    return {k:r.get(k) for k in ('connected','email','enabled','last_synced_at','error','deliveries','sync_pending','unsubscribed','test_pending')}
def _remember(result,**extra):
    with _LOCK:
        row=_load()
        for k in ('email','enabled','last_synced_at','error','deliveries','unsubscribed','test_pending'):
            if k in result:row[k]=result[k]
        row.update(extra);_save(row)
    return status()
def connect(url):
    from . import notifications
    with _LOCK:row=_load()
    row['url']=_url(url);result=_request('status',row=row)
    address=result.get('email','')
    if not re.fullmatch(r'[^\s<>@,;]+@[^\s<>@,;]+\.[A-Za-z]{2,}',address):raise StudentReminderError('Google did not identify your sending account.')
    expected=notifications.preferences()['email']
    if expected and expected.casefold()!=address.casefold():raise StudentReminderError('The script belongs to another email address. Use the same Google account as your notification email, or change that preference first.')
    with _LOCK:_save(row)
    notifications.preferences({'email':address,'delivery':'student'})
    return _remember(result,connected=True)
def push(calendar,force=False,reactivate=False):
    from . import notifications,hosted_reminders
    with _LOCK:row=_load()
    if not row.get('connected'):return {'synced':False,'reason':'not_connected'}
    prefs=notifications.preferences()
    if prefs['delivery']=='student' and prefs['email'].casefold()!=(row.get('email') or '').casefold():raise StudentReminderError('The notification email does not match the connected Google account.')
    value=hosted_reminders.snapshot(calendar)
    if notifications.preferences()['delivery']!='student':value['preferences']['enabled']=False
    fingerprint=hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()
    if not force and row.get('snapshot_hash')==fingerprint:return {'synced':False,'reason':'unchanged'}
    try:result=_request('sync',{'snapshot':value,'reactivate':reactivate})
    except StudentReminderError:
        _remember({},sync_pending=True);raise
    _remember(result,snapshot_hash=fingerprint,sync_pending=False)
    if result.get('unsubscribed'):notifications.preferences({'enabled':False})
    return result

def refresh():return _remember(_request('status'))
def test(calendar,consent=False):
    from . import notifications
    if consent is not True or notifications.preferences()['delivery']!='student' or not notifications.preferences()['enabled']:raise StudentReminderError('Enable student-owned reminders and confirm the test first.')
    push(calendar,force=True)
    return _remember(_request('test',{'consent':True,'request_id':uuid.uuid4().hex}))
def disconnect():
    from . import notifications
    notifications.preferences({'enabled':False})
    try:result=_request('off')
    except StudentReminderError:
        _remember({},sync_pending=True);raise
    _remember(result,connected=False,sync_pending=False)
    return status()
