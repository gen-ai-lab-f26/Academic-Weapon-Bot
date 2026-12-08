/* TEMPLATE ONLY. The local app generates the private pairing key when installed.
   Keep the generated copy in your OWN private Google Apps Script project. */
const AW_INSTALL_KEY = '__PAIRING_KEY__';

function setupAcademicWeapon() {
  if (!/^[-_A-Za-z0-9]{43}$/.test(AW_INSTALL_KEY)) throw Error('Copy the installer from your local app first.');
  const owner = Session.getEffectiveUser().getEmail();
  if (!owner) throw Error('Google did not identify your account. Use a supported personal Google account.');
  const p = PropertiesService.getScriptProperties();
  const lock = LockService.getScriptLock(); lock.waitLock(5000);
  try {
    if (p.getProperty('AW_KEY') && p.getProperty('AW_KEY') !== AW_INSTALL_KEY) throw Error('This project is already paired. Create a new private project for another local profile.');
    p.setProperties({AW_KEY:AW_INSTALL_KEY, AW_OWNER:owner});
    const triggers = ScriptApp.getProjectTriggers().filter(t => t.getHandlerFunction() === 'runAcademicWeapon');
    if (!triggers.length) ScriptApp.newTrigger('runAcademicWeapon').timeBased().everyMinutes(15).create();
  } finally { lock.releaseLock(); }
  console.log('Setup ready. Deploy as a web app, executing as your account. Paste its /exec URL into your local app.');
}
function awHash(value) { return Utilities.base64EncodeWebSafe(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256,value)).replace(/=+$/,''); }
function awEqual(a,b) { let n=0; if(typeof a!=='string'||typeof b!=='string'||a.length!==b.length)return false;for(let i=0;i<a.length;i++)n|=a.charCodeAt(i)^b.charCodeAt(i);return n===0; }
function awProps() { return PropertiesService.getScriptProperties(); }
function awState() { return JSON.parse(awProps().getProperty('AW_STATE') || '{"off":false,"deliveries":[],"tests":[]}'); }
function awSaveState(s) { s.deliveries=s.deliveries.slice(-24);s.tests=s.tests.slice(-6);awProps().setProperty('AW_STATE',JSON.stringify(s)); }
function awJson(value) { return ContentService.createTextOutput(JSON.stringify(value)).setMimeType(ContentService.MimeType.JSON); }
function awEscape(s) { return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
function awText(s,max) { if(typeof s!=='string'||!s.trim()||s.length>max)throw Error('fields');return s.replace(/[\x00-\x1f]/g,' ').trim(); }
function awValidate(s) {
  if(!s||JSON.stringify(s).length>120000)throw Error('size');
  const p=s.preferences;
  if(!p||typeof p.enabled!=='boolean'||!['daily','weekly','important'].includes(p.frequency)||!/^([01]\d|2[0-3]):[0-5]\d$/.test(p.time))throw Error('fields');
  Utilities.formatDate(new Date(),awText(p.timezone,80),'yyyy-MM-dd');
  for(const k of ['assignments','exams','progress','changes'])if(typeof p[k]!=='boolean')throw Error('fields');
  for(const k of ['major_days','small_days'])if(!Number.isInteger(p[k])||p[k]<0||p[k]>30)throw Error('fields');
  if(!Array.isArray(s.items)||s.items.length>500||!Array.isArray(s.changes)||s.changes.length>20)throw Error('size');
  const items=s.items.map(i=>{if(!/^[a-f0-9]{24}$/.test(i.key)||!['standard','major','exam'].includes(i.category)||!Number.isFinite(Date.parse(i.due_at)))throw Error('fields');return {key:i.key,title:awText(i.title,200),course:awText(i.course,120),due_at:i.due_at,all_day:!!i.all_day,conflict:!!i.conflict,category:i.category};});
  const changes=p.changes?s.changes.map(i=>({title:awText(i.title,200),course:awText(i.course,120),saved_at:awText(i.saved_at,40),version:awText(i.version,80)})):[];
  let practice=null;
  if(p.progress&&s.practice){const r=s.practice;if(!Number.isInteger(r.correct)||!Number.isInteger(r.total)||r.total<1||r.total>100||r.correct<0||r.correct>r.total||!['AI_assessed','student_reported'].includes(r.kind)||!Number.isFinite(Date.parse(r.saved_at)))throw Error('fields');practice={id:awText(r.id,80),course:awText(r.course,120),correct:r.correct,total:r.total,percent:Math.round(100*r.correct/r.total),next_step:awText(r.next_step,200),kind:r.kind,saved_at:r.saved_at};}
  const preferences={};for(const k of ['enabled','frequency','time','timezone','assignments','exams','progress','changes','major_days','small_days'])preferences[k]=p[k];
  return {preferences,items,changes,practice,source_synced_at:Number.isFinite(Date.parse(s.source_synced_at))?s.source_synced_at:null};
}
function awReadSnapshot() {
  const p=awProps(),meta=JSON.parse(p.getProperty('AW_META')||'null');if(!meta)return null;
  let encoded='';for(let i=0;i<meta.count;i++)encoded+=p.getProperty('AW_DATA_'+meta.slot+'_'+i)||'';
  if(awHash(encoded)!==meta.hash)throw Error('storage');
  return JSON.parse(Utilities.newBlob(Utilities.base64DecodeWebSafe(encoded)).getDataAsString());
}
function awWriteSnapshot(s) {
  const p=awProps(),old=JSON.parse(p.getProperty('AW_META')||'null'),slot=old?.slot===0?1:0;
  const encoded=Utilities.base64EncodeWebSafe(JSON.stringify(s)),count=Math.ceil(encoded.length/8000),values={};
  if(count>40)throw Error('size');
  for(let i=0;i<count;i++)values['AW_DATA_'+slot+'_'+i]=encoded.slice(i*8000,(i+1)*8000);
  p.setProperties(values);p.setProperty('AW_META',JSON.stringify({slot,count,hash:awHash(encoded)}));
  if(old)for(let i=0;i<old.count;i++)p.deleteProperty('AW_DATA_'+old.slot+'_'+i);
}
function awPublic(s) {
  const snapshot=awReadSnapshot();return {service:'student-owned-google',installation:awHash(awProps().getProperty('AW_KEY')).slice(0,16),email:awProps().getProperty('AW_OWNER'),enabled:!!(snapshot?.preferences.enabled&&!s.off),unsubscribed:!!s.off,last_synced_at:s.synced_at||null,error:s.error||null,deliveries:s.deliveries.map(d=>({at:d.at,status:d.status})),test_pending:!!s.test_at};
}
function doPost(e) {
  const p=awProps();let b;
  try {
    if(e?.parameter?.action==='off'){
      if(!awEqual(e.parameter.sig,awHash('off:'+p.getProperty('AW_KEY'))))return awJson({error:'Unauthorized.'});
      const lock=LockService.getScriptLock();lock.waitLock(5000);try{const s=awState();s.off=true;s.test_at=null;awSaveState(s);}finally{lock.releaseLock();}return awJson({off:true});
    }
    if(!e?.postData?.contents||e.postData.contents.length>180000)return awJson({error:'Request invalid.'});
    b=JSON.parse(e.postData.contents);
    if(!p.getProperty('AW_KEY')||!awEqual(awHash(b.key||''),awHash(p.getProperty('AW_KEY'))))return awJson({error:'Unauthorized.'});
    const lock=LockService.getScriptLock();lock.waitLock(5000);
    try {
      const s=awState();
      if(b.action==='sync'){
        const snapshot=awValidate(b.snapshot);
        if(b.reactivate===true){s.off=false;s.error=null;}
        awWriteSnapshot(snapshot);s.synced_at=new Date().toISOString();
        if(!snapshot.preferences.enabled)s.test_at=null;
        awSaveState(s);
      } else if(b.action==='test') {
        if(b.consent!==true||!/^[-_a-f0-9]{16,64}$/.test(b.request_id||''))throw Error('consent');
        const snapshot=awReadSnapshot();if(!snapshot?.preferences.enabled||s.off||s.error)throw Error('inactive');
        const day=new Date().toISOString().slice(0,10),id=day+':'+b.request_id;
        if(!s.tests.includes(id)){if(s.tests.filter(x=>x.startsWith(day+':')).length>=3)throw Error('test_limit');s.tests.push(id);s.test_at=Date.now()+60000;s.test_id=id;awSaveState(s);ScriptApp.newTrigger('runAcademicWeapon').timeBased().after(60000).create();}
      } else if(b.action==='off') {s.off=true;s.test_at=null;awSaveState(s);}
      else if(b.action!=='status')throw Error('action');
      return awJson(awPublic(s));
    } finally {lock.releaseLock();}
  } catch(err) {return awJson({error:'The Google reminder action was not confirmed. Check your setup, quota and status before retrying.'});}
}
function doGet(e) {
  const sig=e?.parameter?.sig;
  if(e?.parameter?.action==='off'&&awEqual(sig,awHash('off:'+awProps().getProperty('AW_KEY'))))return HtmlService.createHtmlOutput('<h1>Turn reminder emails off?</h1><form method="post" target="_top" action="'+awEscape(ScriptApp.getService().getUrl())+'"><input type="hidden" name="action" value="off"><input type="hidden" name="sig" value="'+awEscape(sig)+'"><button type="submit">Turn off</button></form>');
  return ContentService.createTextOutput('Academic Weapon personal reminder endpoint. Use your paired local app.');
}
function awReport(snapshot,now,s) {
  const p=snapshot.preferences,tz=p.timezone,date=Utilities.formatDate(now,tz,'yyyy-MM-dd');
  const utcDay=x=>Date.parse(x+'T12:00:00Z');
  const rows=snapshot.items.filter(i=>{
    const day=i.all_day?i.due_at.slice(0,10):Utilities.formatDate(new Date(i.due_at),tz,'yyyy-MM-dd'),days=Math.round((utcDay(day)-utcDay(date))/86400000);
    if(days<0||(!i.all_day&&Date.parse(i.due_at)<now.getTime()))return false;
    if(i.category==='exam'?!p.exams:!p.assignments)return false;
    if(p.frequency==='important'&&i.category==='standard')return false;
    const ahead=p.frequency==='weekly'?7:i.category==='standard'?p.small_days:p.major_days;
    return days<=ahead&&(p.frequency!=='important'||[ahead,7,3,1,0].includes(days));
  }).sort((a,b)=>Date.parse(a.due_at)-Date.parse(b.due_at));
  const fresh=x=>Number.isFinite(Date.parse(x))&&now.getTime()>=Date.parse(x)&&now.getTime()-Date.parse(x)<=7*86400000;
  const practice=p.progress&&snapshot.practice&&fresh(snapshot.practice.saved_at)?snapshot.practice:null;
  const changes=p.changes?snapshot.changes.filter(c=>fresh(c.saved_at)):[];
  const signals=rows.map(i=>i.key+':'+date).concat(practice?['practice:'+practice.id]:[],changes.map(c=>'change:'+c.version));
  if(p.frequency==='important'&&signals.length&&signals.every(x=>(s.signals||[]).includes(awHash(x))))return {empty:true};
  const label=i=>i.all_day?i.due_at.slice(0,10)+' · time not provided':Utilities.formatDate(new Date(i.due_at),tz,'EEE, MMM d · h:mm a');
  const subject=rows.length?'Due: '+rows.slice(0,2).map(i=>i.title.slice(0,55)+' · '+label(i)).join(' | ')+(rows.length>2?' +'+(rows.length-2):''):practice?practice.course+' practice: '+practice.percent+'%':changes.length?'Updated: '+changes[0].title:'Your study update';
  const off=ScriptApp.getService().getUrl()+'?action=off&sig='+encodeURIComponent(awHash('off:'+awProps().getProperty('AW_KEY')));
  const lines=rows.slice(0,2).map(i=>i.course+' | '+i.title+' | '+label(i)+(i.conflict?' | Saved dates disagree; check the original.':''));
  if(rows.length>2)lines.push('+'+(rows.length-2)+' more items in your calendar.');
  if(practice)lines.push(practice.course+': '+practice.percent+'% ('+practice.correct+'/'+practice.total+', '+practice.kind+'). Next: '+practice.next_step);
  if(changes.length)lines.push('Updated material: '+changes[0].title+'. Review in the app.');
  const freshness='Course data last synced: '+(snapshot.source_synced_at||'not available')+'. New course changes need a new sync.';
  const cards=rows.slice(0,2).map(i=>'<div style="background:white;border-radius:16px;padding:22px;margin:16px 0;color:#122d42"><div style="color:#526b7c;font-size:14px">'+awEscape(i.course)+'</div><h2 style="font-size:23px">'+awEscape(i.title)+'</h2><b>'+awEscape(label(i))+'</b>'+(i.conflict?'<p>Saved dates disagree. Check the original.</p>':'')+'</div>').join('');
  const extra=lines.slice(Math.min(rows.length,2)).map(x=>'<p>'+awEscape(x)+'</p>').join('');
  return {empty:!rows.length&&!practice&&!changes.length,date,signals,subject:subject.slice(0,240),body:lines.concat('',freshness,'Open Academic Weapon on your Mac.','Turn emails off: '+off).join('\n'),htmlBody:'<div style="background:#edf1f4;padding:28px;font-family:Arial,sans-serif;max-width:580px;margin:auto"><div style="background:#122d42;color:white;padding:24px;border-radius:18px">ACADEMIC WEAPON<h1 style="font-size:28px">'+(rows.length?rows.length+' upcoming '+(rows.length===1?'deadline':'deadlines'):'Your study update')+'</h1></div>'+cards+extra+'<p style="font-size:12px;color:#526b7c">'+awEscape(freshness)+'</p><p>Open Academic Weapon on your Mac.</p><a href="'+awEscape(off)+'">Turn emails off</a></div>'};
}
function runAcademicWeapon() {
  const lock=LockService.getScriptLock();if(!lock.tryLock(5000))return;
  try {
    const s=awState(),snapshot=awReadSnapshot(),now=new Date();
    if(!snapshot?.preferences.enabled||s.off||s.error||!s.synced_at||now.getTime()-Date.parse(s.synced_at)>120*86400000)return;
    const p=snapshot.preferences,date=Utilities.formatDate(now,p.timezone,'yyyy-MM-dd'),clock=Utilities.formatDate(now,p.timezone,'HH:mm');
    const test=!!s.test_at&&now.getTime()>=s.test_at;
    if(!test&&(clock<p.time||p.frequency==='weekly'&&new Date(date+'T12:00:00Z').getUTCDay()!==0))return;
    const report=awReport(snapshot,now,s);if(!test&&report.empty)return;
    const key=test?'test:'+s.test_id:'digest:'+date;
    if(s.deliveries.some(d=>d.key===key))return;
    if(MailApp.getRemainingDailyQuota()<1){s.error='Google email quota reached. Review your quota before re-enabling.';awSaveState(s);return;}
    s.deliveries.push({key,at:now.toISOString(),status:'reserved'});if(test)s.test_at=null;awSaveState(s);
    try {MailApp.sendEmail({to:awProps().getProperty('AW_OWNER'),subject:(test?'Academic Weapon test — ':'')+report.subject,body:report.body,htmlBody:report.htmlBody,name:'Academic Weapon'});s.deliveries[s.deliveries.length-1].status='accepted';s.signals=(s.signals||[]).concat((report.signals||[]).map(awHash)).slice(-48);awSaveState(s);}
    catch(err){s.error='Delivery uncertain. Check your inbox before turning reminders on again.';s.off=true;awSaveState(s);}
  } finally {lock.releaseLock();}
}
function stopAcademicWeapon() {
  const lock=LockService.getScriptLock();lock.waitLock(5000);
  try {const s=awState();s.off=true;s.test_at=null;awSaveState(s);for(const t of ScriptApp.getProjectTriggers())if(t.getHandlerFunction()==='runAcademicWeapon')ScriptApp.deleteTrigger(t);}finally{lock.releaseLock();}
}
