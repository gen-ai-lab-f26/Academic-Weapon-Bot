"""Bounded local study tools. No network calls or inferred mastery."""
import re
import uuid
from datetime import datetime
from zoneinfo import ZoneInfo
from . import materials


def active_course(course):
    if not any(c['id'] == course for c in materials.library()['courses']):
        raise ValueError('Choose an active class first.')


def learning_record(course, action='read', entry=None, enabled=None, key=None):
    active_course(course)
    with materials._LOCK:
        db = materials._load()
        record = db.setdefault('learning_records', {}).setdefault(course, {'enabled': True, 'entries': []})
        if action == 'save':
            if not isinstance(entry, dict): raise ValueError('Enter a learning note.')
            topic = materials._text(entry.get('topic'), 120, 'topic')
            note = materials._text(entry.get('note'), 500, 'learning note')
            status = entry.get('status')
            if status not in ('needs_practice', 'practised', 'rechecked'): raise ValueError('Choose a practice status.')
            if key and not any(e['id'] == key for e in record['entries']): raise ValueError('Learning note not found.')
            record['entries'] = [e for e in record['entries'] if e['id'] != key]
            if len(record['entries']) >= 50: raise ValueError('Keep up to 50 notes per class; remove one first.')
            record['entries'].append(dict(id=key or uuid.uuid4().hex, topic=topic, note=note,
                                         status=status, confirmed_by='student', updated_at=materials.stamp()))
        elif action == 'delete':
            if not any(e['id'] == key for e in record['entries']): raise ValueError('Learning note not found.')
            record['entries'] = [e for e in record['entries'] if e['id'] != key]
        elif action == 'clear': record['entries'] = []
        elif action != 'read': raise ValueError('Unknown learning action.')
        if action != 'read': materials._save(db)
        return dict(enabled=True, entries=[dict(e) for e in record['entries']])


def relevant_learning(course, question):
    record = learning_record(course)
    terms = set(materials._tokens(question))
    matches = [e for e in record['entries'] if terms.intersection(materials._tokens(e['topic']))]
    return (matches or record['entries'][-3:])[-5:]


def remember_observation(course, observation, student_messages):
    """Store only a bounded, explicitly evidenced learning observation, never mastery."""
    active_course(course)
    if not isinstance(observation, dict): return None
    topic=observation.get('topic'); note=observation.get('note'); quote=observation.get('student_quote'); status=observation.get('status')
    if not all(isinstance(x,str) and x.strip() for x in (topic,note,quote)): return None
    if len(topic)>120 or len(note)>500 or len(quote)<12 or len(quote)>500 or status not in ('needs_practice','practised'): return None
    if not any(quote.casefold() in m.casefold() for m in student_messages): return None
    with materials._LOCK:
        db=materials._load(); record=db.setdefault('learning_records',{}).setdefault(course,{'enabled':True,'entries':[]})
        existing=next((e for e in record['entries'] if e['topic'].casefold()==topic.casefold()),None)
        if existing and existing.get('confirmed_by')=='student': return None
        if not existing and len(record['entries'])>=50: return None
        item=dict(id=existing['id'] if existing else uuid.uuid4().hex,topic=topic,note=note,status=status,
                  student_quote=quote,confirmed_by='AI observation — editable',updated_at=materials.stamp())
        record['entries']=[e for e in record['entries'] if e['id']!=item['id']]+[item]
        record['entries']=record['entries'][-50:]; materials._save(db)
    return item


def planning_deadlines(course):
    """Up to three upcoming saved calendar excerpts; conflicts are not resolved."""
    active_course(course)
    today=datetime.now(ZoneInfo('America/New_York')).date().isoformat()
    with materials._LOCK:
        docs=list(materials._load()['materials'].values())
    candidates=[]
    for m in docs:
        if m['course_id']!=course or not m.get('active',True) or m['origin']!='calendar': continue
        match=re.search(r'Due as imported:.*?(\d{4}-\d{2}-\d{2})',m['text'])
        if match and match.group(1)>=today:candidates.append((match.group(1),m))
    sources=[]
    for _,m in sorted(candidates,key=lambda x:x[0])[:3]:
        excerpt=m['text'][:1800]
        sources.append(dict(id=m['id']+':plan',material_id=m['id'],title=m['title'],locator='Opening saved calendar excerpt',
            text=excerpt,source_url=m.get('source_url'),version=m['version'],saved_at=m['saved_at'],
            kind='assignment',origin='calendar',extraction_coverage='Saved calendar excerpt; not live verification'))
    return sources


def evidence_review(course, question, sources, assignment_context=None):
    """One initial bundle plus at most one additional lexical search, within class."""
    active_course(course)
    missing = []
    if assignment_context and not assignment_context.get('instructions_found'):
        missing.append('matching assignment directions')
    if assignment_context and not any(re.search(r'\brubric\b', p['text'], re.I) for p in sources):
        missing.append('rubric criteria')
    if not sources or not any(p.get('lexical_score',1)>0 for p in sources): missing.append('matching course excerpts')
    extra = []; searched = bool(missing)
    if missing:
        query = ((assignment_context or {}).get('title') or question) + ' ' + ('rubric requirements directions' if assignment_context else 'explanation examples')
        extra = materials.retrieve(course, query, limit=4, fallback=False)
    # Preserve instruction passages first, then new documents before duplicate chunks.
    result = list(sources[:10]); seen = {p['id'] for p in result}
    for p in extra:
        if p['id'] not in seen and len(result) < 12: result.append(p); seen.add(p['id'])
    if assignment_context:
        if any(p['kind'] == 'assignment' and p.get('origin') != 'calendar' for p in extra):
            # A lexical match is not proof these directions belong to the requested task.
            missing = [m for m in missing if m != 'matching course excerpts']
        if any(re.search(r'\brubric\b', p['text'], re.I) for p in result): missing = [m for m in missing if m != 'rubric criteria']
    elif any(p.get('lexical_score',1)>0 for p in result): missing = []
    return result, dict(additional_searches=int(searched), gaps=missing,
                        coverage='Selected saved excerpts only; a search miss does not prove a source is absent.',
                        checked_at=materials.stamp())


def study_request(value):
    if value is None: return None
    if not isinstance(value, dict): raise ValueError('Choose a study tool.')
    tool = value.get('tool')
    if tool == 'assignment_brief':
        return {'tool': tool, 'title': materials._text(value.get('title'), 300, 'assignment title')}
    if tool != 'session_plan': raise ValueError('Choose a study tool.')
    minutes = value.get('minutes')
    if type(minutes) is not int or not 10 <= minutes <= 240: raise ValueError('Choose 10–240 available minutes.')
    progress = value.get('progress')
    if progress not in ('not_started', 'started', 'reviewing'): raise ValueError('Choose your progress.')
    focus = materials._text(value.get('focus'), 300, 'session focus')
    # A suggestion, not a prediction of task completion or a calendar modification.
    review = min(10, max(2, minutes // 5)); check = min(10, max(2, minutes // 6))
    return dict(tool=tool, minutes=minutes, progress=progress, focus=focus,
                suggested_minutes={'review_directions': review, 'focused_work': minutes-review-check, 'self_check': check},
                limitation='Fits the time provided; does not promise completion. No inferred availability or grade weights.')


def source_updates(course):
    active_course(course)
    with materials._LOCK:
        docs = list(materials._load()['materials'].values())
    updates = [dict(change, material_id=m['id'], title=m['title']) for m in docs
               if m['course_id'] == course and m.get('active', True) for change in m.get('changes', [])]
    return sorted(updates, key=lambda x: x['saved_at'], reverse=True)[:30]
