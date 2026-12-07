"""Desktop Google OAuth with PKCE, loopback callback and private token storage."""
import base64
import hashlib
import hmac
import json
import os
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler,HTTPServer
from urllib.parse import urlencode,urlsplit,parse_qs
from urllib.request import Request,urlopen,build_opener,HTTPRedirectHandler
from .profile import data_directory

SCOPE='https://www.googleapis.com/auth/drive.readonly'
_lock=threading.RLock()
_pending={'pending':False,'error':None}
class GoogleError(ValueError):pass

def _file(name):return data_directory()/name

def _read(name):
    path=_file(name)
    if path.is_symlink():raise GoogleError('Google connection storage is invalid.')
    return json.loads(path.read_text()) if path.exists() else {}

def _save(name,data):
    p=_file(name);p.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    temp=p.with_name(secrets.token_hex(8)+'.tmp')
    fd=os.open(temp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'w') as f:json.dump(data,f)
    temp.replace(p)

def status():
    with _lock:return {'client_ready':bool(_read('google_oauth_client.json').get('client_id')),'authorized':bool(_read('google_drive_token.json').get('refresh_token') or _read('google_drive_token.json').get('access_token')),**_pending}

def configure(raw):
    info=raw.get('installed') if isinstance(raw,dict) else None
    if not isinstance(info,dict) or not isinstance(info.get('client_id'),str) or not info['client_id'].endswith('.apps.googleusercontent.com') or not isinstance(info.get('client_secret'),str):
        raise GoogleError('Use Google Cloud OAuth credentials created for a Desktop app, not a service-account key.')
    with _lock:
        old=_read('google_oauth_client.json')
        _save('google_oauth_client.json',{'client_id':info['client_id'],'client_secret':info['client_secret']})
        if old.get('client_id')!=info['client_id']:_file('google_drive_token.json').unlink(missing_ok=True)
    return status()

def _exchange(fields):
    try:
        req=Request('https://oauth2.googleapis.com/token',data=urlencode(fields).encode(),headers={'Content-Type':'application/x-www-form-urlencoded'})
        with urlopen(req,timeout=30) as response:value=json.loads(response.read(50000))
        if 'access_token' not in value:raise ValueError()
        if value.get('scope') and SCOPE not in value['scope'].split():raise ValueError()
        value['expires_at']=time.time()+min(int(value.get('expires_in',3600)),7200)-60
        return value
    except Exception:raise GoogleError('Google authorization failed. Check the app registration and approved test-user account, then try again.') from None

def begin():
    with _lock:
        if _pending['pending']:raise GoogleError('A Google sign-in is already open. Finish it or wait for it to expire.')
        client=_read('google_oauth_client.json')
        if not client:raise GoogleError('The app owner must register a Google Desktop OAuth app once and add its credentials on this computer first.')
        state=secrets.token_urlsafe(32);verifier=secrets.token_urlsafe(64)
        challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
        finished=threading.Event()
        class Callback(BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def do_GET(self):
                query=parse_qs(urlsplit(self.path).query)
                valid=urlsplit(self.path).path=='/oauth/callback' and self.headers.get('Host') in ('127.0.0.1:'+str(self.server.server_port),'localhost:'+str(self.server.server_port)) and hmac.compare_digest(query.get('state',[''])[0],state)
                if not valid:
                    self.send_response(400);self.end_headers();return
                text='Google connection did not complete. Return to Academic Weapon and try again.'
                try:
                    if query.get('error') or not query.get('code'):raise GoogleError('Google sign-in was cancelled or denied.')
                    value=_exchange({'client_id':client['client_id'],'client_secret':client['client_secret'],'grant_type':'authorization_code','code':query['code'][0],'redirect_uri':redirect,'code_verifier':verifier})
                    with _lock:
                        old=_read('google_drive_token.json');value['refresh_token']=value.get('refresh_token') or old.get('refresh_token');_save('google_drive_token.json',value);_pending.update(pending=False,error=None)
                    text='Google is connected. Close this tab and return to Academic Weapon to choose your transcript folder.'
                except GoogleError as exc:
                    with _lock:_pending.update(pending=False,error=str(exc))
                self.send_response(200);self.send_header('Content-Type','text/plain; charset=utf-8');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(text.encode());finished.set()
        server=HTTPServer(('127.0.0.1',0),Callback);server.timeout=1
        redirect='http://127.0.0.1:'+str(server.server_port)+'/oauth/callback'
        _pending.update(pending=True,error=None)
        def wait():
            deadline=time.time()+180
            try:
                while not finished.is_set() and time.time()<deadline:server.handle_request()
                with _lock:
                    if _pending['pending']:_pending.update(pending=False,error='Google sign-in expired. Select Connect Google again.')
            finally:server.server_close()
        threading.Thread(target=wait,daemon=True).start()
        return {'authorization_url':'https://accounts.google.com/o/oauth2/v2/auth?'+urlencode({'client_id':client['client_id'],'redirect_uri':redirect,'response_type':'code','scope':SCOPE,'state':state,'code_challenge':challenge,'code_challenge_method':'S256','access_type':'offline','prompt':'consent select_account'})}

def _token():
    with _lock:
        token=_read('google_drive_token.json')
        if token.get('access_token') and token.get('expires_at',0)>time.time():return token['access_token']
        if not token.get('refresh_token'):raise GoogleError('Connect Google again to refresh transcript access.')
        client=_read('google_oauth_client.json')
        fresh=_exchange({'client_id':client['client_id'],'client_secret':client['client_secret'],'grant_type':'refresh_token','refresh_token':token['refresh_token']})
        fresh['refresh_token']=token['refresh_token'];_save('google_drive_token.json',fresh);return fresh['access_token']

class _NoExternalRedirect(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if urlsplit(newurl).hostname!='www.googleapis.com':raise GoogleError('Unsupported Google download redirect.')
        return super().redirect_request(req,fp,code,msg,headers,newurl)

class Session:
    def get(self,url,params=None,timeout=20):
        if not url.startswith('https://www.googleapis.com/drive/v3/'):raise GoogleError('Invalid Drive request.')
        req=Request(url+('?' +urlencode(params) if params else ''),headers={'Authorization':'Bearer '+_token()})
        with build_opener(_NoExternalRedirect()).open(req,timeout=timeout) as r:content=r.read(600001)
        class Response:
            def __init__(self):self.content=content
            def raise_for_status(self):pass
            def json(self):return json.loads(self.content)
        return Response()

def disconnect():
    with _lock:_file('google_drive_token.json').unlink(missing_ok=True)
    return status()
