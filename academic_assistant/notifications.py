"""Opt-in local email digests. Deterministic content; never calls an AI provider."""
import hashlib
import html
import json
import os
import re
import smtplib
import ssl
import threading
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from . import materials

_SEND_LOCK=threading.Lock()
DEFAULTS=dict(delivery='local',enabled=False,email='',frequency='daily',time='08:00',timezone='America/New_York',assignments=True,exams=True,progress=False,changes=True,major_days=7,small_days=2)


def _store(db):
    return db.setdefault('notifications',dict(preferences=dict(DEFAULTS),completed=[],deliveries={},practice=[],last_error=None))


def _now(now=None):return (now or datetime.now(timezone.utc)).astimezone(timezone.utc)


def preferences(value=None):
    with materials._LOCK:
        db=materials._load();store=_store(db)
        if value is not None:
            if not isinstance(value,dict):raise ValueError('Check notification preferences.')
            p={**DEFAULTS,**store['preferences']}
            for k in DEFAULTS:
                if k in value:p[k]=value[k]
            if p['delivery'] not in ('local','hosted','student'):raise ValueError('Choose a notification delivery method.')
            for k in ('enabled','assignments','exams','progress','changes'):
                if type(p[k]) is not bool:raise ValueError('Choose which notifications to receive.')
            if not isinstance(p['email'],str) or len(p['email'])>254 or (p['email'] and not re.fullmatch(r'[A-Za-z0-9.!#$%&\x27*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?\.[A-Za-z]{2,}',p['email'])):raise ValueError('Enter one email address.')
            if p['enabled'] and not p['email']:raise ValueError('Enter an email address before enabling notifications.')
            if p['delivery']=='student':
                from . import student_reminders
                account=student_reminders.status()
                if account.get('connected') and p['email'].casefold()!=(account.get('email') or '').casefold():raise ValueError('Disconnect the current Google reminder account before changing the notification email, or use a separate local profile.')
            if p['frequency'] not in ('daily','weekly','important'):raise ValueError('Choose a notification frequency.')
            if not isinstance(p['time'],str) or not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d',p['time']):raise ValueError('Choose a delivery time.')
            try:ZoneInfo(p['timezone'])
            except (ZoneInfoNotFoundError,TypeError,ValueError):raise ValueError('Choose a valid timezone.') from None
            for k in ('major_days','small_days'):
                if type(p[k]) is not int or not 0<=p[k]<=30:raise ValueError('Choose 0–30 reminder days.')
            store['preferences']=p;store['last_error']=None;materials._save(db)
        return {**DEFAULTS,**store['preferences']}


def event_key(item):
    return hashlib.sha256((item.get('course','').casefold()+'|'+str(item.get('id') or item.get('title',''))).encode()).hexdigest()[:24]


def complete(key,done):
    if not isinstance(key,str) or not re.fullmatch(r'[a-f0-9]{24}',key) or type(done) is not bool:raise ValueError('Choose an assignment and completion status.')
    with materials._LOCK:
        db=materials._load();store=_store(db);keys=set(store['completed'])
        if done:keys.add(key)
        else:keys.discard(key)
        store['completed']=sorted(keys)[-2000:];materials._save(db)
    return {'key':key,'completed':done}


def record_practice(course,correct,total,topic,next_step,kind='student_reported',quote=None):
    if not any(c['id']==course for c in materials.library()['courses']):raise ValueError('Choose an active class.')
    if type(correct) is not int or type(total) is not int or not 1<=total<=100 or not 0<=correct<=total:raise ValueError('Enter the actual correct and total counts (up to 100).')
    topic=materials._text(topic,120,'practice topic');next_step=materials._text(next_step,200,'next step')
    if kind not in ('student_reported','AI_assessed'):raise ValueError('Choose a score source.')
    with materials._LOCK:
        db=materials._load();store=_store(db)
        row=dict(id=os.urandom(12).hex(),course_id=course,correct=correct,total=total,percent=round(100*correct/total),topic=topic,next_step=next_step,kind=kind,saved_at=materials.stamp())
        store['practice']=(store['practice']+[row])[-100:];materials._save(db)
    return row



def delete_practice(course,key):
    if not any(c['id']==course for c in materials.library()['courses']):raise ValueError('Choose an active class.')
    with materials._LOCK:
        db=materials._load();store=_store(db)
        if not any(r['id']==key and r['course_id']==course for r in store['practice']):raise ValueError('Practice result not found for this class.')
        store['practice']=[r for r in store['practice'] if r['id']!=key];materials._save(db)
    return {'deleted':True}


