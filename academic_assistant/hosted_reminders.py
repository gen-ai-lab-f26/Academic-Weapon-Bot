"""Minimal reminder sync to the hosted service. No documents, transcripts or AI keys."""
import hashlib
import ipaddress
import json
import os
import secrets
import threading
import uuid
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.parse import urlsplit
from urllib.error import HTTPError
from .profile import data_directory
from . import materials
_LOCK=threading.RLock()
DEFAULT_URL='https://academic-weapon-reminders-jacobobustos54-4784.vercel.app'  # Filled with the verified production URL at deployment, or use AW_REMINDER_SERVICE_URL.
class HostedError(ValueError):pass
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

def _path():return data_directory()/'hosted_reminders.json'
def _load():
    p=_path()
    if not p.exists():return {}
    if p.is_symlink() or p.stat().st_size>20000:raise HostedError('Invalid hosted reminder settings.')
    return json.loads(p.read_text())
def _save(value):
    p=_path();p.parent.mkdir(parents=True,exist_ok=True,mode=0o700);tmp=p.with_name('reminder-'+uuid.uuid4().hex+'.tmp')
    fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'w') as f:json.dump(value,f)
    tmp.replace(p)
def service_url():
    value=os.environ.get('AW_REMINDER_SERVICE_URL') or DEFAULT_URL
    parsed=urlsplit(value)
    if parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment or parsed.path not in ('','/') or parsed.port not in (None,443):raise HostedError('The hosted reminder service URL is not configured.')
    try:address=ipaddress.ip_address(parsed.hostname)
    except ValueError:address=None
    if address is not None:raise HostedError('Use a public HTTPS service hostname.')
    if parsed.hostname in ('localhost','localhost.localdomain') or parsed.hostname.endswith('.local'):raise HostedError('Use a public HTTPS service hostname.')
    return value.rstrip('/')
def status():
    with _LOCK:r=_load()
    try:url=service_url()
    except HostedError:url=None
    return dict(configured=bool(url),verified=bool(r.get('verified')),enabled=bool(r.get('enabled')),scheduler_state=r.get('scheduler_state','not_connected'),next_send_at=r.get('next_send_at'),last_synced_at=r.get('last_synced_at'),error=r.get('error'),deliveries=r.get('deliveries',[]),service_url=url)
def _request(action,body=None,opener=None):
    with _LOCK:
        r=_load();url=service_url()
        if r.get('url') and r['url']!=url:r={}
        if not r.get('token'):r.update(token=secrets.token_urlsafe(32),url=url);_save(r)
        token=r['token']
    req=Request(url+'/api/reminders',data=json.dumps(dict(action=action,**(body or {}))).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'},method='POST')
    try:
        with (opener or build_opener(NoRedirect()).open)(req,timeout=20) as response:
            raw=response.read(100000);result=json.loads(raw)
    except HTTPError as exc:
        message='Hosting access protection blocked the app connection. The app owner must finish service-access setup.' if exc.code in (301,302,303,307,308,401) else 'Hosted reminders could not complete this action.'
        try:
            body=json.loads(exc.read(10000))
            if isinstance(body,dict) and isinstance(body.get('error'),str):message=body['error']
        except (ValueError,AttributeError,TypeError):pass
        with _LOCK:r=_load();r['error']=message;_save(r)
        raise HostedError(message) from None
    except (OSError,ValueError):
        message='Could not confirm hosted reminder sync. Your saved settings are kept; retry Sync reminders.'
        with _LOCK:r=_load();r['error']=message;_save(r)
        raise HostedError(message) from None
    with _LOCK:
        r=_load()
        for key in ('verified','enabled','scheduler_state','next_send_at','last_synced_at','error','deliveries'):
            if key in result:r[key]=result[key]
        if 'error' not in result:r['error']=None
        _save(r)
    if result.get('unsubscribed'):
        from .notifications import preferences
        preferences({'enabled':False})
    return result

def connect():
    from .notifications import preferences
    p=preferences()
    if not p['enabled'] or p['delivery']!='hosted' or not p['email']:raise HostedError('Save your email, turn reminders on and choose Always-on hosted first.')
    return _request('enroll',{'email':p['email']})
def verify(code,calendar):
    result=_request('verify',{'code':code})
    if result.get('verified'):push(calendar,force=True)
    return status()
def snapshot(calendar):
    from .notifications import preferences,event_key,_store
    from .study_coach import source_updates
    p=preferences();lib=materials.library();courses={c['id']:c['name'] for c in lib['courses']};names={n.casefold() for n in courses.values()}
    with materials._LOCK:r=_store(materials._load())
    done=set(r['completed']);items=[]
    for i in calendar.get('items',[]):
        if i.get('course','').casefold() not in names or event_key(i) in done:continue
        items.append(dict(key=event_key(i),title=i['title'][:200],course=i['course'][:120],due_at=i['due_at'],all_day=bool(i.get('all_day') or i.get('time_provided') is False),conflict=bool(i.get('deadline_conflict')),category=i.get('emphasis',{}).get('category','standard')))
    changes=[]
    if p['changes']:
        for cid,name in courses.items():
            changes.extend(dict(title=c['title'][:200],course=name[:120],saved_at=c['saved_at'],version=c['version']) for c in source_updates(cid))
    practice=next((x for x in reversed(r['practice']) if x['course_id'] in courses),None) if p['progress'] else None
    if practice:practice={**{k:practice[k] for k in ('id','correct','total','kind','next_step','saved_at')},'course':courses[practice['course_id']]}
    return dict(preferences={k:p[k] for k in ('enabled','frequency','time','timezone','assignments','exams','progress','changes','major_days','small_days')},items=items[:500],changes=sorted(changes,key=lambda c:c['saved_at'],reverse=True)[:20],practice=practice,source_synced_at=calendar.get('synced_at'))
def push(calendar,force=False,reactivate=False):
    from .notifications import preferences
    with _LOCK:r=_load()
    if not r.get('verified'):return {'synced':False,'reason':'not_connected'}
    value=snapshot(calendar)
    if preferences()['delivery']!='hosted':value['preferences']['enabled']=False
    fingerprint=hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()
    if not force and fingerprint==r.get('snapshot_hash'):return {'synced':False,'reason':'unchanged'}
    result=_request('sync',{'snapshot':value,'reactivate':reactivate})
    with _LOCK:r=_load();r['snapshot_hash']=fingerprint;_save(r)
    return result

def refresh():return _request('status',{'refresh':True})
def test(consent,delay_seconds=0,request_id=None):
    if consent is not True:raise HostedError('Confirm sending the hosted test first.')
    return _request('test',{'consent':True,'delay_seconds':delay_seconds,'request_id':request_id or uuid.uuid4().hex})
