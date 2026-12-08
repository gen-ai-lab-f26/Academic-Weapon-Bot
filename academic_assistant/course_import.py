"""Read-only, student-authorized Brightspace content import. Live NYU validation required."""
import importlib.util
import hashlib
import io
import json
import os
import queue
import re
import threading
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode,urlsplit,unquote,urljoin
from .profile import data_directory
from . import materials

HOST='https://brightspace.nyu.edu'
MAX_FILE=20_000_000
MAX_TOTAL=100_000_000
class ImportError(ValueError):pass
class NotFound(ImportError):pass

class TextHTML(HTMLParser):
    def __init__(self):super().__init__();self.parts=[];self.skip=0;self.links=[]
    def handle_starttag(self,tag,attrs):
        if tag in ('a','iframe','embed','object'):
            attrs=dict(attrs);link=attrs.get('href') or attrs.get('src') or attrs.get('data')
            if link:self.links.append(link)
        if tag in ('script','style'):self.skip+=1
        if tag in ('p','div','br','li','h1','h2','h3'):self.parts.append('\n')
    def handle_endtag(self,tag):
        if tag in ('script','style'):self.skip=max(0,self.skip-1)
    def handle_data(self,data):
        if not self.skip:self.parts.append(data)

def plain(value):
    if isinstance(value,dict):value=value.get('Text') or value.get('Html') or ''
    parser=TextHTML();parser.feed(str(value or ''));return ''.join(parser.parts).strip()

def _xml_paragraphs(xml,prefix):
    """Text of each paragraph in Office XML (w: for Word, a: for PowerPoint)."""
    from html import unescape
    out=[]
    for para in re.split(r'</%s:p>'%prefix,xml):
        runs=re.findall(r'<%s:t(?:\s[^>]*)?>([^<]*)</%s:t>'%(prefix,prefix),para)
        line=unescape(''.join(runs))
        if line.strip():out.append(line)
    return out

def _office_text_stdlib(data,suffix):
    """Plain-text extraction for .docx/.pptx/.xlsx using only zipfile + regex."""
    from html import unescape
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names=set(z.namelist())
        read=lambda n:z.read(n).decode('utf-8',errors='replace')
        if suffix=='.docx':
            if 'word/document.xml' not in names:raise ImportError('This Word file has no document body.')
            return '\n'.join(_xml_paragraphs(read('word/document.xml'),'w'))
        if suffix=='.pptx':
            slides=sorted((n for n in names if re.fullmatch(r'ppt/slides/slide\d+\.xml',n)),key=lambda n:int(re.search(r'\d+',n).group()))
            parts=['Slide %s\n%s'%(i+1,'\n'.join(_xml_paragraphs(read(n),'a'))) for i,n in enumerate(slides[:200])]
            return '\n'.join(parts)
        shared=[]
        if 'xl/sharedStrings.xml' in names:
            for si in re.findall(r'<si>(.*?)</si>',read('xl/sharedStrings.xml'),re.S):
                shared.append(unescape(''.join(re.findall(r'<t(?:\s[^>]*)?>([^<]*)</t>',si))))
        parts=[]
        sheets=sorted((n for n in names if re.fullmatch(r'xl/worksheets/sheet\d+\.xml',n)),key=lambda n:int(re.search(r'\d+',n).group()))
        for n in sheets[:20]:
            parts.append('Sheet: '+n.rsplit('/',1)[-1][:-4])
            for row in re.findall(r'<row[^>]*>(.*?)</row>',read(n),re.S)[:300]:
                cells=[]
                for attrs,body in re.findall(r'<c([^>]*)>(.*?)</c>',row,re.S)[:30]:
                    v=re.search(r'<v>([^<]*)</v>',body);inline=re.search(r'<t[^>]*>([^<]*)</t>',body)
                    if 't="s"' in attrs and v and v.group(1).isdigit() and int(v.group(1))<len(shared):cells.append(shared[int(v.group(1))])
                    elif inline:cells.append(unescape(inline.group(1)))
                    elif v:cells.append(v.group(1))
                if cells:parts.append(' | '.join(cells))
        return '\n'.join(parts)