def record_ai_practice(course,value,question):
    """A scored attempt, explicitly labelled an AI assessment, not an official grade."""
    if not isinstance(value,dict):return None
    quote=value.get('student_quote');items=value.get('items')
    if not isinstance(quote,str) or not 12<=len(quote)<=1000 or quote.casefold() not in question.casefold():return None
    if not isinstance(items,list) or not 1<=len(items)<=100 or any(not isinstance(i,dict) or type(i.get('correct')) is not bool or (type(i.get('number')) is not int or not 1<=i['number']<=100) for i in items):return None
    if len({i['number'] for i in items})!=len(items):return None
    try:return record_practice(course,sum(i['correct'] for i in items),len(items),value.get('topic'),value.get('next_step'),'AI_assessed')
    except ValueError:return None


def status():
    from . import hosted_reminders, student_reminders
    p=preferences()
    with materials._LOCK:store=_store(materials._load())
    return dict(preferences=p,cloud=hosted_reminders.status(),student=student_reminders.status(),configured=bool(os.environ.get('AW_SMTP_HOST') and os.environ.get('AW_EMAIL_FROM')),
                completed=store['completed'],last_error=store.get('last_error'),
                delivery_mode='Local: the app and Mac must be running and online.',
                recent_deliveries=[dict(at=x.get('at'),status=x.get('status')) for x in list(store['deliveries'].values())[-5:]])


def _date(value):
    try:return datetime.fromisoformat(str(value).replace('Z','+00:00'))
    except ValueError:return None


def build_report(items,synced_at=None,now=None,sample=False):
    p=preferences();now=_now(now);tz=ZoneInfo(p['timezone']);local=now.astimezone(tz)
    with materials._LOCK:store=_store(materials._load())
    courses={c['id']:c['name'] for c in materials.library()['courses']};names={n.casefold() for n in courses.values()}
    selected=[];seen=set()
    for item in items:
        if item.get('course','').casefold() not in names:continue
        key=event_key(item)
        if key in store['completed']:continue
        due=_date(item.get('due_at'))
        if not due:continue
        no_time=bool(item.get('all_day') or item.get('time_provided') is False)
        if due.tzinfo is None:due=due.replace(tzinfo=tz)
        day=datetime.fromisoformat(item['due_at'][:10]).date() if no_time else due.astimezone(tz).date()
        days=(day-local.date()).days
        if days<0 or (not no_time and due<now):continue
        category=item.get('emphasis',{}).get('category','standard')
        exam=category=='exam';major=category in ('major','exam')
        if (exam and not p['exams']) or (not exam and not p['assignments']):continue
        horizon=7 if p['frequency']=='weekly' else p['major_days'] if major else p['small_days']
        if days>horizon or (p['frequency']=='important' and not major):continue
        duplicate=(item.get('course','').casefold(),item.get('title','').casefold(),item['due_at'])
        if duplicate in seen:continue
        seen.add(duplicate)
        label='Today' if days==0 else 'Tomorrow' if days==1 else day.strftime('%b %d').replace(' 0',' ')
        clock='Time not provided' if no_time else due.astimezone(tz).strftime('%I:%M %p').lstrip('0')
        selected.append(dict(key=key,title=' '.join(str(item['title']).split())[:200],course=' '.join(str(item['course']).split())[:120],due_at=item['due_at'],day=label,time=clock,
                             conflict=bool(item.get('deadline_conflict')),days=days,sort=day.isoformat()+('T23:59' if no_time else due.astimezone(tz).isoformat()[10:16])))
    selected.sort(key=lambda x:x['sort'])
    practice=None
    if p['progress']:
        practice=next((r for r in reversed(store['practice']) if r['course_id'] in courses and 0<= (now-(_date(r['saved_at']) or now)).total_seconds()<=7*86400),None)
        if practice:practice=dict(practice,course=courses[practice['course_id']])
    changes=[]
    if p['changes']:
        for c in courses:
            from .study_coach import source_updates
            for u in source_updates(c):
                if 0<=(now-(_date(u['saved_at']) or now)).total_seconds()<=7*86400:
                    changes.append(dict(title=u['title'],course=courses[c],saved_at=u['saved_at'],version=u['version']))
        changes=sorted(changes,key=lambda x:x['saved_at'],reverse=True)[:3]
    subject_parts=[('CHECK DATE: ' if i['conflict'] else '')+i['title'][:46]+' — '+i['day'].lower()+', '+i['time'].lower() for i in selected[:2]]
    if subject_parts:subject='Due: '+' | '.join(subject_parts)+(f' +{len(selected)-2} more' if len(selected)>2 else '')
    elif practice:subject=f"{practice['course'][:40]} practice: {practice['percent']}% — next step inside"
    elif changes:subject='Course update: '+changes[0]['title'][:70]
    else:subject='Academic Weapon — nothing new to report'
    freshness='Sync time unavailable'
    date=_date(synced_at) if synced_at else None
    if date:
        freshness='Saved sources · '+date.astimezone(tz).strftime('%b %d, %I:%M %p').replace(' 0',' ')
        if (now-date).total_seconds()>86400:freshness='Sources over 24h old · '+freshness
    return dict(subject=subject,date=local.strftime('%A, %B %d').replace(' 0',' '),timezone=p['timezone'],items=selected,
                practice=practice,changes=changes,freshness=freshness,sample=sample,
                empty=not(selected or practice or changes),preferences=p)


