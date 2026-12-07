"""Read a dedicated shared Drive folder into the private course library.

A service account has access only to folders explicitly shared with its identity.
Its key stays outside the checkout. No data goes to an AI provider during sync.
"""
import argparse
import hashlib
import json
import os
import re
import threading
from pathlib import Path
from urllib.parse import urlencode
from .profile import data_directory
from . import materials

DOC='application/vnd.google-apps.document'
FOLDER='application/vnd.google-apps.folder'
TEXT=('text/plain','text/markdown')
_LOCK=threading.Lock()
_ID=re.compile(r'^[A-Za-z0-9_-]{5,200}$')
MAX_DOCS=100

class DriveError(ValueError): pass

def _config():
    p=data_directory()/'drive_config.json'
    return json.loads(p.read_text()) if p.exists() else {}

def status():
    config=_config()
    return {k:config.get(k) for k in ('configured','synced_at','error','imported','skipped','automatic')}

def _save(config):
    p=data_directory()/'drive_config.json';p.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    tmp=p.with_suffix('.tmp')
    fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
    with os.fdopen(fd,'w') as f:json.dump(config,f)
    tmp.replace(p)

def configure(folder):
    # Accept an ID or normal folder link; never fetch user-supplied URLs.
    if '/folders/' in folder:folder=folder.split('/folders/',1)[1].split('?',1)[0].split('/',1)[0]
    if not _ID.fullmatch(folder):raise DriveError('Use the dedicated folder ID or its Drive folder link.')
    key=data_directory()/'drive_service_account.json'
    from . import google_connection
    if google_connection.status()['authorized']:
        _save(dict(folder=folder,configured=True,automatic=True,synced_at=None,imported=0,skipped=0,error=None))
        return 'Your connected Google account'
    if not key.exists() or key.is_symlink():raise DriveError('Place the service account JSON in the private data folder first. See docs/STUDENT_APP.md.')
    try:
        info=json.loads(key.read_text())
        if info.get('type')!='service_account' or not info.get('client_email') or not info.get('private_key'):raise ValueError()
    except (ValueError,KeyError):raise DriveError('Use a Google service-account JSON key.') from None
    os.chmod(key,0o600)
    _save(dict(folder=folder,configured=True,automatic=True,synced_at=None,imported=0,skipped=0,error=None))
    return info['client_email']

def _session():
    from . import google_connection
    if google_connection.status()['authorized']:return google_connection.Session()
    try:
        from google.oauth2.service_account import Credentials
        from google.auth.transport.requests import AuthorizedSession
    except ImportError:raise DriveError('Install optional Drive support: python3 -m pip install google-auth requests') from None
    try:
        key=data_directory()/'drive_service_account.json'
        if key.is_symlink():raise ValueError()
        return AuthorizedSession(Credentials.from_service_account_file(str(key),scopes=['https://www.googleapis.com/auth/drive.readonly']))
    except Exception:raise DriveError('Drive credentials could not be loaded. Check your local setup.') from None

def _fetch(session, path, params=None, raw=False):
    try:
        response=session.get('https://www.googleapis.com/drive/v3/'+path,params=params,timeout=20)
        response.raise_for_status()
        if len(response.content)>600000:raise DriveError('A Drive document is too large. Use smaller transcript documents.')
        return response.content.decode('utf-8') if raw else response.json()
    except DriveError:raise
    except Exception:raise DriveError('Drive sync failed. Check that the folder is shared with the service account as Viewer, the Drive API is enabled, and your connection works.') from None

def _list(session,folder):
    files=[];token=None
    for _ in range(10):
        params={'q':"'%s' in parents and trashed = false"%folder,'fields':'nextPageToken,files(id,name,mimeType,modifiedTime)','pageSize':100}
        if token:params['pageToken']=token
        response=_fetch(session,'files',params)
        files+=response.get('files',[]);token=response.get('nextPageToken')
        if not token:return files
    raise DriveError('Folder listing exceeded the prototype limit. Use a smaller dedicated folder.')

def sync(session=None):
    if not _LOCK.acquire(blocking=False):raise DriveError('A transcript sync is already running.')
    try:
        config=_config()
        if not config.get('configured'):raise DriveError('Connect a dedicated Drive folder first. See docs/STUDENT_APP.md.')
        session=session or _session()
        folder=config['folder']
        if not _ID.fullmatch(folder):raise DriveError('Invalid folder configuration.')
        root=_fetch(session,'files/'+folder,{'fields':'id,mimeType'})
        if root.get('mimeType')!=FOLDER:raise DriveError('The configured location is not a folder.')
        children=_list(session,folder)
        folders=[f for f in children if f.get('mimeType')==FOLDER]
        if len(folders)>30:raise DriveError('Use at most 30 class subfolders in this prototype.')
        groups=[('General notes',[f for f in children if f.get('mimeType')!=FOLDER])]
        for f in folders:
            if not _ID.fullmatch(f.get('id','')):raise DriveError('Invalid Drive file identifier.')
            groups.append((f['name'],_list(session,f['id'])))
        candidates=[(name,f) for name,items in groups for f in items if f.get('mimeType') in (DOC,*TEXT)]
        skipped=sum(1 for _,items in groups for f in items if f.get('mimeType') not in (DOC,*TEXT))
        if len(candidates)>MAX_DOCS:raise DriveError('Use at most 100 Google Docs or text documents. Nothing was removed.')
        # Fetch all before changing the library; failed sync keeps the last good snapshot.
        pending=[]
        for name,f in candidates:
            fid=f.get('id','')
            if not _ID.fullmatch(fid):raise DriveError('Invalid Drive file identifier.')
            if f['mimeType']==DOC:
                text=_fetch(session,'files/'+fid+'/export',{'mimeType':'text/plain'},True)
                url='https://docs.google.com/document/d/'+fid+'/edit'
            else:
                text=_fetch(session,'files/'+fid,{'alt':'media'},True);url=None
            if not text.strip():skipped+=1;continue
            if len(text)>200000:raise DriveError('A transcript exceeds 200,000 characters. Split it before syncing.')
            pending.append((name,f,text,url))
        active=[]
        for name,f,text,url in pending:
            course=materials.add_course(name,discovered=True)
            doc=materials.add_material(course['id'],f['name'],text,origin='drive',external_id=f['id'],
                modified_at=f.get('modifiedTime'),source_url=url)
            active.append(doc['id'])
        materials.reconcile_drive(active)
        config.update(synced_at=materials.stamp(),imported=len(active),skipped=skipped,error=None)
        _save(config)
        return status()
    except DriveError as exc:
        config=_config();config['error']=str(exc);_save(config);raise
    finally:_LOCK.release()

def start_worker(stop):
    """Poll only while the local process is running. No AI calls."""
    def run():
        while not stop.is_set():
            try:
                if _config().get('configured') and _config().get('automatic'):sync()
            except (DriveError,ValueError,OSError):pass
            stop.wait(300)
    thread=threading.Thread(target=run,daemon=True);thread.start();return thread

def main():
    parser=argparse.ArgumentParser(description='Connect a dedicated Drive folder. Credentials stay on this computer.')
    parser.add_argument('--folder',help='Folder ID or Drive folder link')
    args=parser.parse_args()
    try:
        if args.folder:
            email=configure(args.folder)
            print('Configured. Share only the dedicated folder with this identity as Viewer:',email)
        else:
            print(json.dumps(sync(),indent=2))
    except (DriveError,OSError,ValueError) as exc:
        parser.exit(1,str(exc)+'\n')

if __name__=='__main__':main()
