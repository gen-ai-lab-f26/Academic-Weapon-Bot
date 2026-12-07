"""Local source inventory, repair guidance and transparent calendar emphasis. No AI calls."""
import re
from . import materials

LABELS={'syllabus':'Syllabus','slides':'Lecture slides','lecture':'Lecture notes/transcripts',
        'assignment':'Assignments','announcement':'Announcements','content':'Course content','notes':'Personal notes','reading':'Readings','other':'Other course files'}

def classify(title,text='',context=''):
    # Use document names, module location and a bounded opening excerpt. These are labels, not proof of complete coverage.
    name=(str(title)+' '+str(context)).lower().replace('_',' ').replace('-',' ')
    opening=str(text)[:2500].lower()
    if re.search(r'\b(announcement|announcements|course update)\b',name):return 'announcement'
    if re.search(r'\b(syllabus|syllabi|course outline|course guide)\b',name):return 'syllabus'
    if re.search(r'\bsyllabus\b',opening[:1200]) or sum(x in opening for x in ('learning objectives','grading policy','office hours','course schedule','academic integrity'))>=3:return 'syllabus'
    if re.search(r'\b(transcript|transcription|recording notes)\b',name):return 'lecture'
    if re.search(r'\b(assignment|problem set|homework|case prompt|deliverable)\b',name):return 'assignment'
    if re.search(r'\.(pptx?|pdf)\b',name) and re.search(r'\b(lecture|session|week|slide|deck|class [0-9])',name):return 'slides'
    if re.search(r'\.(pptx?|pptm)\b|\b(slides?|slide deck|lecture deck|lecture presentation)\b',name):return 'slides'
    if re.search(r'^slide [0-9]+',str(text),re.M|re.I):return 'slides'
    if re.search(r'\b(reading|article|textbook|chapter)\b',name):return 'reading'
    if re.search(r'\b(notes|note)\b',name):return 'notes'
    return 'other'

def inspect(course):
    from . import course_import
    library=materials.library()
    c=next((c for c in library['courses'] if c['id']==course),None)
    if not c:raise ValueError('Choose a class in this semester.')
    docs=[m for m in library['materials'] if m['course_id']==course]
    reports=[r for r in course_import.saved_reports() if r.get('course_id')==course]
    report=max(reports,key=lambda r:r.get('synced_at',''),default=None)
    counts={k:sum(m['kind']==k and m['origin']!='calendar' for m in docs) for k in LABELS}
    missing=[LABELS[k] for k in ('syllabus','slides') if not counts[k]]
    return {'course':c,'counts':counts,'documents':docs,'missing':missing,
            'report':report,'network_calls':0,
            'message':('Not identified in saved files: '+', '.join(missing)+'. This does not mean your professor has not posted them.') if missing else 'Syllabus and slide candidates are saved. Open the files to check coverage and freshness.',
            'steps':['Review saved file names and correct any wrong category.',
                     'Retry this class’s Brightspace import; sign in again if the session expired.',
                     'If a file is still missing or externally hosted, open Brightspace and upload that document here.']}

def repair_reply(course,question):
    """Recognize an explicit maintenance request without spending model credits."""
    if not re.search(r'\b(missing|not imported|not importing|import failed|didn.t import|can.t find|retry|refresh|reimport|re-import|fix|repair)\b',question,re.I):return None
    if not re.search(r'\b(syllabus|slides?|materials?|files?|import|sync|connection)\b',question,re.I):return None
    result=inspect(course)
    issues=result['report'].get('issues',[]) if result['report'] else []
    text='Let’s check '+result['course']['name']+'. '+result['message']
    text+=' '+str(len(result['documents']))+' source records are available.'
    if issues:text+=' The last import reported '+str(len(issues))+' issue(s). Open Fix missing materials to see each file and the reason.'
    else:text+=' No file-specific failure is recorded; the file may have a different title, be outside the imported content, or use an unsupported format.'
    text+=' I have not refreshed Brightspace yet. Use Retry this class in Fix missing materials, then check the results; Upload a missing file is the fallback.'
    return {'text':text,'blocks':[],'rejected_blocks':0,'network_calls':0,'basis':'local_diagnostic',
            'actions':[{'type':'repair','label':'Fix missing materials','course_id':course}]}

def calendar_emphasis(item,profile=None):
    title=str(item.get('title',''))
    if re.search(r'\b(midterm|final exam|exam|examination|final assessment)\b',title,re.I):
        return {'category':'exam','label':'Exam','reason':'Exam wording in the calendar title; confirm the event details.','study_prompt':'Help me prepare for '+title+'. Use the available course materials and ask what I need to focus on.'}
    if item.get('effort')=='heavy' or re.search(r'\b(LBO|leveraged buyout|capstone|final project|term project|term paper|financial model|valuation model)\b',title,re.I):
        return {'category':'major','label':'Major assignment','reason':item.get('effort_reason') or 'Project/model wording in the title; suggested emphasis, not a grade weight.','study_prompt':'Help me work through '+title+'. Start by checking the assignment requirements and ask how I want help.'}
    return {'category':'standard','label':'Calendar item','reason':'No exam or major-project signal identified.','study_prompt':'Help me with '+title+'. Ask what I want to work on.'}