def sample_report():
    return dict(subject='Due tomorrow: Leadership reflection 5pm | LBO case 11pm',date='Wednesday, December 9',timezone='America/New_York',
        items=[dict(title='Leadership reflection',course='Professional Responsibility & Leadership',day='Tomorrow',time='5:00 PM',conflict=False),dict(title='LBO case',course='Private Equity Finance',day='Tomorrow',time='11:00 PM',conflict=False)],
        practice=dict(percent=70,correct=14,total=20,course='Physics',topic='Doppler shifts',next_step='Review missed Doppler questions. Try five new ones.',kind='AI_assessed'),changes=[],freshness='Illustrative preview · fictional dates and results',sample=True,empty=False)


def render_email(report):
    """Email-safe tables, inline CSS, no images, trackers, scripts or remote fonts."""
    esc=lambda s:html.escape(str(s),quote=True)
    rows=''
    for i,item in enumerate(report['items'][:2]):
        accent=('#417f95','#8a6f9e')[i%2]
        warning='<div style="color:#a33e22;font-size:13px;margin-top:8px">Saved dates disagree. Check the original.</div>' if item['conflict'] else ''
        rows+=f'''<tr><td style="padding:0 0 14px"><table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background:#ffffff;border:1px solid #dfe6eb;border-radius:16px"><tr><td style="padding:21px 22px;border-left:4px solid {accent};border-radius:16px"><div style="font-size:14px;color:#5a7180;line-height:1.5">{esc(item['course'])}</div><div style="font-size:23px;line-height:1.3;font-weight:600;color:#122d42;margin:6px 0 15px">{esc(item['title'])}</div><span style="font-size:15px;color:#435c6d">{esc(item['day'])}</span><span style="font-size:20px;font-weight:600;color:#122d42"> &nbsp; {esc(item['time'])}</span>{warning}</td></tr></table></td></tr>'''
    extra=f'<tr><td style="padding:0 4px 18px;font-size:14px;color:#526b7c">+{len(report["items"])-2} more upcoming items in your calendar.</td></tr>' if len(report['items'])>2 else ''
    practice=''
    if report.get('practice'):
        p=report['practice'];kind='AI-assessed practice' if p['kind']=='AI_assessed' else 'Student-recorded practice'
        practice=f'''<tr><td style="padding:10px 0 20px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#e8eff3;border-radius:16px"><tr><td style="padding:22px"><div style="font-size:12px;color:#526b7c;letter-spacing:1px">{esc(p['course'])} · PRACTICE</div><table role="presentation" width="100%"><tr><td style="font-size:46px;font-weight:600;color:#122d42;padding:10px 0">{p['percent']}%</td><td align="right" style="color:#526b7c;font-size:14px">{p['correct']} of {p['total']} correct<br>{kind}</td></tr></table><div style="font-size:15px;color:#122d42;line-height:1.6"><b>Next:</b> {esc(p['next_step'])}</div></td></tr></table></td></tr>'''
    change=''
    if report.get('changes'):
        change='<tr><td style="padding:0 4px 20px;font-size:14px;color:#526b7c"><b>Updated material:</b> '+esc(report['changes'][0]['title'])+'. Review the changes in Study tools.</td></tr>'
    title=f'{len(report["items"])} upcoming '+('deadline' if len(report['items'])==1 else 'deadlines') if report['items'] else 'Your study update' if not report['empty'] else 'No upcoming reminders'
    app_url=os.environ.get('AW_APP_URL','').strip()
    # Never ship a loopback/development URL as a supposedly useful mobile email link.
    if re.fullmatch(r'https://[A-Za-z0-9][A-Za-z0-9.-]+(?::443)?(?:/[A-Za-z0-9_./-]*)?',app_url) and not re.search(r'https://(?:localhost|127\.|0\.|\[)',app_url):
        action=f'<a href="{esc(app_url)}" style="display:inline-block;background:#15374e;border-radius:25px;padding:15px 28px;color:#ffffff;text-decoration:none;font-size:15px">Open Academic Weapon</a><div style="margin-top:14px;font-size:12px"><a href="{esc(app_url)}#notifications" style="color:#526b7c">Manage notifications</a></div>'
    else:action='<span style="font-size:14px;color:#435c6d">Open Academic Weapon on your Mac.<br>Turn emails off in Setup &amp; help → Notifications.</span>'
    assessment_note='<br>Practice assessment, not an official grade.' if report.get('practice') else ''
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(report['subject'])}</title></head><body style="margin:0;background:#edf1f4;font-family:Arial,Helvetica,sans-serif"><div style="display:none;max-height:0;overflow:hidden">{esc(report['subject'])}</div><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="padding:28px 12px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:580px;background:#f6f8f9;border-radius:24px"><tr><td style="padding:30px 28px;background:#122d42;border-radius:24px 24px 0 0"><div style="font-size:11px;letter-spacing:2px;color:#b6d2df">ACADEMIC WEAPON</div><div style="font-size:30px;line-height:1.2;color:#ffffff;margin:18px 0 8px">{title}</div><div style="font-size:13px;color:#b6d2df">{esc(report['date'])} · {esc(report['timezone'])}</div></td></tr><tr><td style="padding:24px 24px 4px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rows}{extra}{practice}{change}<tr><td style="padding:4px 0 22px;text-align:center">{action}</td></tr></table></td></tr><tr><td style="padding:0 28px 24px;text-align:center;font-size:11px;line-height:1.6;color:#718491">{esc(report['freshness'])}{assessment_note}</td></tr></table></td></tr></table></body></html>'''