def extract(data,suffix):
    """Return extracted text plus explicit coverage; never execute document code."""
    if len(data)>MAX_FILE:raise ImportError('File exceeds the 20 MB prototype limit.')
    suffix=suffix.lower()
    if suffix in ('.txt','.md','.html','.htm'):
        text=data.decode('utf-8',errors='replace');text=plain(text) if suffix in ('.html','.htm') else text
    elif suffix=='.pdf':
        try:from pypdf import PdfReader
        except ModuleNotFoundError:raise ImportError('PDF reader is not installed; add the optional import dependencies.') from None
        reader=PdfReader(io.BytesIO(data));page_text=[p.extract_text() or '' for p in reader.pages[:100]]
        if not any(t.strip() for t in page_text):raise ImportError('No readable text found; this PDF may require OCR.')
        text='\n'.join('Page %s\n%s'%(n+1,t) for n,t in enumerate(page_text))
        if len(reader.pages)>100:return text[:200000],'partial_first_100_pages'
    elif suffix in ('.docx','.pptx','.xlsx'):
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            if sum(i.file_size for i in archive.infolist())>40_000_000:raise ImportError('Document expands beyond the extraction limit.')
        try:
            if suffix=='.docx':
                from docx import Document
                doc=Document(io.BytesIO(data));text='\n'.join([p.text for p in doc.paragraphs]+[' | '.join(c.text for c in row.cells) for table in doc.tables for row in table.rows])
            elif suffix=='.pptx':
                from pptx import Presentation
                deck=Presentation(io.BytesIO(data));text='\n'.join('Slide %s\n%s'%(n+1,'\n'.join(shape.text for shape in slide.shapes if getattr(shape,'has_text_frame',False))) for n,slide in enumerate(list(deck.slides)[:200]))
                if len(deck.slides)>200:return text[:200000],'partial_first_200_slides'
            else:
                from openpyxl import load_workbook
                book=load_workbook(io.BytesIO(data),read_only=True,data_only=True);parts=[]
                for sheet in book.worksheets[:20]:
                    parts.append('Sheet: '+sheet.title)
                    for row in sheet.iter_rows(max_row=300,max_col=30,values_only=True):parts.append(' | '.join(str(v) for v in row if v is not None))
                book.close();return '\n'.join(parts)[:200000],'partial_cached_spreadsheet_values_no_formula_execution'
        except Exception:
            # Optional reader missing or unable to parse this file: read the Office XML with the standard library.
            text=_office_text_stdlib(data,suffix)
            if suffix=='.xlsx':return text[:200000],'partial_cached_spreadsheet_values_no_formula_execution'
    else:raise ImportError('Unsupported file type. Audio, video and legacy Office files are not imported.')
    if not text.strip():raise ImportError('This file has no extractable text.')
    return text[:200000], 'partial_text_limit' if len(text)>200000 else 'extracted_text'

def roster(value):
    rows=value.get('Items',[]) if isinstance(value,dict) else value
    result=[]
    for row in rows:
        org=row.get('OrgUnit',{});access=row.get('Access',{});typ=org.get('Type',{})
        if str(typ.get('Id'))!='3' and typ.get('Code') not in ('CourseOffering','Course Offering'):continue
        if not access.get('CanAccess',False):continue
        cid=str(org.get('Id',''))
        if not cid.isdigit():continue
        result.append({'id':cid,'name':str(org.get('Name','Course'))[:120],'code':str(org.get('Code',''))[:120],
            'start':access.get('StartDate'),'end':access.get('EndDate')})
    return result

