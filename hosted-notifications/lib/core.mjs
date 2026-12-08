import {createHash,createHmac,randomBytes,timingSafeEqual} from 'node:crypto';
import {Temporal} from '@js-temporal/polyfill';
export class AppError extends Error{constructor(message,status=400){super(message);this.status=status;}}
export const hash=s=>createHash('sha256').update(String(s)).digest('hex');
export const hmac=s=>createHmac('sha256',process.env.AW_SIGNING_SECRET||'missing-signing-secret').update(s).digest('hex');
export const constant=(a,b)=>typeof a==='string'&&typeof b==='string'&&a.length===b.length&&timingSafeEqual(Buffer.from(a),Buffer.from(b));
export function accountId(token){if(typeof token!=='string'||!/^[-_A-Za-z0-9]{43,100}$/.test(token))throw new AppError('Connect this device first.',401);return hash(token);}
export function clean(s,max=200){if(typeof s!=='string'||!s.trim()||s.length>max)throw new AppError('Check the reminder fields.');return s.replace(/[\r\n\x00-\x1f]+/g,' ').trim();}
export function email(s){s=clean(s,254).toLowerCase();if(!/^[^\s<>@,;]+@[^\s<>@,;]+\.[A-Za-z]{2,}$/.test(s))throw new AppError('Enter one email address.');return s;}
export function allowed(address){const list=(process.env.AW_ALLOWED_EMAILS||'').toLowerCase().split(',').map(x=>x.trim());return list.includes(address);}
export function validateSnapshot(s){
 if(!s||typeof s!=='object'||JSON.stringify(s).length>180000)throw new AppError('Reminder sync is too large.');
 const p=s.preferences;if(!p||typeof p.enabled!=='boolean'||!['daily','weekly','important'].includes(p.frequency)||!/^([01]\d|2[0-3]):[0-5]\d$/.test(p.time))throw new AppError('Check reminder timing.');
 try{Temporal.Now.zonedDateTimeISO(p.timezone);}catch{throw new AppError('Check your timezone.');}
 for(const key of ['assignments','exams','progress','changes'])if(typeof p[key]!=='boolean')throw new AppError('Check notification categories.');
 for(const key of ['major_days','small_days'])if(!Number.isInteger(p[key])||p[key]<0||p[key]>30)throw new AppError('Choose 0–30 reminder days.');
 if(!Array.isArray(s.items)||s.items.length>500||!Array.isArray(s.changes)||s.changes.length>20)throw new AppError('Too many reminder records.');
 const items=s.items.map(i=>{if(!/^[a-f0-9]{24}$/.test(i.key)||!['standard','major','exam'].includes(i.category)||!Number.isFinite(Date.parse(i.due_at)))throw new AppError('Check the saved deadline.');return {key:i.key,title:clean(i.title),course:clean(i.course,120),due_at:i.due_at,all_day:!!i.all_day,conflict:!!i.conflict,category:i.category};});
 const changes=p.changes?s.changes.map(c=>{if(!Number.isFinite(Date.parse(c.saved_at)))throw new AppError('Check source update time.');return {title:clean(c.title),course:clean(c.course,120),version:clean(c.version,80),saved_at:c.saved_at};}):[];
 let practice=null;
 if(p.progress&&s.practice){const r=s.practice;if(!Number.isInteger(r.correct)||!Number.isInteger(r.total)||r.total<1||r.total>100||r.correct<0||r.correct>r.total||!['AI_assessed','student_reported'].includes(r.kind)||!Number.isFinite(Date.parse(r.saved_at)))throw new AppError('Check recorded practice counts.');practice={id:clean(r.id,80),course:clean(r.course,120),correct:r.correct,total:r.total,percent:Math.round(100*r.correct/r.total),next_step:clean(r.next_step),kind:r.kind,saved_at:r.saved_at};}
 return {preferences:Object.fromEntries(['enabled','frequency','time','timezone','assignments','exams','progress','changes','major_days','small_days'].map(k=>[k,p[k]])),items,changes,practice,source_synced_at:Number.isFinite(Date.parse(s.source_synced_at))?s.source_synced_at:null};
}
export function nextSlot(p,now=new Date()){
 const z=Temporal.Instant.from(now.toISOString()).toZonedDateTimeISO(p.timezone);const [hour,minute]=p.time.split(':').map(Number);
 for(let n=0;n<9;n++){const day=z.toPlainDate().add({days:n});if(p.frequency==='weekly'&&day.dayOfWeek!==7)continue;const next=day.toZonedDateTime({timeZone:p.timezone,plainTime:{hour,minute}});if(next.epochMilliseconds>now.getTime()+1000)return new Date(Number(next.epochMilliseconds));}
 throw new AppError('Could not schedule the next reminder.');
}
export function reportFor(snapshot,now=new Date(),seen=[]){
 const p=snapshot.preferences;const z=Temporal.Instant.from(now.toISOString()).toZonedDateTimeISO(p.timezone);const today=z.toPlainDate();
 const items=[];const duplicates=new Set();
 for(const item of snapshot.items){const instant=Temporal.Instant.from(new Date(item.due_at).toISOString());const due=instant.toZonedDateTimeISO(p.timezone);const day=item.all_day?Temporal.PlainDate.from(item.due_at.slice(0,10)):due.toPlainDate();const days=today.until(day).days;const major=item.category!=='standard';
  if(days<0||(!item.all_day&&instant.epochMilliseconds<now.getTime())||(item.category==='exam'?!p.exams:!p.assignments))continue;
  const horizon=p.frequency==='weekly'?7:major?p.major_days:p.small_days;if(days>horizon||(p.frequency==='important'&&(!major||![p.major_days,7,3,1,0].includes(days))))continue;
  const signal='due:'+item.key+':'+item.due_at+':'+days;if(p.frequency==='important'&&seen.includes(signal))continue;
  const dup=item.course+'|'+item.title+'|'+item.due_at;if(duplicates.has(dup))continue;duplicates.add(dup);
  items.push({...item,days,signal,day:days===0?'Today':days===1?'Tomorrow':day.toLocaleString('en-US',{month:'short',day:'numeric'}),time:item.all_day?'Time not provided':new Intl.DateTimeFormat('en-US',{timeZone:p.timezone,hour:'numeric',minute:'2-digit'}).format(new Date(item.due_at))});
 }
 items.sort((a,b)=>a.due_at.localeCompare(b.due_at));
 const recent=r=>r&&Date.parse(r.saved_at)<=now.getTime()&&now.getTime()-Date.parse(r.saved_at)<=7*86400000;
 let practice=p.progress&&recent(snapshot.practice)?snapshot.practice:null;if(p.frequency==='important'&&practice&&seen.includes('practice:'+practice.id))practice=null;
 const changes=p.changes?snapshot.changes.filter(c=>recent(c)&&(p.frequency!=='important'||!seen.includes('change:'+c.version))):[];
 const subject=items.length?'Due: '+items.slice(0,2).map(i=>(i.conflict?'CHECK DATE: ':'')+i.title.slice(0,40)+' — '+i.day.toLowerCase()+', '+i.time.toLowerCase()).join(' | ')+(items.length>2?' +'+(items.length-2)+' more':''):practice?practice.course+' practice: '+practice.percent+'%':changes.length?'Course update: '+changes[0].title:'No upcoming reminders';
 return {subject,items,practice,changes,date:today.toLocaleString('en-US',{weekday:'long',month:'long',day:'numeric'}),timezone:p.timezone,source_synced_at:snapshot.source_synced_at,empty:!items.length&&!practice&&!changes.length,signals:[...items.map(i=>i.signal),...(practice?['practice:'+practice.id]:[]),...changes.map(c=>'change:'+c.version)]};
}
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
export function render(report,unsubscribeUrl){
 const cards=report.items.slice(0,2).map((i,n)=>`<tr><td style="padding-bottom:14px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border:1px solid #dfe6eb;border-radius:16px;background:#fff"><tr><td style="padding:22px;border-left:4px solid ${n?'#8a6f9e':'#417f95'};border-radius:16px"><div style="font-size:14px;color:#5a7180">${esc(i.course)}</div><div style="font-size:23px;font-weight:bold;color:#122d42;margin:8px 0 15px">${esc(i.title)}</div><span style="font-size:15px;color:#435c6d">${esc(i.day)} &nbsp;</span><b style="font-size:20px;color:#122d42">${esc(i.time)}</b>${i.conflict?'<p style="font-size:13px;color:#a33e22">Saved dates disagree. Check the original.</p>':''}</td></tr></table></td></tr>`).join('');
 const r=report.practice;const practice=r?`<tr><td style="padding:22px;background:#e8eff3;border-radius:16px"><div style="font-size:14px;color:#526b7c">${esc(r.course)} · LAST PRACTICE</div><table role="presentation" width="100%"><tr><td style="font-size:46px;font-weight:bold;color:#122d42;padding:12px 0">${r.percent}%</td><td align="right" style="font-size:14px;color:#526b7c">${r.correct} of ${r.total} correct<br>${r.kind==='AI_assessed'?'AI-assessed':'Student-recorded'}</td></tr></table><div style="font-size:15px;color:#122d42;line-height:1.5"><b>Next:</b> ${esc(r.next_step)}</div></td></tr>`:'';
 const fresh=report.source_synced_at?'Course calendar last synced '+new Intl.DateTimeFormat('en-US',{timeZone:report.timezone,month:'short',day:'numeric',hour:'numeric',minute:'2-digit'}).format(new Date(report.source_synced_at)):'Saved copies · source sync time unavailable';
 const html=`<!doctype html><html lang="en"><body style="margin:0;background:#edf1f4;font-family:Arial,Helvetica,sans-serif"><table role="presentation" width="100%"><tr><td align="center" style="padding:24px 12px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:580px;background:#f6f8f9;border-radius:24px"><tr><td style="padding:30px 28px;background:#122d42;border-radius:24px 24px 0 0"><div style="font-size:11px;color:#b6d2df;letter-spacing:2px">ACADEMIC WEAPON</div><h1 style="font-size:30px;font-weight:normal;color:white;margin:18px 0 8px">${report.items.length?report.items.length+' upcoming deadlines':'Your study update'}</h1><div style="font-size:13px;color:#b6d2df">${esc(report.date)} · ${esc(report.timezone)}</div></td></tr><tr><td style="padding:24px"><table role="presentation" width="100%">${cards}${report.items.length>2?'<tr><td style="padding:0 0 20px;color:#526b7c">+'+(report.items.length-2)+' more in your calendar.</td></tr>':''}${practice}${report.changes.length?'<tr><td style="padding:20px 0;color:#526b7c;font-size:14px">Updated material: '+esc(report.changes[0].title)+'. Review in Study tools.</td></tr>':''}<tr><td style="padding-top:24px;text-align:center;font-size:14px;color:#435c6d">Open Academic Weapon on your Mac to continue.</td></tr></table></td></tr><tr><td style="padding:0 24px 24px;text-align:center;font-size:12px;color:#718491;line-height:1.6">${esc(fresh)}${r?'<br>Practice assessments are not official grades.':''}<br><a style="color:#526b7c" href="${esc(unsubscribeUrl)}">Turn emails off</a></td></tr></table></td></tr></table></body></html>`;
 const text=[report.subject,report.date+' · '+report.timezone,'',...report.items.slice(0,2).map(i=>`${i.course} | ${i.title} | ${i.day}, ${i.time}${i.conflict?' | CHECK CONFLICTING DATES':''}`),...(report.items.length>2?['+'+(report.items.length-2)+' more in your calendar.']:[]),...(r?['',`${r.course} last practice: ${r.percent}% (${r.correct}/${r.total}; ${r.kind}).`,'Next: '+r.next_step]:[]),'',fresh,'Open Academic Weapon on your Mac.','Turn emails off: '+unsubscribeUrl].join('\n');return {html,text};
}
export function newGeneration(){return randomBytes(16).toString('hex');}