def plain_email(report):
    lines=[report['subject'],report['date']+' · '+report['timezone'],'']
    for i in report['items'][:2]:lines.append(f"{i['course']} | {i['title']} | {i['day']}, {i['time']}"+(' | CHECK CONFLICTING DATES' if i['conflict'] else ''))
    if len(report['items'])>2:lines.append('+'+str(len(report['items'])-2)+' more upcoming items in your calendar.')
    p=report.get('practice')
    if p:lines+=['',f"{p['course']} practice: {p['percent']}% ({p['correct']}/{p['total']}; {p['kind']}).",'Next: '+p['next_step']]
    if report.get('changes'):lines+=['','Updated material: '+report['changes'][0]['title']]
    return '\n'.join(lines+['',report['freshness'],'Open Academic Weapon on your Mac. Manage notifications in Setup & help.'])


def send_email(report,recipient):
    # Only server-configured SMTP destinations/credentials; no client-supplied hosts.
    host=os.environ.get('AW_SMTP_HOST');sender=os.environ.get('AW_EMAIL_FROM');mode=os.environ.get('AW_SMTP_SECURITY','ssl')
    if not host or not sender:raise ValueError('Email delivery needs app-owner SMTP setup. Preview works without it.')
    if mode not in ('ssl','starttls'):raise ValueError('Email delivery requires encrypted SMTP.')
    if not re.fullmatch(r'[^\s<>@,;]+@[^\s<>@,;]+',sender):raise ValueError('Check the configured sender address.')
    msg=EmailMessage();msg['Subject']=report['subject'];msg['From']=sender;msg['To']=recipient
    msg.set_content(plain_email(report));msg.add_alternative(render_email(report),subtype='html')
    try:
        port=int(os.environ.get('AW_SMTP_PORT','465' if mode=='ssl' else '587'))
        factory=smtplib.SMTP_SSL if mode=='ssl' else smtplib.SMTP
        kwargs=dict(timeout=20)
        if mode=='ssl':kwargs['context']=ssl.create_default_context()
        with factory(host,port,**kwargs) as smtp:
            if mode=='starttls':smtp.ehlo();smtp.starttls(context=ssl.create_default_context());smtp.ehlo()
            if os.environ.get('AW_SMTP_USERNAME'):smtp.login(os.environ['AW_SMTP_USERNAME'],os.environ.get('AW_SMTP_PASSWORD',''))
            refused=smtp.send_message(msg)
            if refused:raise ValueError("Recipient refused")
    except Exception:raise ValueError('Email delivery failed or is uncertain. Check the inbox and SMTP setup before retrying.') from None