def topics(value):
    result=[]
    def walk(node,trail='',depth=0):
        if depth>20 or len(result)>=200:return
        if isinstance(node,list):
            for child in node:walk(child,trail,depth+1)
            return
        if not isinstance(node,dict) or node.get('IsHidden') or node.get('IsLocked'):return
        trail=(trail+' / '+str(node.get('Title') or '')).strip(' /')[:1000]
        for item in node.get('Topics',[]):
            if len(result)>=200:break
            if not item.get('IsHidden') and not item.get('IsLocked'):result.append(dict(item,_module_path=trail))
        for child in node.get('Modules',[]):walk(child,trail,depth+1)
    walk(value)
    return result

def content_path(url,cid):
    """Only direct files inside this selected course's Brightspace content store."""
    if not isinstance(url,str):return None
    try:
        p=urlsplit(urljoin(HOST+'/',url));decoded=unquote(p.path)
        if p.scheme!='https' or p.netloc!='brightspace.nyu.edu' or p.query or p.fragment:return None
        if '\\' in decoded or '..' in decoded.split('/') or '%' in decoded:return None
        if not re.match(r'^/content/enforced/'+re.escape(str(cid))+r'(?:-|/)',decoded):return None
        return p.path
    except ValueError:return None

def _filename(headers,title):
    match=re.search(r"filename\*?=(?:UTF-8''|[\"'])?([^\";]+)",headers.get('content-disposition',''),re.I)
    return unquote(match.group(1)).strip() if match else title

def _suffix(headers,title):
    disposition=headers.get('content-disposition','')
    filename=re.search(r'filename\*?=(?:UTF-8\x27\x27)?[\"\x27]?([^\";]+)',disposition,re.I)
    suffix=Path(unquote(filename.group(1)) if filename else title).suffix.lower()
    if suffix in ('.pdf','.docx','.pptx','.xlsx','.txt','.md','.html','.htm'):return suffix
    mime=headers.get('content-type','').split(';')[0]
    return {'application/pdf':'.pdf','text/html':'.html','text/plain':'.txt',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document':'.docx',
        'application/vnd.openxmlformats-officedocument.presentationml.presentation':'.pptx',
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet':'.xlsx'}.get(mime,'.unsupported')

def import_course(course,get,le):
    """get(path, binary=False) uses an authenticated read-only session supplied by caller."""
    cid=course['id'];local=materials.add_course(course['name'],selected=True);report={'course':course['name'],'course_id':local['id'],'saved':[],'issues':[],'dates':[],'synced_at':materials.stamp(),'brightspace_id':cid,'sections':{}};budget=0;visited=set()
    def download(path,title,kind,source_url,context='',depth=0):
        nonlocal budget
        if path in visited:return
        visited.add(path)
        try:
            data,headers=get(path,True)
            if len(data)>MAX_FILE or budget+len(data)>MAX_TOTAL:raise ImportError('Import size limit reached; remaining files were not imported.')
            budget+=len(data);suffix=_suffix(headers,title)
            filename=_filename(headers,title)
            from .course_health import classify
            children_before=len(report['saved'])
            if suffix in ('.html','.htm') and depth<2:
                html=TextHTML();html.feed(data.decode('utf-8',errors='replace'))
                links=list(dict.fromkeys(html.links))[:10]
                for link in links:
                    target=content_path(urljoin(HOST+path,link),cid)
                    if target:
                        download(target,unquote(Path(urlsplit(target).path).name)[:200],kind,source_url,context+' / '+title,depth+1)
                    elif re.search(r'\.(pdf|docx|pptx|xlsx)(?:[?#]|$)',link,re.I):
                        report['issues'].append({'title':title,'reason':'A linked document is outside the permitted course-file route. Open the original page and upload the file if needed.','source_url':source_url})
                if not plain(data.decode('utf-8',errors='replace')).strip() and len(report['saved'])>children_before:return
            text,coverage=extract(data,suffix)
            category=classify(title,text,context+' / '+filename)
            if kind=='assignment' and category!='syllabus':category='assignment'
            root=data_directory()/'brightspace'/'assets'
            if data_directory() not in root.resolve().parents:raise ImportError('Invalid private course storage location.')
            root.mkdir(parents=True,exist_ok=True,mode=0o700)
            import shutil
            if shutil.disk_usage(root).free<500000000:raise ImportError('Not enough free disk space for course downloads.')
            if sum(p.stat().st_size for p in root.iterdir() if p.is_file() and not p.is_symlink())+len(data)>500000000:raise ImportError('The local course-file cache reached its 500 MB prototype limit.')
            digest=hashlib.sha256(data).hexdigest();file=root/(digest+suffix)
            if not file.exists():
                fd=os.open(file,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
                with os.fdopen(fd,'wb') as f:f.write(data)
            doc=materials.add_material(local['id'],title,text,category,'brightspace',cid+':'+path,source_url=source_url,coverage=coverage,source_context=context+' / '+filename)
            report['saved'].append({'id':doc['id'],'title':title,'coverage':coverage,'kind':category,'source_url':source_url})
        except Exception as exc:
            report['issues'].append({'title':title,'reason':str(exc) if isinstance(exc,ImportError) else 'This source could not be read. Access may be restricted or the format unsupported.','source_url':source_url})
    module_reads=0
    def read_module_descriptions(node,trail='',depth=0):
        nonlocal module_reads
        if not isinstance(node,dict) or depth>20 or node.get('IsHidden') or node.get('IsLocked'):return
        title=str(node.get('Title') or 'Course module')[:200];trail=(trail+' / '+title)[-1000:]
        description=node.get('Description')
        module_id=str(node.get('ModuleId') or '')
        if description is None and module_id.isdigit():
            if module_reads<40:
                module_reads+=1
                try:description=get(prefix+'/content/modules/'+module_id).get('Description')
                except Exception as exc:report['issues'].append({'title':title+' · module description','reason':str(exc) if isinstance(exc,ImportError) else 'Module description could not be checked.'})
            elif module_reads==40:
                module_reads+=1;report['issues'].append({'title':'Module descriptions','reason':'Only the first 40 module descriptions were checked.'})
        text=plain(description)
        if text.strip():
            from .course_health import classify
            mid=str(node.get('ModuleId') or hashlib.sha256(trail.encode()).hexdigest()[:12])
            source=HOST+'/d2l/le/content/'+cid+'/Home'
            doc=materials.add_material(local['id'],title+' · module description',text[:200000],classify(title,text,trail),'brightspace',cid+':module:'+mid,source_url=source,coverage='module_description',source_context=trail)
            report['saved'].append({'id':doc['id'],'title':doc['title'],'kind':doc['kind'],'coverage':'module_description','source_url':source})
            html=TextHTML();html.feed(str(description.get('Html') or '') if isinstance(description,dict) else str(description or ''))
            for link in list(dict.fromkeys(html.links))[:10]:
                target=content_path(link,cid)
                if target:download(target,unquote(Path(urlsplit(target).path).name)[:200],'other',source,trail)
        for child in node.get('Modules',[]):read_module_descriptions(child,trail,depth+1)
    prefix='/d2l/api/le/'+le+'/'+cid
    try:
        toc=get(prefix+'/content/toc')
        read_module_descriptions(toc)
        extracted_topics=topics(toc)
        report['sections']['content']={'status':'read','visible_topics':len(extracted_topics)}
        if len(extracted_topics)>=200:report['issues'].append({'title':'Course content','reason':'The 200-topic limit was reached; additional sources may not be imported.'})
        for topic in extracted_topics:
            tid=str(topic.get('TopicId') or topic.get('Id') or '')
            if not tid.isdigit():continue
            title=str(topic.get('Title') or 'Course file')[:200]
            source=HOST+'/d2l/le/content/'+cid+'/viewContent/'+tid+'/View'
            from .course_health import classify
            kind=classify(title,context=topic.get('_module_path',''))
            direct=content_path(topic.get('Url'),cid)
            if str(topic.get('TopicType','1'))=='3' and not direct:
                report['issues'].append({'title':title,'reason':'Linked content is not a direct file in this course. Open the original and upload it if needed.','source_url':source})
                continue
            target=direct if str(topic.get('TopicType','1'))=='3' else prefix+'/content/topics/'+tid+'/file'
            download(target,title,kind,source,topic.get('_module_path',''))
    except Exception as exc:
        reason=str(exc) if isinstance(exc,ImportError) else 'Content listing could not be read.'
        report['sections']['content']={'status':'unavailable','reason':reason}
        report['issues'].append({'title':'Course content','reason':reason+' Assignments may still import independently; syllabus and slides are not fully checked.'})
    try:
        overview=get(prefix+'/overview')
        report['sections']['overview']={'status':'read','has_attachment':bool(overview.get('HasAttachment'))}
        text=plain(overview.get('Description'))
        source=HOST+'/d2l/le/content/'+cid+'/Home'
        if text.strip():
            from .course_health import classify
            doc=materials.add_material(local['id'],'Course overview',text,classify('Course overview',text),'brightspace',cid+':overview',source_url=source,coverage='overview_text')
            report['saved'].append({'id':doc['id'],'title':doc['title'],'kind':doc['kind'],'coverage':'overview_text','source_url':source})
        if overview.get('HasAttachment'):download(prefix+'/overview/attachment','Course overview attachment','other',source,'Course overview')
    except NotFound:report['sections']['overview']={'status':'not_posted'}
    except Exception as exc:
        reason=str(exc) if isinstance(exc,ImportError) else 'The separate course overview could not be checked.'
        report['sections']['overview']={'status':'unavailable','reason':reason}
        report['issues'].append({'title':'Course overview / syllabus attachment','reason':reason+' A syllabus may be posted there; open Brightspace and retry or upload it.'})
    try:
        folders=get(prefix+'/dropbox/folders/')
        report['sections']['assignments']={'status':'read','visible_folders':len(folders)}
        if len(folders)>100:report['issues'].append({'title':'Assignments','reason':'Only the first 100 assignment folders were imported.'})
        for folder in folders[:100]:
            if folder.get('IsHidden'):continue
            fid=str(folder.get('Id',''))
            if not fid.isdigit():continue
            title=str(folder.get('Name') or 'Assignment')[:200]
            text=plain(folder.get('Instructions'))
            if folder.get('DueDate'):
                from datetime import datetime
                try:
                    due=datetime.fromisoformat(str(folder['DueDate']).replace('Z','+00:00'))
                    if due.utcoffset() is None:raise ValueError()
                    from .calendar_feed import _local_tz
                    report['dates'].append({'id':'bs-'+cid+'-'+fid,'title':title,'course':course['name'],'due_at':due.astimezone(_local_tz()).isoformat(),'all_day':False,'description':text,'url':HOST+'/d2l/lms/dropbox/user/folder_submit_files.d2l?db='+fid+'&ou='+cid,'source':'brightspace_assignment','effort':'unlabeled','effort_reason':''})
                    text+='\nDue date as provided by Brightspace: '+str(folder['DueDate'])
                except ValueError:report['issues'].append({'title':title,'reason':'Due time was incomplete or invalid; no time was inferred.'})
            source=HOST+'/d2l/lms/dropbox/user/folder_submit_files.d2l?db='+fid+'&ou='+cid
            if text.strip():
                doc=materials.add_material(local['id'],title,text,'assignment','brightspace',cid+':assignment:'+fid,source_url=source)
                report['saved'].append({'id':doc['id'],'title':title,'coverage':'assignment_instructions','kind':'assignment'})
            for attachment in folder.get('Attachments',[]):
                aid=str(attachment.get('FileId',''))
                if aid.isdigit():download(prefix+'/dropbox/folders/'+fid+'/attachments/'+aid,str(attachment.get('FileName') or title)[:200],'assignment',source)
    except Exception as exc:
        reason=str(exc) if isinstance(exc,ImportError) else 'Assignment listing could not be read.'
        report['sections']['assignments']={'status':'unavailable','reason':reason}
        report['issues'].append({'title':'Assignments','reason':reason})
    p=data_directory()/'brightspace'/('report-'+cid+'.json')
    if data_directory() not in p.parent.resolve().parents:raise ImportError('Invalid private course report location.')
    p.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
    with os.fdopen(fd,'w') as f:json.dump(report,f)
    return report

_state={'phase':'idle','message':None,'courses':[],'reports':[]}
_state_lock=threading.RLock();_commands=queue.Queue();_worker=None

def browser_package_available():
    try:return importlib.util.find_spec('playwright.sync_api') is not None
    except (ModuleNotFoundError,ValueError,AttributeError):return False

def status():
    with _state_lock:value=json.loads(json.dumps(_state))
    available=browser_package_available()
    value['browser_setup']={'package_available':available,
        'required':not available or value.get('browser_setup_required',False)}
    return value

def _set(**kwargs):
    with _state_lock:_state.update(kwargs)

def command(name,payload=None):
    global _worker
    if name not in ('open','discover','import','retry','close'):raise ImportError('Unknown import action.')
    if name=='import':
        if not isinstance(payload,list) or not payload or len(payload)>12 or any(not isinstance(x,str) or not x.isdigit() for x in payload):raise ImportError('Choose up to 12 classes for this semester.')
        allowed={c['id'] for c in status()['courses']}
        if not set(payload)<=allowed:raise ImportError('Choose classes from the discovered list.')
        materials.select_imported_courses([c for c in status()['courses'] if c['id'] in payload])
    if name=='retry':
        record=next((r for r in saved_reports() if r.get('course_id')==payload),None)
        if not record or not str(record.get('brightspace_id','')).isdigit():
            # Older report names are numeric and acquire this field in saved_reports().
            raise ImportError('Open NYU sign-in, show your classes and select this class once before retrying it.')
        payload={'id':record['brightspace_id'],'name':record['course']}
    if name!='close' and not browser_package_available():
        _set(phase='setup_required',browser_setup_required=True,message='Install the local browser tools once, then restart this app with .venv/bin/python. Follow Browser setup below. Calendar import does not need these tools.')
        return status()
    _set(phase='working',browser_setup_required=False,message='Opening local sign-in…' if name=='open' else 'Reading selected course information…')
    _commands.put((name,payload))
    if _worker is None or not _worker.is_alive():
        _worker=threading.Thread(target=_run,daemon=True);_worker.start()
    return status()

def _run():
    try:
        from playwright.sync_api import sync_playwright
    except ModuleNotFoundError:
        _set(phase='setup_required',browser_setup_required=True,message='Browser tools are missing from this Python environment. Follow Browser setup, then restart with .venv/bin/python.');return
    context=None
    try:
        with sync_playwright() as browser:
            versions={}
            def get(path,binary=False):
                if not (path.startswith('/d2l/api/') or re.match(r'^/content/enforced/[0-9]+(?:-|/)',path)) or '..' in unquote(path).split('/'):raise ImportError('Invalid course request.')
                response=context.request.get(HOST+path,timeout=30000,max_redirects=0)
                if response.status==404:raise NotFound('This course item was not found in Brightspace.')
                if response.status in (401,403):raise ImportError('NYU did not authorize this course API request. Finish sign-in, or ask NYU about an approved integration. No restriction is bypassed.')
                if not response.ok or response.status>=300:raise ImportError('Course access request failed. No import success is claimed.')
                if int(response.headers.get('content-length','0'))>MAX_FILE:raise ImportError('File is too large for this prototype.')
                if binary:
                    if 'text/html' in response.headers.get('content-type','') and 'login' in response.url.lower():raise ImportError('Sign-in expired.')
                    return response.body(),response.headers
                try:return response.json()
                except Exception:raise ImportError('The course API did not return readable data. NYU may require a separately approved API integration.') from None
            while True:
                name,payload=_commands.get()
                try:
                    if name=='close':
                        if context:context.close()
                        _set(phase='idle',message='Local course browser closed. Saved materials remain available.');return
                    if context is None:
                        session=data_directory()/'brightspace'/'content-browser'
                        if data_directory() not in session.resolve().parents:raise ImportError('Invalid private browser-session location.')
                        session.mkdir(parents=True,exist_ok=True,mode=0o700)
                        context=browser.chromium.launch_persistent_context(str(session),headless=False,accept_downloads=False)
                    if name=='open':
                        page=context.pages[0] if context.pages else context.new_page();page.goto(HOST+'/d2l/home',wait_until='domcontentloaded',timeout=60000)
                        _set(phase='awaiting_login',message='Sign into NYU in the separate browser, then select Show my classes in Academic Weapon. Passwords and MFA stay in NYU’s sign-in page.')
                    elif name=='discover':
                        products=get('/d2l/api/versions/')
                        for product in products:
                            if product.get('ProductCode') in ('lp','le'):versions[product['ProductCode']]=product.get('LatestVersion')
                        if not all(re.fullmatch(r'\d+\.\d+',str(versions.get(x,''))) for x in ('lp','le')):raise ImportError('Supported Brightspace API versions could not be read.')
                        found=[];bookmark=None
                        for _ in range(10):
                            path='/d2l/api/lp/'+versions['lp']+'/enrollments/myenrollments/'
                            value=get(path+('?'+urlencode({'bookmark':bookmark}) if bookmark else ''));found+=roster(value)
                            paging=value.get('PagingInfo',{});bookmark=paging.get('Bookmark')
                            if not paging.get('HasMoreItems'):break
                        else:raise ImportError('Course list is larger than the prototype limit; no complete roster is claimed.')
                        _set(phase='choose_courses',courses=found,message=('No accessible course offerings were returned. NYU may restrict this API; no full roster is claimed.' if not found else 'Choose only the classes you want for this semester. Future and older classes may also appear in NYU’s enrollment list.'))
                    elif name in ('import','retry'):
                        if not versions:
                            for product in get('/d2l/api/versions/'):
                                if product.get('ProductCode') in ('lp','le'):versions[product['ProductCode']]=product.get('LatestVersion')
                            if not re.fullmatch(r'\d+\.\d+',str(versions.get('le',''))):raise ImportError('Sign into NYU and show your classes first.')
                        reports=[]
                        for course in ([payload] if name=='retry' else status()['courses']):
                            if name=='retry' or course['id'] in payload:reports.append(import_course(course,get,versions['le']))
                        _set(phase='finished',reports=reports,message='Read the saved-file counts and any import issues. Restricted or unsupported sources are not marked imported.')
                except Exception as exc:
                    if "executable doesn't exist" in str(exc).lower():
                        _set(phase='setup_required',browser_setup_required=True,message='The Chromium browser has not been downloaded. Follow Browser setup and restart the app; no course import has run.')
                    else:_set(phase='error',message=str(exc) if isinstance(exc,ImportError) else 'Local browser import could not finish. Check Browser setup and NYU sign-in, then retry. No successful import is claimed.')
    except Exception:_set(phase='error',message='The local course browser could not start. The app owner may need to install Chromium for Playwright.')
    finally:
        if context:
            try:context.close()
            except Exception:pass


def saved_reports():
    root=data_directory()/'brightspace'
    reports=[]
    for path in root.glob('report-*.json'):
        if path.is_symlink() or path.stat().st_size>2000000:continue
        try:
            record=json.loads(path.read_text());cid=path.stem.removeprefix('report-')
            if cid.isdigit():record['brightspace_id']=cid
            reports.append(record)
        except (ValueError,OSError):continue
    return reports


def import_local_files(course,filename,data):
    """Explicit fallback for a normal downloaded course ZIP/document, not a claimed live sync."""
    from pathlib import PurePosixPath
    import stat
    if course not in {c['id'] for c in materials.library()['all_courses']}:raise ImportError('Choose or add the class first.')
    if not isinstance(filename,str) or len(filename)>250 or len(data)>MAX_FILE:raise ImportError('Choose a file under 20 MB.')
    entries=[]
    if filename.lower().endswith('.zip'):
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                files=[i for i in z.infolist() if not i.is_dir()]
                if len(files)>200 or sum(i.file_size for i in files)>MAX_TOTAL:raise ImportError('Course ZIP exceeds the 200-file / 100 MB extraction limit.')
                for item in files:
                    path=PurePosixPath(item.filename.replace('\\','/'))
                    if path.is_absolute() or '..' in path.parts or stat.S_ISLNK(item.external_attr>>16):raise ImportError('Unsafe archive path; nothing was extracted.')
                    if item.file_size>MAX_FILE:entries.append((item.filename,None));continue
                    entries.append((item.filename,z.read(item)))
        except ImportError:raise
        except Exception:raise ImportError('This course ZIP could not be read.') from None
    else:entries=[(filename,data)]
    report={'saved':[],'issues':[],'source':'local_upload'}
    for name,body in entries:
        try:
            if body is None:raise ImportError('File exceeds the per-file import limit.')
            text,coverage=extract(body,Path(name).suffix)
            from .course_health import classify
            kind=classify(name,text)
            doc=materials.add_material(course,Path(name).name[:200],text,kind,'upload',course+':'+name,coverage=coverage,source_context=name)
            report['saved'].append({'id':doc['id'],'title':doc['title'],'coverage':coverage})
        except Exception as exc:report['issues'].append({'title':name,'reason':str(exc) if isinstance(exc,ImportError) else 'File text could not be extracted.'})
    return report


BS_KINDS={'announcement':'announcement','assignment':'assignment'}

def import_brightspace_item(value):
    """Save one item the student's own signed-in Brightspace page sent (Sync Brightspace).

    The browser page fetches course content with the student's session and posts each
    file or text item here; this side only extracts text and files it under the class.
    """
    if not isinstance(value,dict):raise ImportError('Invalid Brightspace item.')
    name=str(value.get('course_name') or '').strip()
    if not name:raise ImportError('Missing class name.')
    course=materials.find_course(name) or materials.add_course(name,selected=True)
    if course.get('active') is False:
        materials.add_course(course['name'],selected=True)
    title=(str(value.get('title') or 'Untitled').strip() or 'Untitled')[:200]
    hint=value.get('category') if value.get('category') in BS_KINDS else None
    context=str(value.get('context') or '')[:300]
    url=value.get('source_url') if isinstance(value.get('source_url'),str) and value['source_url'].startswith('https://brightspace.nyu.edu/d2l/') else None
    external='bs:'+str(value.get('external_id') or title)[:200]
    if value.get('item_type')=='file':
        import base64
        try:data=base64.b64decode(value.get('data') or '',validate=True)
        except ValueError:raise ImportError('The file data was invalid.') from None
        suffix=Path(str(value.get('filename') or title)).suffix.lower()
        if suffix not in ('.pdf','.docx','.pptx','.xlsx','.txt','.md','.html','.htm'):
            raise ImportError('Unsupported file type: '+(suffix or 'unknown')+'.')
        text,coverage=extract(data,suffix)
    else:
        text=plain(str(value.get('text') or ''))
        if not text.strip():raise ImportError('This item has no text.')
        text=text[:200000];coverage='extracted_text'
    from .course_health import classify
    kind=BS_KINDS.get(hint) or classify(title,text,context)
    try:
        doc=materials.add_material(course['id'],title,text,kind,'brightspace',external,source_url=url,
            coverage=coverage,source_context=context or None,lock_kind=bool(hint))
    except ValueError:
        doc=materials.add_material(course['id'],title,text,kind,'brightspace',external,
            coverage=coverage,source_context=context or None,lock_kind=bool(hint))
    return {'course_id':course['id'],'course':course['name'],'id':doc['id'],'title':doc['title'],'kind':doc['kind'],'coverage':coverage}