def deliver(report,key,now=None):
    """Reserve before send; an uncertain send is not silently retried."""
    with _SEND_LOCK:
        p=preferences()
        if not p['enabled'] or not p['email']:return {'sent':False,'reason':'disabled'}
        with materials._LOCK:
            db=materials._load();store=_store(db)
            key=hashlib.sha256((p['email']+'|'+key).encode()).hexdigest()
            if key in store['deliveries']:return {'sent':False,'reason':'already_attempted'}
            if store.get('last_error'):return {'sent':False,'reason':'review_delivery_error'}
            at=_now(now).isoformat()
            if report.get('preferences') and report['preferences']!=p:return {'sent':False,'reason':'preferences_changed'}
            if any(i.get('key') in store['completed'] for i in report['items']):return {'sent':False,'reason':'completion_changed'}
            store['deliveries'][key]=dict(status='reserved',at=at,signals=report.get('_signals',[]));store['deliveries']=dict(list(store['deliveries'].items())[-1000:]);materials._save(db)
        latest=preferences()
        if not latest['enabled'] or latest['email']!=p['email']:
            with materials._LOCK:
                db=materials._load();_store(db)['deliveries'][key]=dict(status='cancelled',at=at);materials._save(db)
            return {'sent':False,'reason':'preferences_changed'}
        try:send_email(report,p['email']);outcome='sent';error=None
        except ValueError as exc:outcome='uncertain';error=str(exc)
        with materials._LOCK:
            db=materials._load();store=_store(db);store['deliveries'][key]=dict(status=outcome,at=at,signals=report.get('_signals',[]));store['last_error']=error;materials._save(db)
        if error:raise ValueError(error)
        return dict(sent=True,at=at)


def tick(items,synced_at=None,now=None):
    p=preferences();now=_now(now);local=now.astimezone(ZoneInfo(p['timezone']))
    if p['delivery'] in ('hosted','student'):return {'sent':False,'reason':'hosted_delivery_selected'}
    if status()['cloud'].get('enabled'):return {'sent':False,'reason':'hosted_cancellation_pending'}
    if not p['enabled'] or not status()['configured']:return {'sent':False,'reason':'not_enabled_or_configured'}
    if local.strftime('%H:%M')<p['time']:return {'sent':False,'reason':'not_time'}
    if p['frequency']=='weekly' and local.weekday()!=6:return {'sent':False,'reason':'weekly_sunday'}
    report=build_report(items,synced_at,now)
    if report['empty']:return {'sent':False,'reason':'nothing_new'}
    if p['frequency']=='important':
        report['items']=[i for i in report['items'] if i['days'] in {p['major_days'],7,3,1,0}]
        with materials._LOCK:
            deliveries=_store(materials._load())['deliveries']
        attempted={signal for d in deliveries.values() for signal in d.get('signals',[])}
        def signal(item):return 'due:'+item['key']+':'+item['due_at']+':'+str(item['days'])
        report['items']=[i for i in report['items'] if signal(i) not in attempted]
        report['changes']=[c for c in report['changes'] if 'change:'+c['version'] not in attempted]
        if report['practice'] and 'practice:'+report['practice']['id'] in attempted:report['practice']=None
        report['_signals']=[signal(i) for i in report['items']]+['change:'+c['version'] for c in report['changes']]+(['practice:'+report['practice']['id']] if report['practice'] else [])
        if not report['_signals']:return {'sent':False,'reason':'nothing_new'}
        # Rebuild the subject from the filtered contents rather than mention already-sent items.
        report['subject']=('Due: '+' | '.join(('CHECK DATE: ' if i['conflict'] else '')+i['title'][:46]+' — '+i['day'].lower()+', '+i['time'].lower() for i in report['items'][:2])) if report['items'] else (report['practice']['course']+' practice: '+str(report['practice']['percent'])+'%' if report['practice'] else 'Course update: '+report['changes'][0]['title'][:70])
        key='important:'+hashlib.sha256(json.dumps(report['_signals']).encode()).hexdigest()
    else:key=p['frequency']+':'+local.date().isoformat()
    return deliver(report,key,now)


def start_worker(stop,calendar_provider):
    def run():
        while not stop.wait(60):
            try:
                p=preferences()
                from . import student_reminders
                if p['delivery']=='student' or student_reminders.status().get('enabled'):
                    student_reminders.push(calendar_provider())
                    if p['delivery']=='student':continue
                if p['delivery']=='hosted' or status()['cloud'].get('enabled'):
                    from . import hosted_reminders
                    hosted_reminders.push(calendar_provider())
                    if p['delivery']=='hosted':continue
                if not p['enabled']:continue
                value=calendar_provider();tick(value.get('items',[]),value.get('synced_at'))
            except Exception:
                # Never log addresses, coursework, scores, credentials or SMTP error details.
                pass
    thread=threading.Thread(target=run,daemon=True);thread.start();return thread
