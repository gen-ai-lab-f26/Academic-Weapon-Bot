"use strict";
const token = document.querySelector('meta[name="app-token"]').content;
const $ = id => document.getElementById(id);
let courseVisuals={};try{courseVisuals=JSON.parse(localStorage.getItem("aw-course-visuals-v2")||"{}");}catch{}
let state, repairCourse="", step = 0, goalsDirty=false, setupActive=false, setupStage=1, detailClass="",setupReturnTab="overview",activeAssignment="",loadingConversation=false,conversationRequest=0;
async function api(path, body) {
  const response = await fetch(path, {method: body === undefined ? "GET" : "POST", headers:{"X-App-Token":token,"Content-Type":"application/json"}, body:body===undefined?undefined:JSON.stringify(body)});
  const value = await response.json();
  if(response.status===403 && /local dashboard/.test(value.error||"")){
    // The app was restarted and this tab holds an old security code: keep the draft and reload.
    try{sessionStorage.setItem("aw-draft",(document.getElementById("chat-question")||{}).value||"");}catch(e){}
    location.reload();throw new Error("The app restarted. Reloading this page…");
  }
  if(!response.ok) throw new Error(value.error || "Something went wrong.");
  return value;
}
function message(text){$("message").textContent=text;}
function tab(name){
  if(goalsDirty&&name!=="priorities"&&!confirm("Your goal changes aren’t saved. Leave without saving?"))return false;
  if(name!=="priorities")goalsDirty=false;
  if(["overview","calendar","study","settings","library"].includes(name)){setupActive=false;document.body.classList.remove("setup-active");$("setup-progress").hidden=true;}
  document.body.dataset.view=name;
  if((name==="study"||name==="settings")&&state)renderProviderConnection();
  document.querySelectorAll(".view").forEach(v=>v.hidden=v.id!==name);
  document.querySelectorAll("nav button").forEach(b=>b.classList.toggle("selected",b.dataset.tab===name));message("");
  window.scrollTo({top:0,left:0,behavior:"instant"});return true;
}
document.querySelectorAll("[data-tab]").forEach(b=>b.addEventListener("click",()=>tab(b.dataset.tab)));
function choices(id, values, field, selected, radio){$(id).replaceChildren();values.forEach((value,index)=>{const wrap=document.createElement("div");wrap.className="choice";const input=document.createElement("input");input.type=radio?"radio":"checkbox";input.name=field;input.value=value;input.id=field+index;input.checked=selected.includes(value);const label=document.createElement("label");label.htmlFor=input.id;const glyph=document.createElement("span");glyph.className="choice-glyph";glyph.setAttribute("aria-hidden","true");glyph.textContent=["◷","✳","⌁","▦"][index%4];const caption=document.createElement("span");caption.textContent=value;const check=document.createElement("span");check.className="choice-check";check.setAttribute("aria-hidden","true");check.textContent="✓";label.append(glyph,caption,check);wrap.append(input,label);$(id).append(wrap);});}
function selected(field){return [...document.querySelectorAll(`input[name="${field}"]:checked`)].map(x=>x.value);}
function displayStep(){$("survey-notifications").hidden=step!==2;$("survey-notify-email").disabled=step!==2||!$("survey-notify-enabled").checked;$("survey-notify-email").required=step===2&&$("survey-notify-enabled").checked;$("profile-form").dataset.question=String(step+1);document.querySelectorAll(".form-step").forEach(s=>s.hidden=Number(s.dataset.step)!==step);$("back").hidden=step===0;$("next").textContent=step===2?(setupActive?"Save goals & connect Brightspace →":"Save my goals →"):"Continue →";$("profile-error").textContent="";}
function render(){const p=state.profile;
choices("uses-options",state.uses,"uses",p?.main_uses||[],false);choices("goals-options",state.goals,"goals",p?.semester_goals||[],false);choices("styles-options",state.styles,"style",p?[p.study_style]:[],true);
renderNotificationSurvey();displayStep();}
$("back").addEventListener("click",()=>{step--;displayStep();});
$("profile-form").addEventListener("submit",async event=>{event.preventDefault();const uses=selected("uses"),goals=selected("goals"),styles=selected("style");if(step===0&&(uses.length<1||uses.length>2)){ $("profile-error").textContent="Choose one or two priorities.";return;}if(step===1&&!goals.length){$("profile-error").textContent="Choose at least one goal.";return;}if(step<2){step++;displayStep();return;}if(styles.length!==1){$("profile-error").textContent="Choose one study preference.";return;}if($("survey-notify-enabled").checked&&!$("survey-notify-email").checkValidity()){$("profile-error").textContent="Enter your email, or turn emails off.";return;}$("next").disabled=true;try{await api("/api/notifications/preferences",{enabled:$("survey-notify-enabled").checked,email:$("survey-notify-email").value,delivery:state.profile?(state.notifications?.preferences?.delivery||"local"):"student"});const result=await api("/api/profile",{main_uses:uses,semester_goals:goals,study_style:styles[0]});state.profile=result.profile;state.notifications=await api("/api/notifications/status");goalsDirty=false;step=0;render();if(setupActive){await showSetup(2);message("Your goals are saved. Next, connect Brightspace.");}else{tab("overview");message("Your goals are saved on this Mac.");}}catch(error){$("profile-error").textContent=error.message;}finally{$("next").disabled=false;}});
const dateLabel=value=>new Intl.DateTimeFormat("en-US",{timeZone:"America/New_York",month:"long",day:"numeric",hour:"numeric",minute:"2-digit",timeZoneName:"short"}).format(new Date(value));
document.querySelectorAll("[data-case]").forEach(button=>button.addEventListener("click",async()=>{
  try {
    const result=await api("/api/deadline-demo",{case:button.dataset.case});
    const conflict=result.status==="conflict", agreement=result.status==="agreement";
    document.querySelectorAll("[data-case]").forEach(x=>x.classList.toggle("dark",x===button));
    $("deadline-card").classList.toggle("needs-attention",conflict);
    $("deadline-status").textContent=conflict?"⚠ Action needed · Deadline mismatch":agreement?"✓ Saved sources agree":"? Deadline unavailable";
    $("deadline-headline").textContent=conflict?"Finance case: which deadline applies?":agreement?dateLabel(result.sources[0].due_at):"We don’t have a deadline for this assignment.";
    $("deadline-explanation").textContent=conflict?"The syllabus says December 8 at 5 PM, but the Brightspace assignment says December 9 at 4 PM. Open the passages below to see the difference.":agreement?"The syllabus and assignment show the same deadline. Check when these copies were saved before relying on them.":"There is no saved source for this deadline. We need the assignment information before showing a date.";
    $("deadline-next").textContent=conflict?"Next step in the finished app: open the original assignment and syllabus, then refresh course information. If they still disagree, ask your professor. This sample cannot refresh or open a real course.":agreement?"These are sample records, not a live check of your class.":"The finished app will guide you to reconnect the course or locate the missing assignment.";
    $("deadline-sources").replaceChildren();
    result.sources.forEach(source=>{
      const box=document.createElement("article");box.className="source";
      const h=document.createElement("h3");h.textContent=source.source_title;
      const date=document.createElement("strong");date.textContent=dateLabel(source.due_at);
      const location=document.createElement("p");location.textContent=source.locator;
      const evidence=document.createElement("details");const summary=document.createElement("summary");summary.textContent="Show deadline passage";
      const quote=document.createElement("blockquote");const mark=document.createElement("mark");mark.textContent=source.excerpt;quote.append(mark);evidence.append(summary,quote);
      const retrieved=document.createElement("p");retrieved.className="small";retrieved.textContent="Sample copy saved "+dateLabel(source.retrieved_at)+". This passage is invented for testing.";
      box.append(h,date,location,evidence,retrieved);$("deadline-sources").append(box);
    });
  }catch(error){message(error.message);}
}));
$("question-form").addEventListener("submit",async event=>{event.preventDefault();const button=event.currentTarget.querySelector("button");button.disabled=true;try{const result=await api("/api/plan",{question:$("question").value});$("plan-result").hidden=false;$("plan-priorities").textContent="Using your saved priorities: "+result.profile.main_uses.join(" + ")+". Study preference: "+result.profile.study_style+".";$("plan-steps").replaceChildren();result.steps.forEach(text=>{const li=document.createElement("li");li.textContent=text;$("plan-steps").append(li);});$("tool-list").replaceChildren();Object.entries(result.tools).forEach(([name,status])=>{const row=document.createElement("div");row.className="tool-row";const a=document.createElement("span"),b=document.createElement("span");a.textContent=name.replaceAll("_"," ");b.textContent=status.replaceAll("_"," ");row.append(a,b);$("tool-list").append(row);});message("");}catch(error){message(error.message);}finally{button.disabled=false;}});
$("profile-form").addEventListener("change",()=>{goalsDirty=true;});
window.addEventListener("beforeunload",event=>{if(goalsDirty){event.preventDefault();event.returnValue="";}});

const effortLabel={light:"Light",medium:"Medium",heavy:"Heavy"};
function renderAssignments(data){
  const root=$("assign-results");
  root.replaceChildren();
  if(!data.assignments||!data.assignments.length){const p=document.createElement("p");p.className="small";p.textContent="No assignments found in the pasted text.";root.append(p);root.hidden=false;return;}
  data.assignments.forEach(item=>{
    const card=document.createElement("article");card.className="assign-card";
    const titleRow=document.createElement("div");titleRow.className="assign-title-row";
    const h=document.createElement("h2");h.textContent=item.title||"Untitled";
    const badge=document.createElement("span");
    const effort=(item.effort||"unknown").toLowerCase();
    badge.className="effort-badge effort-"+effort;badge.textContent=effortLabel[effort]||effort;
    titleRow.append(h,badge);card.append(titleRow);
    const meta=document.createElement("div");meta.className="assign-meta";
    const dateEl=document.createElement("span");
    const addSource=()=>{if(item.due_date_source){const src=document.createElement("span");src.className="assign-date-source";src.textContent=" · as written: \u201c"+item.due_date_source+"\u201d";dateEl.append(src);}};
    if(String(item.due_date||"").startsWith("due date not")){dateEl.className="assign-date-warn";dateEl.textContent="⚠ "+item.due_date;addSource();}
    else{dateEl.className="assign-date";dateEl.textContent=item.due_date||"no date";addSource();if(item.due_date_corrected){const fix=document.createElement("span");fix.className="assign-date-source";fix.textContent=" · date read from the wording (the AI's date differed)";dateEl.append(fix);}}
    const reason=document.createElement("span");reason.className="assign-reason";reason.textContent=item.effort_reason||"";
    meta.append(dateEl,reason);card.append(meta);
    const quotes=item.lecture_quotes||[];
    const rejected=item.rejected_quotes||[];
    if(quotes.length||rejected.length){
      const ql=document.createElement("div");ql.className="assign-quotes";
      const qh=document.createElement("p");qh.className="assign-quotes-label";qh.textContent="Lecture notes"+(quotes.length?` (${quotes.length} found)`:"");ql.append(qh);if(quotes.length){const note=document.createElement("p");note.className="assign-quote-note";note.textContent="This wording appears in your pasted notes. Check in context that it applies to this assignment.";ql.append(note);}
      quotes.forEach(q=>{const el=document.createElement("blockquote");el.className="assign-quote";el.textContent=q;ql.append(el);});
      rejected.forEach(q=>{const el=document.createElement("p");el.className="assign-quote-removed";el.innerHTML='<span class="removed-label">removed: not found in your notes</span> <span class="removed-text">'+escapeHtml(q)+'</span>';ql.append(el);});
      card.append(ql);
    }
    root.append(card);
  });
  root.hidden=false;
}
function escapeHtml(s){const d=document.createElement("div");d.textContent=s;return d.innerHTML;}
$("assignments-form").addEventListener("submit",async event=>{
  event.preventDefault();
  $("assign-error").textContent="";
  $("assign-results").hidden=true;
  const btn=$("assign-submit");btn.disabled=true;btn.textContent="Analyzing…";
  try{
    const result=await api("/api/assignments",{
      assignment_text:$("assign-text").value,
      syllabus_text:$("syllabus-text").value,
      notes_text:$("notes-text").value,
    });
    renderAssignments(result);
  }catch(error){
    if(error.message.includes("ANTHROPIC_API_KEY")){
      $("assign-error").textContent="Add ANTHROPIC_API_KEY to secrets.env in your data folder (see README), then restart the server.";
    }else{
      $("assign-error").textContent=error.message;
    }
  }finally{btn.disabled=false;btn.textContent="Analyze →";}
});

/* Brightspace calendar view */
const NY={timeZone:"America/New_York"};
const dayFmt=new Intl.DateTimeFormat("en-US",{...NY,weekday:"long",month:"short",day:"numeric"});
const timeFmt=new Intl.DateTimeFormat("en-US",{...NY,hour:"numeric",minute:"2-digit"});
const shortFmt=new Intl.DateTimeFormat("en-US",{...NY,month:"short",day:"numeric"});
const effortName={light:"Light",medium:"Medium",heavy:"Heavy",unknown:"Unclear",unlabeled:"Not estimated"};
let calendarItems=[],allCalendarData=null,selectedDay="";
function localDay(iso){const [y,m,d]=iso.slice(0,10).split("-").map(Number);return new Date(y,m-1,d);}
function mondayOf(date){const d=new Date(date);const shift=(d.getDay()+6)%7;d.setDate(d.getDate()-shift);d.setHours(0,0,0,0);return d;}
function nyToday(){const parts=new Intl.DateTimeFormat("en-CA",{...NY,year:"numeric",month:"2-digit",day:"2-digit"}).format(new Date());return localDay(parts);}
function refMonday(){return mondayOf(nyToday());}
function weekTitle(monday){const diff=Math.round((monday-refMonday())/604800000);if(diff===0)return "This week";if(diff===1)return "Next week";if(diff<0)return "Recently due";return "Week of "+shortFmt.format(monday);}
function el(tag,cls,text){const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e;}
function since(iso){if(!iso)return "";const mins=Math.round((Date.now()-new Date(iso))/60000);if(mins<1)return "just now";if(mins<60)return mins+" min ago";const h=Math.round(mins/60);return h<24?h+" h ago":Math.round(h/24)+" d ago";}
function renderCalendar(data){
  allCalendarData=data;
  renderProviderConnection();
  const filter=$("calendar-course").value;
  const names=[...new Set((data.items||[]).map(i=>i.course))];
  const selector=$("calendar-course");selector.replaceChildren(new Option("All classes",""),...names.map(n=>new Option(n,n)));selector.value=filter;
  calendarItems=(data.items||[]).filter(i=>!selector.value||i.course===selector.value);
  $("home-brightspace-status").textContent=data.source==="brightspace"?"✓ Calendar saved · "+since(data.synced_at):data.source==="sample"?"Sample calendar · "+since(data.synced_at):data.source==="file"?"✓ Calendar file imported · "+since(data.synced_at):data.connected?"Connected · Ready for first sync":"Not connected · Set up your calendar";
  if(data.content_imported)$("home-brightspace-status").textContent="✓ "+data.content_imported+" course sources saved · "+(data.connected?"calendar feed connected":"calendar feed not connected");
  $("home-sync").textContent=data.connected?"Sync Brightspace":"Connect Brightspace";
  $("cal-status").textContent=data.source==="brightspace"?"BRIGHTSPACE":data.source==="sample"?"SAMPLE DATA":data.source==="file"?"FROM CALENDAR FILE":data.connected?"CONNECTED · NOT SYNCED":"NOT CONNECTED";
  $("cal-status").classList.toggle("pill-live",!!data.source);
  const meta=[];if(data.synced_at)meta.push("Updated "+since(data.synced_at));
  if(calendarItems.length&&!data.ai_ready)meta.push("AI effort estimates are optional");
  if(data.unselected_items)meta.push(data.unselected_items+" dates hidden for unselected classes");$("cal-meta").textContent=meta.join(" · ");
  $("cal-empty").hidden=calendarItems.length>0;
  const list=$("cal-list");list.replaceChildren();
  const summary=$("cal-summary");summary.replaceChildren();
  if(!calendarItems.length){summary.hidden=false;renderUpcomingPanel(summary,[]);$("cal-days").replaceChildren();return;}
  const today=nyToday().getTime(),horizon=today+7*86400000;
  const thisWeek=calendarItems.filter(i=>{const t=localDay(i.due_at).getTime();return t>=today&&t<horizon;});
  const count=e=>thisWeek.filter(i=>i.effort===e).length;
  summary.hidden=false;
  renderUpcomingPanel(summary,calendarItems);
  const strip=$("cal-days");strip.replaceChildren();
  const reset=el("button",!selectedDay?"day-tile active":"day-tile","All dates");reset.onclick=()=>{selectedDay="";renderCalendar(allCalendarData);};strip.append(reset);
  for(let i=0;i<7;i++){
    const date=nyToday();date.setDate(date.getDate()+i);const key=[date.getFullYear(),String(date.getMonth()+1).padStart(2,"0"),String(date.getDate()).padStart(2,"0")].join("-");
    const entries=calendarItems.filter(item=>item.due_at.slice(0,10)===key);
    const button=el("button","day-tile"+(selectedDay===key?" active":""));
    button.classList.toggle("has-exam",entries.some(x=>x.emphasis?.category==="exam"));button.classList.toggle("has-major",entries.some(x=>x.emphasis?.category==="major"));
    button.append(el("span",null,date.toLocaleDateString("en-US",{weekday:"short"})),el("strong",null,date.getDate()),el("small",null,entries.length+" items"));
    button.setAttribute("aria-pressed",String(selectedDay===key));button.onclick=()=>{selectedDay=key;renderCalendar(allCalendarData);};strip.append(button);
  }
  let week=null,day=null,weekBox=null;
  calendarItems.filter(item=>!selectedDay||item.due_at.slice(0,10)===selectedDay).forEach(item=>{
    const d=localDay(item.due_at);const monday=mondayOf(d).getTime();
    if(monday!==week){week=monday;day=null;weekBox=el("section","cal-week");weekBox.append(el("h3","cal-week-title",weekTitle(new Date(monday))));list.append(weekBox);}
    const dayKey=item.due_at.slice(0,10);
    if(dayKey!==day){day=dayKey;weekBox.append(el("div","cal-day",dayFmt.format(new Date(item.due_at))));}
    const effort=item.effort||"unlabeled";
    const emphasis=item.emphasis||{category:"standard",label:"Calendar item",reason:""};
    const row=el("article","cal-item edge-"+effort+" event-"+emphasis.category+(item.deadline_conflict?" date-conflict":""));
    markCalendarClass(row,item.course);
    const when=el("div","cal-time",item.all_day?"Time not provided":timeFmt.format(new Date(item.due_at)));
    const body=el("div","cal-body");
    body.append(el("div","cal-course",item.course),el("span","event-chip "+emphasis.category,emphasis.label),el("h4","cal-title",item.title));
    if(item.deadline_conflict)body.append(el("p","conflict-note","⚠ Saved sources show different dates. Open both original sources before choosing a date."));
    if(emphasis.category!=="standard")body.append(el("p","small emphasis-reason",emphasis.reason));
    if(item.effort_reason&&item.effort_reason!==emphasis.reason)body.append(el("p","cal-reason",item.effort_reason));
    const actions=el("div","cal-actions");
    const notes=el("button","text-button","Add lecture notes →");notes.type="button";
    notes.textContent=emphasis.category==="exam"?"Prepare for this exam →":"Prep this assignment →";attachStudyOrb(notes);
    notes.addEventListener("click",()=>openAssignmentStudy(item));
    actions.append(notes);
    if(item.url){const a=el("a","cal-link","Open in Brightspace ↗");a.href=item.url;a.target="_blank";a.rel="noopener noreferrer";actions.append(a);}
    const done=el("button","text-button",item.completed?"Marked done · Undo":"Mark done");done.type="button";done.onclick=async()=>{try{await api("/api/notifications/completed",{key:item.notification_key,done:!item.completed});renderCalendar(await api("/api/calendar"));}catch(e){message(e.message);}};actions.append(done);if(item.completed)body.append(el("span","small","Marked done by you; email reminders suppressed."));
    body.append(actions);
    const side=el("div","cal-side");side.append(el("span","effort-badge effort-"+(effort==="unlabeled"||effort==="unknown"?"unknown":effort),effortName[effort]||effort));
    row.append(when,body,side);weekBox.append(row);
  });
}
async function calendarAction(path,body,button,busyText){
  $("cal-error").textContent="";
  const original=button?button.textContent:"";if(button){button.disabled=true;button.textContent=busyText;}
  try{renderCalendar(await api(path,body));await loadLibrary();}catch(error){$("cal-error").textContent=error.message;message("Calendar import did not finish. Open Manage connections from Home to check your connection.");}
  finally{if(button){button.disabled=false;button.textContent=original;}}
}
$("cal-sync").addEventListener("click",()=>{if(!allCalendarData?.connected){showSetup(2);return;}calendarAction("/api/calendar/sync",{}, $("cal-sync"),"Importing calendar…");});
$("cal-file").addEventListener("change",event=>{
  const file=event.target.files[0];event.target.value="";
  if(!file)return;
  if(file.size>3000000){$("cal-error").textContent="That calendar file is too large (over 3 MB).";return;}
  const reader=new FileReader();
  reader.onload=()=>calendarAction("/api/calendar/import",{ics_text:String(reader.result)},$("cal-sync"),"Importing calendar…");
  reader.onerror=()=>{$("cal-error").textContent="Couldn't read that file.";};
  reader.readAsText(file);
});
api("/api/calendar").then(renderCalendar).catch(()=>{});


/* Private class library and persistent, source-backed conversations. */
let libraryData=null,currentClass="",currentThread="";
let pendingStudyTool=null,coachTool="";
function showError(id,error){$(id).textContent=error.message||String(error);}
function setOptions(id,options,placeholder){const select=$(id),old=select.value;select.replaceChildren(new Option(placeholder,""),...options.map(c=>new Option(c.name,c.id)));if(options.some(c=>c.id===old))select.value=old;}
async function loadLibrary(){
  libraryData=await api("/api/library");if(currentClass&&!libraryData.courses.some(c=>c.id===currentClass)){currentClass="";currentThread="";$("chat-class-title").textContent="Choose a class";$("chat-messages").replaceChildren();}renderLibrary();
}
function renderLibrary(){
  const chosenMaterialClass=detailClass||$("material-course").value;
  const {courses,materials:docs,drive}=libraryData;
  $("home-class-meta").textContent=courses.length+" classes";
  renderHomeClasses();
  renderDriveSetup();
  if(setupActive&&setupStage===5)renderSetupReview();
  $("home-drive").textContent=drive.configured?"Sync lecture notes":"Connect lecture notes";
  $("home-drive-status").textContent=drive.configured?(drive.error?(drive.synced_at?"Needs attention · Last copy retained":"Needs attention · Not synced yet"):drive.synced_at?"✓ Notes saved · "+since(drive.synced_at):"Connected · Awaiting first sync"):"Not connected · One-time folder setup needed";
  $("drive-status").textContent=drive.error?"Transcript sync needs attention. Open Manage connections from Home.": (drive.synced_at?"Last synced "+new Date(drive.synced_at).toLocaleString()+" · "+drive.imported+" documents · "+(drive.skipped||0)+" unsupported/empty entries skipped":"No Drive sync yet");
  const root=$("library-courses");root.replaceChildren();
  if(!courses.length)root.append(el("div","empty","No class information is saved yet. Connect your calendar from Home, or add a missing class below."));
  courses.filter(c=>!detailClass||c.id===detailClass).forEach(c=>{
    const own=docs.filter(d=>d.course_id===c.id),card=el("article","course-card");card.append(el("h2",null,c.name));
    card.append(el("p","coverage-line",own.length+" saved source records. Categories are suggestions; you can correct them below."));
    const groups=el("div","material-groups");Object.entries(materialLabels).forEach(([kind,label])=>{const matching=own.filter(d=>d.kind===kind);if(!matching.length)return;const group=document.createElement("details"),summary=el("summary",null,label+" · "+matching.length);group.append(summary);
    matching.forEach(d=>{const row=el("div","document-row"),button=el("button","text-button",d.title+" ↗");button.onclick=()=>openSource(d.id);const category=document.createElement("select");category.setAttribute("aria-label","Category for "+d.title);Object.entries(materialLabels).forEach(([key,label])=>category.add(new Option(label,key)));category.value=d.kind;category.onchange=async()=>{try{await api("/api/material/category",{id:d.id,kind:category.value});await loadLibrary();message("Category updated. Your correction will be kept when this file is refreshed.");}catch(e){message(e.message);}};row.append(button,category,el("span","small",d.origin+" · saved "+since(d.saved_at)));group.append(row);});groups.append(group);});card.append(groups);
    const help=el("button","text-button","Fix missing materials →");help.onclick=()=>openRepair(c.id);card.append(help);
    const study=el("button",null,"Study this class →");study.onclick=()=>{selectClass(c.id);tab("study");};const brief=el("button","text-button","Understand this class with AI →");brief.onclick=()=>{selectClass(c.id);tab("study");$("chat-question").value="Build a class study brief: explain the important topics and requirements supported by the saved syllabus, slides and assignments. Tailor suggestions to my goals. Clearly say which files you used and what remains unreviewed. Ask what exam or task I want to focus on.";$("chat-question").focus();};attachStudyOrb(study);attachStudyOrb(brief);card.append(study,brief);root.append(card);
  });
  setOptions("material-course",courses,"Choose a class");if(courses.some(c=>c.id===chosenMaterialClass))$("material-course").value=chosenMaterialClass;
  const projects=$("study-classes");projects.replaceChildren();courses.forEach(c=>{const b=el("button",c.id===currentClass?"selected":"",c.name);markCalendarClass(b,c.name);b.onclick=()=>selectClass(c.id);projects.append(b);});
  if(!currentClass&&courses.length)selectClass(courses[0].id);else updateThreads();
}
function updateThreads(){
  if(!libraryData)return;
  const threads=libraryData.threads.filter(t=>t.course_id===currentClass);
  setOptions("chat-thread",threads.map(t=>({id:t.id,name:t.title})),"New conversation");$("chat-thread").value=currentThread;
  const docs=libraryData.materials.filter(d=>d.course_id===currentClass);
  $("chat-coverage").textContent=docs.length?"Available: "+docs.length+" documents in this class. Only matching passages are retrieved for each question.":"No class text saved yet. You can still ask general questions once an AI provider is connected, or choose Fix missing materials.";
}
async function selectClass(id,fresh=false){
  window.awNextMode="auto";window.awDraftText=null;window.awAssignmentTitle="";if(window.awToolReset)window.awToolReset();
  if(id===currentClass&&currentThread&&!fresh){updateThreads();return;}
  ++conversationRequest;loadingConversation=false;pendingStudyTool=null;closeCoachPanels();resetPracticeRecord();
  $("source-results").hidden=true;$("study-pack").value="";activeAssignment="";currentClass=id;currentThread="";
  $("chat-class-title").textContent=libraryData?.courses.find(c=>c.id===id)?.name||"Choose a class";
  $("chat-consent").checked=false;$("chat-messages").setAttribute("aria-busy","false");renderChatWelcome();updateThreads();
  document.querySelectorAll("#study-classes button").forEach(b=>b.classList.toggle("selected",b.textContent===libraryData.courses.find(c=>c.id===id)?.name));
}
async function openPastConversation(id){
  if(!id){await selectClass(currentClass,true);return;}
  if(!(libraryData?.threads||[]).some(t=>t.id===id&&t.course_id===currentClass)){showError("chat-error",Error("Choose a saved conversation for this class."));return;}
  window.awNextMode="auto";window.awDraftText=null;window.awAssignmentTitle="";if(window.awToolReset)window.awToolReset();
  const course=currentClass,request=++conversationRequest;currentThread=id;activeAssignment="";loadingConversation=true;
  $("chat-consent").checked=false;$("source-results").hidden=true;renderChatWelcome();$("chat-messages").setAttribute("aria-busy","true");updateThreads();
  try{const result=await api("/api/thread",{id,course_id:course});if(request===conversationRequest&&course===currentClass)renderMessages(result.messages);}
  catch(e){if(request===conversationRequest){currentThread="";updateThreads();showError("chat-error",e);}}
  finally{if(request===conversationRequest){loadingConversation=false;$("chat-messages").setAttribute("aria-busy","false");}}
}
function openAssignmentStudy(item){
  const course=libraryData?.courses.find(c=>c.name===item.course);if(!course){message("Choose this class in Classes this semester first.");return;}
  selectClass(course.id,true);tab("study");activeAssignment=item.emphasis?.category==="exam"?"":item.title;
  $("chat-question").value=item.emphasis?.category==="exam"?(item.emphasis.study_prompt||"Help me prepare for "+item.title):'Help me prepare for "'+item.title+'". Read the saved assignment instructions first. Identify the deliverable, requirements and any rubric; adapt your help to this assignment type. Explain what directions are missing before making assumptions.';
  window.awNextMode=item.emphasis?.category==="exam"?"guide":"assignment";window.awDraftText=$("chat-question").value;window.awAssignmentTitle=activeAssignment;if(window.awToolReset)window.awToolReset(window.awNextMode);
  $("chat-question").focus();
}
$("nav-materials").addEventListener("click",()=>{detailClass=currentClass||libraryData?.courses[0]?.id||"";$("class-detail-title").textContent="Your class materials.";renderLibrary();$("manual-materials").open=true;});
$("material-course").onchange=()=>{detailClass=$("material-course").value;renderLibrary();};
async function openSource(id,quote){
  try{const source=await api("/api/material/read",{id});$("source-title").textContent=source.title;$("source-meta").textContent="Saved "+new Date(source.saved_at).toLocaleString()+" · "+source.kind+" · "+source.origin+(source.coverage?" · "+source.coverage.replaceAll("_"," "):"");
    $("source-original").textContent=source.origin==="brightspace"?"Open original Brightspace source ↗":"Open original Google Doc ↗";$("source-original").hidden=!source.source_url;if(source.source_url)$("source-original").href=source.source_url;
    const body=$("source-text");body.replaceChildren();const text=source.text,index=quote?text.indexOf(quote):-1;
    if(index>=0){body.append(document.createTextNode(text.slice(0,index)),el("mark",null,quote),document.createTextNode(text.slice(index+quote.length)));}else {body.textContent=text;if(quote)$("source-meta").textContent+=" · This saved source has changed since the quoted answer. The old excerpt is shown in the conversation.";}
    $("source-dialog").showModal();if(index>=0)body.querySelector("mark").scrollIntoView({block:"center"});
  }catch(e){message(e.message);}
}
$("source-close").onclick=()=>$("source-dialog").close();
$("course-form").onsubmit=async event=>{event.preventDefault();try{await api("/api/course",{name:$("course-name").value});$("course-name").value="";await loadLibrary();message("Class added on this Mac.");}catch(e){showError("library-error",e);}};
$("material-form").onsubmit=async event=>{event.preventDefault();try{await api("/api/material",{course_id:$("material-course").value,title:$("material-title").value,kind:$("material-kind").value,text:$("material-text").value});$("material-text").value="";$("material-title").value="";await loadLibrary();message("Material saved. It is now available to this class’s study chat.");}catch(e){showError("library-error",e);}};
$("material-file").onchange=async event=>{const file=event.target.files[0];if(!file)return;try{if(!/\.(txt|md)$/i.test(file.name)||file.size>600000)throw Error("Choose a .txt or .md file under 600 KB.");$("material-text").value=await file.text();if(!$("material-title").value)$("material-title").value=file.name;}catch(e){showError("library-error",e);}};
// Render **bold** from the tutor as <strong> using text nodes only (no HTML injection).
function richText(text){
  const p=el("p",null,"");p.replaceChildren();
  String(text||"").split(/(\*\*[^*\n]+\*\*)/).forEach(part=>{
    if(/^\*\*[^*\n]+\*\*$/.test(part)){const b=document.createElement("strong");b.textContent=part.slice(2,-2);p.append(b);}
    else if(part)p.append(document.createTextNode(part));
  });
  return p;
}
function renderMessages(messages){
  const root=$("chat-messages");root.dataset.hasMessages=String(messages.length>0);root.replaceChildren();
  messages.forEach(m=>{const card=el("article","chat-message "+m.role);card.append(el("div","message-author",m.role==="user"?"You":"Academic Weapon"),richText(m.text));
    if(m.role==="assistant"){
      const seenEvidence=new Set();
      (m.blocks||[]).forEach(block=>(block.evidence||[]).forEach(source=>{const key=source.material_id+"|"+source.locator;if(seenEvidence.has(key))return;seenEvidence.add(key);const d=document.createElement("details"),summary=el("summary",null,source.title+" · "+source.locator);d.append(summary,el("blockquote",null,source.quote));const open=el("button","text-button","Open saved source →");open.onclick=()=>openSource(source.material_id,source.quote);d.append(open);if(/^https:\/\//.test(source.source_url||"")){const orig=el("a","text-button","Open original in Brightspace ↗");orig.href=source.source_url;orig.target="_blank";orig.rel="noopener noreferrer";d.append(orig);}card.append(d);}));
      (m.web_sources||[]).forEach(source=>{const a=el("a","web-source",source.title+" ↗");a.href=source.url;a.target="_blank";a.rel="noopener noreferrer";card.append(a);});
      (m.actions||[]).forEach(action=>{if(action.type==="repair"){const button=el("button",null,action.label);button.onclick=()=>openRepair(action.course_id);card.append(button);}});
      if(m.evidence_review){const d=document.createElement("details");d.append(el("summary",null,"Evidence checked"),el("p","small",m.evidence_review.coverage),el("p","small",m.evidence_review.gaps.length?"Not confirmed: "+m.evidence_review.gaps.join(", "):"Matching saved excerpts found; coverage remains partial."));card.append(d);}
      if(m.practice_result){card.append(el("p","small","AI-assessed practice recorded: "+m.practice_result.percent+"% ("+m.practice_result.correct+"/"+m.practice_result.total+"). Not an official grade."));const remove=el("button","text-button","Remove recorded score");remove.type="button";const course=currentClass;remove.onclick=async()=>{try{await api("/api/notifications/practice-delete",{course_id:course,id:m.practice_result.id});remove.disabled=true;remove.textContent="Removed from future reports";}catch(e){showError("chat-error",e);}};card.append(remove);}
      if(m.learning_observation)card.append(el("p","small","Learning note updated: "+m.learning_observation.topic+". Review it in Study tools → Learning memory."));
      if(m.rejected_blocks)card.append(el("p","small",m.rejected_blocks+" unsupported response sections were withheld."));
    }root.append(card);
  });root.scrollTop=root.scrollHeight;
}
$("new-chat").onclick=()=>selectClass(currentClass,true);
$("chat-thread").onchange=event=>openPastConversation(event.target.value);
$("chat-form").onsubmit=async event=>{
  event.preventDefault();$("chat-error").textContent="";
  if(loadingConversation){$("chat-error").textContent="Your saved conversation is still loading. Please try again in a moment.";return;}
  if($("chat-access").value==="sources"){await findLocalSources();return;}
  if(state.ai_preferences?.enabled===false){state.ai_preferences=await api("/api/ai/preferences",{enabled:true});renderProviderConnection();$("chat-error").textContent="AI is now on. Connect a provider if needed, then check Allow AI before sending.";return;}
  if(!state?.providers?.[$("chat-provider").value]){$("chat-error").textContent=state.ai_preferences?.enabled===false?"AI is switched off. Use the AI conversations switch above to turn it on, or continue using your saved sources.":"You haven’t connected this provider yet. Follow the API key steps above; your drafted message is kept.";$("ai-setup-open").click();return;}
  if(!currentClass){$("chat-error").textContent="Add and choose a class first.";return;}
  if(!$("chat-consent").checked){$("chat-error").textContent="Check Allow AI for this conversation before sending class text. It does not create a key or change your account.";return;}
  const sentCourse=currentClass,sentRequest=++conversationRequest;
  const button=$("chat-send");document.body.dataset.chatState="thinking";button.disabled=true;button.textContent="Reading sources…";$("chat-messages").setAttribute("aria-busy","true");
  try{const result=await api("/api/chat",{course_id:currentClass,question:$("chat-question").value,mode:window.awDraftText===$("chat-question").value?(window.awNextMode||"auto"):"auto",thread_id:currentThread||null,consent:$("chat-consent").checked,provider:$("chat-provider").value,assignment_title:window.awDraftText===$("chat-question").value?(activeAssignment||window.awAssignmentTitle||null):null,study_tool:pendingStudyTool?.question===$("chat-question").value?pendingStudyTool.value:null});if(sentCourse!==currentClass||sentRequest!==conversationRequest)return;pendingStudyTool=null;window.awNextMode="auto";window.awDraftText=null;window.awAssignmentTitle="";if(window.awToolReset)window.awToolReset();currentThread=result.thread_id;renderMessages(result.messages);$("chat-question").value="";await loadLibrary();}
  catch(e){showError("chat-error",e);}finally{document.body.dataset.chatState="idle";button.disabled=false;renderProviderConnection();$("chat-messages").setAttribute("aria-busy","false");}
};
async function syncDrive(button){if(!libraryData?.drive.configured){showSetup(3);return;}const previous=button.textContent;button.disabled=true;button.textContent="Checking notes…";try{await api("/api/drive/sync",{});await loadLibrary();message("Transcript sync finished. Materials shows what was imported and skipped.");}catch(e){message(e.message);}finally{button.disabled=false;button.textContent=previous;}}
$("drive-sync").onclick=()=>syncDrive($("drive-sync"));$("home-drive").onclick=()=>libraryData?.drive.configured?syncDrive($("home-drive")):showSetup(3);
$("home-sync").onclick=()=>allCalendarData?.connected?calendarAction("/api/calendar/sync",{},$("home-sync"),"Syncing…"):showSetup(2);
$("calendar-course").onchange=()=>{if(allCalendarData)renderCalendar(allCalendarData);};
$("cal-estimate").onclick=()=>{if(confirm("Send calendar assignment titles, course labels, due dates and descriptions to Claude to estimate effort? This uses API credits."))calendarAction("/api/calendar/effort",{consent:true},$("cal-estimate"),"Estimating effort…");};

setInterval(()=>{if(state)loadLibrary().catch(()=>{});},30000);

/* Guided setup: goals → calendar → notes → honest source review. */
async function showSetup(number){
  if(goalsDirty&&number!==1){if(!confirm("Your goal changes aren’t saved. Leave without saving?"))return;goalsDirty=false;}
  const previousView=document.body.dataset.view;
  if(!setupActive&&["overview","calendar","study","settings","library"].includes(previousView))setupReturnTab=previousView;
  $("setup-return").hidden=!state?.profile;
  setupActive=true;setupStage=number;document.body.classList.add("setup-active");$("setup-progress").hidden=false;
  document.querySelectorAll("[data-setup-step]").forEach(li=>{li.classList.toggle("current",Number(li.dataset.setupStep)===number);li.classList.toggle("done",Number(li.dataset.setupStep)<number);li.setAttribute("aria-current",Number(li.dataset.setupStep)===number?"step":"false");});
  $("setup-summary").textContent="Step "+number+" of 5 · You can connect sources now or continue with clearly labeled missing information.";
  if(state&&!state.onboarding?.complete){try{state.onboarding=await api("/api/onboarding",{step:number});}catch(e){message(e.message);return;}}
  const views=["priorities","connect-brightspace","connect-drive","connect-ai","setup-review"];
  tab(views[number-1]);
  if(number===1){step=0;displayStep();}
  if(number===2){const source=allCalendarData?.source;$("calendar-connect-success").textContent=source==="brightspace"?"Your saved calendar is already available. Connect again to change the link, or continue.":source?"A calendar file is available. It is not a live Brightspace connection.":"";}
  if(number===3)renderDriveSetup();
  if(number===5)renderSetupReview();
  window.scrollTo({top:0,behavior:"instant"});
}
$("setup-return").onclick=()=>tab(setupReturnTab);
document.querySelectorAll("[data-help-target]").forEach(button=>button.onclick=()=>{const section=$(button.dataset.helpTarget);section.open=true;section.scrollIntoView({block:"start",behavior:"smooth"});});
document.querySelectorAll("[data-setup-go]").forEach(button=>button.onclick=()=>showSetup(Number(button.dataset.setupGo)));
function renderDriveSetup(){
  const drive=libraryData?.drive||{};
  const google=drive.google||{};
  $("google-connect").textContent=google.pending?"Google sign-in is open…":google.authorized?"Reconnect Google account":google.client_ready?"Connect Google account":"Set up Google connection";
  $("google-connect").disabled=!!google.pending;
  $("drive-app-ready").hidden=!drive.app_ready;$("drive-app-pending").hidden=!!drive.app_ready;
  $("drive-sharing-email").textContent=drive.sharing_email||"";$("copy-drive-email").hidden=!drive.sharing_email;if($("drive-share-step"))$("drive-share-step").hidden=!!drive.google?.authorized;
  $("google-auth-status").textContent=drive.google?.authorized?"Google account connected. Paste the dedicated folder link below.":drive.google?.pending?"Complete sign-in in the Google tab.":drive.google?.error||(google.client_ready?"Ready to connect your Google account.":"Google sign-in needs one-time registration on this Mac. Open the setup steps below; an AI key does not connect Google.");
  $("drive-connect-success").textContent=drive.synced_at?"✓ "+drive.imported+" documents collected. Last checked "+since(drive.synced_at)+".":drive.configured?"Folder selected; no successful transcript sync yet.":"";
}
function classCard(course,review=false){
  const docs=libraryData.materials.filter(d=>d.course_id===course.id),card=el("article","home-class-card illustrated-class");markCalendarClass(card,course.name);
  const calendar=docs.filter(d=>d.origin==="calendar"),files=docs.filter(d=>d.origin!=="calendar"),counts=Object.fromEntries(Object.keys(materialLabels).map(k=>[k,files.filter(d=>d.kind===k).length]));
  const hash=[...course.name].reduce((n,c)=>(n*31+c.charCodeAt(0))>>>0,0),visual=courseVisuals[course.id]??hash%8,artwork=courseArtwork(visual);card.dataset.palette=String(visual%6);card.dataset.art=artwork.name;
  const cover=el("div","course-cover");const art=el("div","cover-sculpture");art.setAttribute("aria-hidden","true");const sculpture=el("img","reference-swirl");sculpture.src=artwork.src;sculpture.alt="";sculpture.loading="lazy";sculpture.width=1536;sculpture.height=1024;art.append(sculpture);
  const top=el("div","cover-topline");top.append(el("span","cover-count",files.length+" saved file"+(files.length===1?"":"s")));
  const heading=el("h3"),openClass=el("button","cover-open",course.name);openClass.type="button";openClass.onclick=()=>openClassInfo(course.id);heading.append(openClass);cover.append(art,top,heading);card.append(cover);
  const body=el("div","course-card-body"),health=el("div","cover-health");
  health.append(el("span",counts.syllabus?"health-pill good":"health-pill attention",counts.syllabus?"✓ Syllabus saved":"○ Syllabus not identified"),el("span",counts.slides?"health-pill good":"health-pill attention",counts.slides?"✓ "+counts.slides+" slide files":"○ Slides not identified"));body.append(health);
  const details=el("details","course-source-details"),summary=el("summary",null,"Sources & sync details");details.append(summary);const list=el("ul","class-coverage");
  list.append(el("li",calendar.length?"available":"missing",calendar.length?"✓ "+calendar.length+" calendar entries saved":"○ No calendar entries saved"));
  ["syllabus","slides","lecture","assignment","reading","other"].forEach(kind=>{const count=counts[kind];if(kind==="reading"&&!count)return;const button=el("button","coverage-button",(count?"✓ "+count+" ":"○ ")+materialLabels[kind]+(count?" saved":" · not identified"));button.onclick=()=>openClassInfo(course.id);const li=el("li",count?"available":"missing");li.append(button);list.append(li);});details.append(list);
  const total=el("button","text-button",files.length+" course file"+(files.length===1?"":"s")+" saved · View files & issues →");total.onclick=()=>openRepair(course.id);details.append(total);
  const latest=docs.map(d=>d.saved_at).sort().at(-1);details.append(el("p","small",latest?"Latest saved information: "+since(latest):"No documents saved for this class yet."));body.append(details);
  if(!review){const row=el("div","class-actions"),chat=el("button","dark","Let’s study ↗"),add=el("button","add-class-materials","Add materials ＋");chat.onclick=()=>{selectClass(course.id);tab("study");};add.onclick=()=>{openClassInfo(course.id);$("manual-materials").open=true;$("manual-materials").scrollIntoView({block:"start"});$("material-course").focus();};attachStudyOrb(chat);row.append(chat,add);body.append(row);}
  card.append(body);return card;
}
function renderHomeClasses(){
  courseVisuals=allocateCourseVisuals(libraryData.courses,courseVisuals);try{localStorage.setItem("aw-course-visuals-v2",JSON.stringify(courseVisuals));}catch{}
  const root=$("home-classes");root.replaceChildren();
  if(!libraryData.courses.length){const empty=el("div","empty");empty.append(el("h3",null,"Let’s find your classes."),el("p",null,"Choose this semester’s classes first. Calendar and Drive can discover additional classes, but they wait for your selection."));const button=el("button","dark","Connect Brightspace →");button.onclick=()=>showSetup(2);empty.append(button);root.append(empty);return;}
  libraryData.courses.forEach(c=>root.append(classCard(c)));
}
function renderSetupReview(){
  if(!libraryData)return;
  const root=$("setup-class-list");root.replaceChildren();
  if(!libraryData.courses.length)root.append(el("div","empty","No classes found yet. You can go back to connect a calendar, try sample data, or start with an empty workspace."));
  libraryData.courses.forEach(c=>root.append(classCard(c,true)));
  const summary=$("setup-review-connections");summary.replaceChildren();
  summary.append(el("p",null,allCalendarData?.source==="brightspace"?"✓ Brightspace calendar imported":allCalendarData?.source?"Sample/file calendar available · not a live connection":"○ Brightspace calendar not connected"),el("p",null,libraryData.drive.synced_at?"✓ Transcript folder synced":"○ Google Drive transcripts not connected"));
}
$("home-goals").onclick=()=>{setupActive=false;$("setup-progress").hidden=true;document.body.classList.remove("setup-active");step=0;displayStep();tab("priorities");};
$("home-connections").onclick=()=>tab("settings");
$("calendar-connect-form").onsubmit=async event=>{
  event.preventDefault();const button=$("calendar-connect");button.disabled=true;button.textContent="Connecting and collecting dates…";$("calendar-connect-error").textContent="";
  const link=$("calendar-link").value;$("calendar-link").value="";
  try{const data=await api("/api/connect/calendar",{link});renderCalendar(data);await loadLibrary();$("calendar-connect-success").textContent="✓ Calendar imported. "+data.items.length+" available events collected. Continue to lecture notes.";}
  catch(e){showError("calendar-connect-error",e);}finally{button.disabled=false;button.textContent="Connect and import dates →";}
};
$("drive-connect-form").onsubmit=async event=>{event.preventDefault();const button=$("drive-connect");button.disabled=true;$("drive-connect-error").textContent="";try{await api("/api/connect/drive",{folder:$("drive-folder-link").value});await loadLibrary();renderDriveSetup();}catch(e){showError("drive-connect-error",e);}finally{button.disabled=false;}};
$("copy-drive-email").onclick=async()=>{try{await navigator.clipboard.writeText(libraryData.drive.sharing_email);$("copy-drive-email").textContent="Copied ✓";}catch{message("Select the displayed address and copy it.");}};
$("setup-sample-calendar").onclick=async()=>{try{const data=await api("/api/onboarding/sample-calendar",{});renderCalendar(data);await loadLibrary();$("calendar-connect-success").textContent="✓ Invented sample calendar imported. No Brightspace account connected.";}catch(e){showError("calendar-connect-error",e);}};
$("setup-sample-notes").onclick=async()=>{try{await api("/api/onboarding/sample-notes",{});await loadLibrary();$("drive-connect-success").textContent="✓ Invented finance notes added. Google Drive is not connected.";}catch(e){showError("drive-connect-error",e);}};
$("setup-calendar-file").onchange=async event=>{const file=event.target.files[0];if(!file)return;try{if(file.size>3000000)throw Error("Choose a calendar file under 3 MB.");const data=await api("/api/calendar/import",{ics_text:await file.text()});renderCalendar(data);await loadLibrary();$("calendar-connect-success").textContent="✓ Calendar file imported. This does not enable live refresh.";}catch(e){showError("calendar-connect-error",e);}finally{event.target.value="";}};
$("finish-setup").onclick=async()=>{try{if(libraryData.selection_review_required){$("home-semester").click();$("setup-review-error").textContent="Choose and save the classes for this semester first.";return;}state.onboarding=await api("/api/onboarding",{complete:true});setupActive=false;document.body.classList.remove("setup-active");$("setup-progress").hidden=true;tab("overview");message("Your workspace is ready with the information shown. You can connect missing sources from Home anytime.");if(state.notifications?.preferences?.enabled&&state.notifications.preferences.delivery==="student"&&!state.notifications.student?.connected){tab("settings");$("notification-settings").open=true;message("Finish connecting your own Google reminder schedule. No emails send until it is connected.");}}catch(e){showError("setup-review-error",e);}};
async function initializeApp(){
  try{state=await api("/api/state");if(!state.providers?.claude&&state.providers?.openai){$("chat-provider").value="openai";$("provider-select").value="openai";}$("provider-key").value="";render();await loadLibrary();renderCalendar(await api("/api/calendar"));
    if(!state.profile||!state.onboarding.complete)await showSetup(state.profile?(state.onboarding.step||1):1);else{tab("overview");if(libraryData.selection_review_required)$("home-semester").click();if(location.hash==="#notifications"){tab("settings");$("notification-settings").open=true;}}
  }catch(e){message("We couldn’t load your workspace. Refresh this page to retry. "+e.message);}finally{document.body.classList.remove("app-loading");}
}
initializeApp();

$("chat-class-info").onclick=()=>{if(!currentClass){showSetup(2);return;}detailClass=currentClass;$("class-detail-title").textContent=libraryData.courses.find(c=>c.id===currentClass)?.name||"Class information";renderLibrary();$("material-course").value=currentClass;tab("library");};

/* Sources, semester selection, provider choice and consented public research. */
$("chat-provider").onchange=()=>{$("provider-select").value=$("chat-provider").value;$("chat-consent").checked=false;$("provider-key").value="";renderProviderConnection();};
$("provider-select").onchange=()=>{$("chat-provider").value=$("provider-select").value;$("chat-consent").checked=false;$("provider-key").value="";renderProviderConnection();};
$("home-semester").onclick=async()=>{try{await loadLibrary();}catch(e){}const root=$("semester-choices");root.replaceChildren();(libraryData.all_courses||libraryData.courses).forEach(c=>{const label=el("label","semester-choice"),input=document.createElement("input");input.type="checkbox";input.name="semester-class";input.value=c.id;input.checked=libraryData.selection_review_required?libraryData.materials.some(m=>m.course_id===c.id&&m.origin==="brightspace"):c.active!==false;if(c.name==="FIN-UB 103 Sample Corporate Finance"&&libraryData.selection_review_required)input.checked=false;label.append(input,document.createTextNode(c.name));root.append(label);});$("semester-dialog").showModal();};
$("semester-close").onclick=()=>$("semester-dialog").close();
$("semester-form").onsubmit=async event=>{event.preventDefault();try{const courses=[...document.querySelectorAll('input[name="semester-class"]:checked')].map(x=>x.value);await api("/api/semester",{courses});await loadLibrary();renderCalendar(await api("/api/calendar"));currentClass="";currentThread="";if(libraryData.courses.length)selectClass(libraryData.courses[0].id);$("semester-dialog").close();message("Semester classes saved. Other classes are excluded from the calendar and chat.");}catch(e){message(e.message);}};
$("open-web-search").onclick=()=>{$("web-query").value="";$("web-consent").checked=false;$("web-error").textContent="";$("web-dialog").showModal();};
$("web-close").onclick=()=>$("web-dialog").close();
$("web-form").onsubmit=async event=>{event.preventDefault();const button=$("web-submit");button.disabled=true;button.textContent="Searching…";try{const result=await api("/api/research",{query:$("web-query").value,provider:$("chat-provider").value,consent:$("web-consent").checked,course_id:currentClass||null,thread_id:currentThread||null});if(result.thread_id){currentThread=result.thread_id;renderMessages(result.messages);}else renderMessages([{role:"assistant",...result}]);$("web-dialog").close();await loadLibrary();}catch(e){showError("web-error",e);}finally{button.disabled=false;button.textContent="Search web";}};
async function importAction(action,courses){try{renderImport(await api("/api/import/action",{action,courses}));}catch(e){$("bs-import-status").textContent=e.message;}}
$("bs-login").onclick=()=>importAction("open");$("bs-discover").onclick=()=>importAction("discover");
$("bs-import-selected").onclick=()=>importAction("import",[...document.querySelectorAll('input[name="bs-course"]:checked')].map(x=>x.value));
let lastImportPhase="";
function renderImport(data){
  const browserMissing=!!data.browser_setup?.required;
  if(browserMissing){$("browser-install-help").open=true;$("browser-install-reason").textContent=data.browser_setup?.package_available?"The browser download needs setup. Run the installer, then restart with .venv/bin/python.":"This app was started with a Python environment that cannot find the browser tools. Install once, then restart with .venv/bin/python.";}

  $("bs-import-status").textContent=data.message||"No course-content import has run yet.";
  ["bs-login","bs-discover","bs-import-selected"].forEach(id=>$(id).disabled=browserMissing||data.phase==="working");
  if(data.phase==="choose_courses"&&lastImportPhase!=="choose_courses"){
    const root=$("bs-course-list");root.replaceChildren();data.courses.forEach(c=>{const label=el("label","semester-choice"),input=document.createElement("input");input.type="checkbox";input.name="bs-course";input.value=c.id;label.append(input,document.createTextNode(c.name+" · "+c.code+(c.start?" · starts "+c.start.slice(0,10):"")));root.append(label);});
  }
  const reports=$("bs-import-reports");reports.replaceChildren();(data.reports?.length?data.reports:data.saved_reports||[]).forEach(r=>{const box=el("article","course-card");box.append(el("h3",null,r.course),el("p",null,r.saved.length+" sources saved · "+r.issues.length+" import issues"));r.saved.forEach(source=>box.append(el("p","small",source.title+" · "+source.coverage.replaceAll("_"," "))));r.issues.forEach(issue=>box.append(el("p","small",issue.title+": "+issue.reason)));reports.append(box);});
  if(data.phase==="finished"&&lastImportPhase!=="finished"){loadLibrary();api("/api/calendar").then(renderCalendar);}
  lastImportPhase=data.phase;
}
function googleAuthorizationURL(value){
  const url=new URL(value);
  if(url.protocol!=="https:"||url.hostname!=="accounts.google.com"||url.port||url.username||url.password||url.pathname!=="/o/oauth2/v2/auth")throw Error("Google sign-in returned an unexpected address. Stay here and check the Google setup.");
  return url.href;
}
async function connectGoogle(){
  const google=libraryData?.drive.google||{};
  if(!google.client_ready){$("google-registration").open=true;$("google-auth-status").textContent="Complete the one-time Google registration below, then select Connect Google account. You can also add downloaded notes in Add materials.";$("google-registration").scrollIntoView({block:"center",behavior:"smooth"});return;}
  const popup=window.open("about:blank","academic-weapon-google");
  if(!popup){$("google-auth-status").textContent="Allow the Google sign-in tab in your browser, then try again.";return;}
  const button=$("google-connect");button.disabled=true;
  try{const result=await api("/api/google/connect",{});popup.location=googleAuthorizationURL(result.authorization_url);$("google-auth-status").textContent="Finish Google sign-in in the new tab. Return here to choose your notes folder.";}
  catch(e){popup.close();$("google-auth-status").textContent=e.message;}
  finally{button.disabled=false;}
}
$("google-connect").onclick=connectGoogle;
$("google-client-file").onchange=async event=>{const file=event.target.files[0];if(!file)return;try{if(file.size>20000)throw Error("Choose the small Desktop OAuth JSON file from Google Cloud.");await api("/api/google/configure",{credentials:JSON.parse(await file.text())});await loadLibrary();$("google-auth-status").textContent="Google setup saved on this Mac. Select Connect Google account to sign in.";}catch(e){$("google-auth-status").textContent=e.message;}finally{event.target.value="";}};
setInterval(async()=>{if(!state)return;try{const result=await api("/api/import/status");if(setupActive&&setupStage===2)renderImport(result);if($("repair-dialog").open&&result.phase!=="idle"){$("repair-status").textContent=result.message||result.phase;if(result.phase==="finished"&&lastRepairPhase!=="finished"){await loadLibrary();await refreshRepair();}lastRepairPhase=result.phase;}if(setupActive&&setupStage===3)await loadLibrary();}catch{}},2500);

$("provider-form").onsubmit=async event=>{event.preventDefault();const key=$("provider-key").value;$("provider-key").value="";try{const result=await api("/api/provider/configure",{provider:$("provider-select").value,key,model:$("provider-model").value||null,billing_label:$("provider-billing-label").value||null});state.providers=result.providers;state.provider_connections=result.connections;state.ai_preferences=await api("/api/ai/preferences",{enabled:true});$("chat-provider").value=$("provider-select").value;$("provider-error").textContent="Key saved on this Mac. Send a message to check provider access; that uses API credits. The app cannot verify who owns the key.";renderProviderConnection();}catch(e){showError("provider-error",e);}};

$("course-file").onchange=async event=>{const files=[...event.target.files];if(!files.length)return;const status=$("course-file-status");let saved=0;const issues=[];try{const course=$("material-course").value||detailClass;if(!course)throw Error("Choose the class first.");for(const [i,file] of files.entries()){status.textContent="Reading file "+(i+1)+" of "+files.length+": "+file.name+"…";if(file.size>20000000){issues.push(file.name+": over 20 MB");continue;}try{const data=await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(String(reader.result).split(",")[1]);reader.onerror=reject;reader.readAsDataURL(file);});const result=await api("/api/import/file",{course_id:course,filename:file.name,data});saved+=result.saved.length;issues.push(...result.issues.map(x=>x.title+": "+x.reason));}catch(e){issues.push(file.name+": "+e.message);}}await loadLibrary();status.textContent=saved+" source"+(saved===1?"":"s")+" saved"+(issues.length?" · "+issues.length+" skipped. "+issues.join(" · "):".");}catch(e){status.textContent=e.message;}finally{event.target.value="";}};

$("semester-add-class").onsubmit=async event=>{event.preventDefault();try{const selected=[...document.querySelectorAll('input[name="semester-class"]:checked')].map(x=>x.value);await api("/api/semester",{courses:selected});await api("/api/course",{name:$("semester-new-class").value});$("semester-new-class").value="";await loadLibrary();$("semester-dialog").close();$("home-semester").click();}catch(e){message(e.message);}};


const materialLabels={announcement:"Announcements",content:"Course content",syllabus:"Syllabus",slides:"Lecture slides",lecture:"Lecture notes/transcripts",assignment:"Assignments",notes:"Personal notes",reading:"Readings",other:"Other course files"};
let lastRepairPhase="";
function renderProviderConnection(){
  if(!state)return;
  const name=$("chat-provider").value,display=name==="openai"?"OpenAI":"Claude",connection=state.provider_connections?.[name],ready=!!state.providers?.[name];
  const enabled=state.ai_preferences?.enabled!==false;
  $("ai-enabled").checked=enabled;
  $("chat-send").disabled=false;$("chat-send").textContent=!enabled?"Turn on AI →":ready?"Send ↑":"Set up AI →";
  $("open-web-search").disabled=!ready||!enabled;
  $("chat-connection").textContent=!enabled?"AI is switched off on this Mac. Your saved sources and calendar remain available.":ready?display+" · Key configured on this Mac · "+(connection?.billing_label||"Owner not specified")+" (label only; owner not verified). API access is checked when you send.":connection?.key_present&&!connection?.dependency_ready?display+" key is present, but the Claude library is missing. Install anthropic to enable chat.":display+" is not connected on this Mac. Choose AI setup & help for step-by-step key guidance. Your typed message will stay here.";
  $("provider-account-status").textContent=connection?.key_present?"A key is stored/configured for "+display+" on this Mac. Billing label: "+connection.billing_label+". The field below is for replacing it; it never displays the saved key.":"No saved/configured "+display+" key detected on this Mac. A masked field may be browser autofill; it does not prove a connection.";
  $("chat-consent-label").textContent="Allow AI for this conversation: send my messages, goals, relevant learning notes, class file titles and excerpts to "+display+". Charges go to the configured API account. Uncheck to stop sending.";
  $("provider-setup").classList.toggle("connection-needed",!ready);
  if($("chat-access").value==="sources"){$("chat-send").textContent="Find sources ↑";$("open-web-search").disabled=true;$("chat-consent").disabled=true;$("chat-connection").textContent="Local source finder · No key, no AI generation and no data sent to a provider. Review excerpts or copy a study pack into your own chatbot.";}else{$("chat-consent").disabled=false;}
}
function openClassInfo(course){detailClass=course;$("class-detail-title").textContent=libraryData.courses.find(c=>c.id===course)?.name||"Class information";renderLibrary();$("material-course").value=course;tab("library");}
async function openRepair(course){repairCourse=course;$("repair-answer").textContent="";$("repair-status").textContent="";try{await refreshRepair();$("repair-dialog").showModal();}catch(e){message(e.message);}}
async function refreshRepair(){
  const data=await api("/api/course/health",{course_id:repairCourse});$("repair-title").textContent="Fix missing materials · "+data.course.name;$("repair-summary").textContent=data.message;
  const counts=$("repair-counts");counts.replaceChildren();Object.entries(data.counts).forEach(([kind,count])=>counts.append(el("div","health-stat",count+" "+materialLabels[kind])));
  const issues=$("repair-issues");issues.replaceChildren();
  if(!data.report)issues.append(el("p",null,"No course-content import report is saved for this class. Connect Brightspace and select it once."));
  else{issues.append(el("p",null,data.report.saved.length+" sources saved · "+data.report.issues.length+" issues · checked "+since(data.report.synced_at)));Object.entries(data.report.sections||{}).forEach(([name,section])=>{
    const details=name+": "+section.status+(section.visible_topics!==undefined?" · "+section.visible_topics+" visible content topics":"")+(section.visible_folders!==undefined?" · "+section.visible_folders+" assignment folders":"")+(section.reason?" · "+section.reason:"");
    issues.append(el("p","source-section-status",details));
  });if(!data.report.issues.length)issues.append(el("p",null,"No file-specific errors were recorded. This does not prove the syllabus was present in the imported section."));data.report.issues.forEach(issue=>{const row=el("div","import-issue");row.append(el("strong",null,issue.title),el("p",null,issue.reason));if(issue.source_url){const link=el("a",null,"Open this item in Brightspace ↗");link.href=issue.source_url;link.target="_blank";link.rel="noopener noreferrer";row.append(link);}issues.append(row);});}
}
$("repair-close").onclick=()=>$("repair-dialog").close();
$("repair-retry").onclick=async()=>{try{const data=await api("/api/import/action",{action:"retry",courses:repairCourse});lastRepairPhase="working";$("repair-status").textContent=data.message;}catch(e){$("repair-status").textContent=e.message;}};
$("repair-signin").onclick=()=>{$("repair-dialog").close();showSetup(2);importAction("open");};
$("repair-upload").onclick=()=>{$("repair-dialog").close();openClassInfo(repairCourse);$("manual-materials").open=true;$("manual-materials").scrollIntoView({block:"start"});$("course-file").focus();};
$("repair-sources").onclick=()=>{$("repair-dialog").close();openClassInfo(repairCourse);};
$("chat-repair").onclick=()=>currentClass?openRepair(currentClass):message("Choose a class first.");
$("repair-question-form").onsubmit=async event=>{event.preventDefault();try{const result=await api("/api/chat",{course_id:repairCourse,question:"Help fix missing materials: "+$("repair-question").value,consent:false});$("repair-answer").textContent=result.text;}catch(e){$("repair-answer").textContent=e.message;}};

$("ai-setup-open").onclick=()=>{tab("settings");$("provider-setup").open=true;$("provider-setup").scrollIntoView({block:"start",behavior:"smooth"});};
$("ai-enabled").onchange=async event=>{try{state.ai_preferences=await api("/api/ai/preferences",{enabled:event.target.checked});$("chat-consent").checked=false;renderProviderConnection();}catch(e){message(e.message);}};
$("onboarding-ai-connect").onclick=()=>{tab("study");$("ai-setup-open").click();};
$("onboarding-ai-skip").onclick=async()=>{try{state.ai_preferences=await api("/api/ai/preferences",{enabled:false});await showSetup(5);}catch(e){message(e.message);}};
$("review-semester").onclick=()=>$("home-semester").click();

/* Decorative motion is optional, has no network side effects, and never moves the input hit targets. */
const motionPreference=window.matchMedia("(prefers-reduced-motion: reduce)");
let pointerFrame=0;
document.addEventListener("pointermove",event=>{
  if(document.body.dataset.motion==="paused"||motionPreference.matches||event.pointerType!=="mouse"||pointerFrame)return;
  pointerFrame=requestAnimationFrame(()=>{document.documentElement.style.setProperty("--pointer-x",(event.clientX/window.innerWidth*100).toFixed(1)+"%");document.documentElement.style.setProperty("--pointer-y",(event.clientY/window.innerHeight*100).toFixed(1)+"%");pointerFrame=0;});
},{passive:true});

function renderChatWelcome(){
  const root=$("chat-messages");root.dataset.hasMessages="false";
  const welcome=el("div","chat-welcome"),art=el("div","study-liquid-art liquid-art"),fallback=el("div","survey-fallback"),blob=document.createElement("canvas");
  art.setAttribute("aria-hidden","true");blob.id="study-orb";blob.dataset.liquid="main";blob.width=240;blob.height=240;art.append(fallback,blob);
  welcome.append(art,el("h2",null,"How can I help you study?"),el("p",null,"Ask about your class, work through an idea, or prepare for an exam."));root.replaceChildren(welcome);
}

function attachStudyOrb(button){
  if(button.querySelector("canvas[data-liquid]"))return;
  const orb=document.createElement("canvas");orb.className="orb-launcher";orb.dataset.liquid="mini";orb.width=64;orb.height=64;orb.setAttribute("aria-hidden","true");button.classList.add("orb-action");button.prepend(orb);
}
function upcomingSnapshot(items,now=new Date()){
  const today=new Intl.DateTimeFormat("en-CA",{timeZone:"America/New_York",year:"numeric",month:"2-digit",day:"2-digit"}).format(now);
  const upcoming=items.filter(item=>{const due=new Date(item.due_at);if(!Number.isFinite(due.getTime()))return false;return item.all_day||item.time_provided===false?item.due_at.slice(0,10)>=today:due>=now;}).sort((a,b)=>new Date(a.due_at)-new Date(b.due_at));
  const week=upcoming.filter(item=>new Date(item.due_at)<new Date(now.getTime()+7*86400000));
  return {upcoming,week,focus:upcoming[0]||null};
}
function calendarClassColor(name){
  const palette=["#8bd8ef","#e4bcf7","#f6cb8d","#a6dec2","#f1b6c5","#b7c7ff","#d7df9a","#a8d0ff"];
  const key=String(name||"Unassigned");
  if(!calendarClassColor.saved){calendarClassColor.saved=new Map();try{for(const [k,v] of Object.entries(JSON.parse(localStorage.getItem("aw-calendar-colors")||"{}")))if(/^#[a-f0-9]{6}$/i.test(v))calendarClassColor.saved.set(k,v);}catch{}}
  if(calendarClassColor.saved.has(key))return calendarClassColor.saved.get(key);
  const hash=[...key].reduce((n,c)=>(n*31+c.charCodeAt(0))>>>0,0),used=new Set(calendarClassColor.saved.values());
  const color=Array.from({length:palette.length},(_,i)=>palette[(hash+i)%palette.length]).find(c=>!used.has(c))||palette[hash%palette.length];
  calendarClassColor.saved.set(key,color);try{localStorage.setItem("aw-calendar-colors",JSON.stringify(Object.fromEntries(calendarClassColor.saved)));}catch{}return color;
}
function markCalendarClass(node,name){node.style.setProperty("--class-color",calendarClassColor(name));}
function agendaDate(item){return shortFmt.format(new Date(item.all_day||item.time_provided===false?item.due_at.slice(0,10)+"T12:00:00Z":item.due_at));}
function renderUpcomingPanel(root,items){
  const snapshot=upcomingSnapshot(items);root.replaceChildren();root.className="cal-summary upcoming-glass";
  const heading=el("div","agenda-heading");heading.append(el("span","eyebrow","UPCOMING ASSIGNMENTS"),el("span","agenda-live",allCalendarData?.source==="sample"?"Invented sample dates":"Saved calendar dates"));root.append(heading);
  if(!snapshot.focus){const empty=el("div","agenda-empty");empty.append(el("h2",null,"No upcoming dates found."),el("p",null,"No upcoming dates are available in this view. Check your class filter and connected calendar; this does not mean nothing is due."));const connect=el("button",null,"Check calendar connection →");connect.onclick=()=>showSetup(2);empty.append(connect);root.append(empty);return;}
  const focus=snapshot.focus,left=el("div","agenda-focus"),right=el("div","agenda-list");
  markCalendarClass(left,focus.course);
  left.append(el("p","agenda-course",focus.course),el("span","agenda-kicker",focus.deadline_conflict?"⚠ Check conflicting sources":"NEXT UPCOMING"),el("h2",null,focus.title),el("strong","agenda-day",agendaDate(focus)),el("span","agenda-time",focus.all_day||focus.time_provided===false?"Time not provided":timeFmt.format(new Date(focus.due_at))),el("span","agenda-focus-tag",focus.deadline_conflict?"Check date":focus.emphasis?.category==="exam"?"Exam":focus.emphasis?.category==="major"?"Major assignment":"Assignment"));
  const action=el("button","agenda-study",focus.emphasis?.category==="exam"?"Prepare for this exam":"Open study partner");attachStudyOrb(action);action.onclick=()=>openAssignmentStudy(focus);left.append(action);
  if(focus.deadline_conflict)left.append(el("p","agenda-warning","Saved dates disagree. Open the original sources before relying on this date."));
  const counts=el("div","agenda-counts");counts.append(el("span","agenda-count-label","Upcoming items"),el("strong",null,String(snapshot.week.length)),el("span",null,"Next 7 days"));right.append(counts);
  (snapshot.week.length?snapshot.week:snapshot.upcoming).slice(0,4).forEach(item=>{const row=el("div","agenda-row");markCalendarClass(row,item.course);const label=el("div","agenda-row-copy");label.append(el("span","agenda-item-course",item.course),el("strong",null,item.title),el("span","agenda-item-due",agendaDate(item)+" · "+(item.all_day||item.time_provided===false?"Time not provided":timeFmt.format(new Date(item.due_at)))));const badge=el("span","agenda-tag "+(item.deadline_conflict?"conflict":item.emphasis?.category||"standard"),item.deadline_conflict?"Check date":item.emphasis?.category==="exam"?"Exam":item.emphasis?.category==="major"?"Major":"Due");const view=el("button","agenda-view","↗");view.setAttribute("aria-label","View calendar date for "+item.title);view.onclick=()=>{selectedDay=item.due_at.slice(0,10);renderCalendar(allCalendarData);$("cal-list").scrollIntoView({block:"start",behavior:"smooth"});};row.append(label,badge,view);right.append(row);});
  const grid=el("div","agenda-grid");grid.append(left,right);root.append(grid);root.append(el("p","agenda-footnote","Uses saved dates in your selected classes. Highlights are suggestions; review important dates in the original source."));
}

/* A genuinely local fallback. Never calls /api/chat or enables AI. */
$("chat-access").onchange=()=>{renderProviderConnection();$("source-results").hidden=true;};
async function findLocalSources(){
  if(!currentClass){$("chat-error").textContent="Choose a class first.";return;}
  const button=$("chat-send");button.disabled=true;
  try{const result=await api("/api/sources/search",{course_id:currentClass,question:$("chat-question").value});$("source-results").hidden=false;$("source-search-status").textContent=result.message;$("study-pack").value=result.study_pack;const root=$("source-search-list");root.replaceChildren();result.sources.forEach(source=>{const detail=document.createElement("details");detail.append(el("summary",null,source.title+" · "+(materialLabels[source.kind]||source.kind)+" · "+source.locator),el("blockquote",null,source.text));const open=el("button","text-button","Open saved source →");open.type="button";open.onclick=()=>openSource(source.material_id);detail.append(open);root.append(detail);});}catch(e){showError("chat-error",e);}finally{button.disabled=false;renderProviderConnection();}
}
$("copy-study-pack").onclick=async()=>{try{await navigator.clipboard.writeText($("study-pack").value);$("source-search-status").textContent="Study pack copied. Review it before sharing with your chosen chatbot.";}catch{$("study-pack").focus();$("study-pack").select();$("source-search-status").textContent="Select and copy the study pack manually. Nothing has been shared.";}};

/* Persist visual identities locally so each class remains recognizable on reload. */
$("copy-browser-install").onclick=async()=>{try{await navigator.clipboard.writeText($("browser-install-command").textContent);$("browser-install-reason").textContent="Installer command copied. Stop the app, run it in the project folder, then restart with .venv/bin/python.";}catch{$("browser-install-reason").textContent="Select and copy the installer command above manually.";}};

// Restore a chat draft saved before an automatic reload.
try{const draft=sessionStorage.getItem("aw-draft");if(draft){sessionStorage.removeItem("aw-draft");const box=document.getElementById("chat-question");if(box&&!box.value)box.value=draft;}}catch(e){}


/* Local tools are closed by default; drafting a tool request never sends it. */
function closeCoachPanels(){for(const id of ["coach-tool-form","coach-memory-panel","coach-update-list"])$(id).hidden=true;$("coach-status-message").textContent="";}
function coachError(e){$("coach-status-message").textContent=e.message;}
function prepareCoachTool(tool){closeCoachPanels();coachTool=tool;$("coach-tool-form").hidden=false;$("coach-plan-fields").hidden=tool!=="session_plan";$("coach-minutes").disabled=tool!=="session_plan";$("coach-minutes").required=tool==="session_plan";$("coach-progress").disabled=tool!=="session_plan";$("coach-focus-label").textContent=tool==="session_plan"?"What do you want to work on?":"Assignment title";$("coach-focus").value=activeAssignment||"";$("coach-focus").focus();}
$("coach-brief").onclick=()=>prepareCoachTool("assignment_brief");
$("coach-plan").onclick=()=>prepareCoachTool("session_plan");
$("coach-tool-form").onsubmit=e=>{e.preventDefault();const focus=$("coach-focus").value.trim();const value=coachTool==="assignment_brief"?{tool:coachTool,title:focus}:{tool:coachTool,focus,minutes:Number($("coach-minutes").value),progress:$("coach-progress").value};const question=coachTool==="assignment_brief"?"Prepare a concise assignment brief for "+focus+". Separate confirmed directions from suggestions and missing information.":"Help me plan "+value.minutes+" minutes for "+focus+". My progress: "+value.progress.replaceAll("_"," ")+". Keep the plan within that time.";$("chat-question").value=question;pendingStudyTool={question,value};$("coach-status-message").textContent="Request drafted below. Review it, then Send when ready.";$("chat-question").focus();};
function resetLearningForm(){$("coach-memory-form").reset();$("coach-memory-id").value="";}
$("coach-memory-cancel").onclick=resetLearningForm;
async function showLearningMemory(){
  closeCoachPanels();$("coach-memory-panel").hidden=false;const course=currentClass;if(!course){coachError(Error("Choose a class first."));return;}
  try{const result=await api("/api/learning",{course_id:course});if(course!==currentClass)return;const root=$("coach-memory-list");root.replaceChildren();if(!result.entries.length)root.append(el("p","small","No learning notes yet. The tutor records specific practice observations; you can also add one."));result.entries.forEach(entry=>{const card=el("article","coach-note");card.append(el("strong",null,entry.topic),el("p",null,entry.note),el("p","small",entry.status.replaceAll("_"," ")+" · "+entry.confirmed_by));const edit=el("button","text-button","Edit");edit.type="button";edit.onclick=()=>{$("coach-memory-id").value=entry.id;$("coach-topic").value=entry.topic;$("coach-note").value=entry.note;$("coach-status").value=entry.status;$("coach-topic").focus();};const remove=el("button","text-button","Remove");remove.type="button";remove.onclick=async()=>{try{await api("/api/learning",{course_id:course,action:"delete",id:entry.id});if(course===currentClass)await showLearningMemory();}catch(e){coachError(e);}};card.append(edit,remove);root.append(card);});}catch(e){coachError(e);}
}
$("coach-memory").onclick=()=>{resetLearningForm();showLearningMemory();};
$("coach-memory-form").onsubmit=async e=>{e.preventDefault();const course=currentClass;try{await api("/api/learning",{course_id:course,action:"save",id:$("coach-memory-id").value||null,entry:{topic:$("coach-topic").value,note:$("coach-note").value,status:$("coach-status").value}});if(course===currentClass){resetLearningForm();await showLearningMemory();}}catch(e){coachError(e);}};
$("coach-updates").onclick=async()=>{closeCoachPanels();const course=currentClass;$("coach-update-list").hidden=false;try{const result=await api("/api/source-updates",{course_id:course});if(course!==currentClass)return;const root=$("coach-update-list");root.replaceChildren();if(!result.updates.length)root.append(el("p","small","No tracked text changes yet. Re-sync compares future imports with the saved version."));result.updates.forEach(update=>{const d=document.createElement("details");d.append(el("summary",null,update.title+" · "+new Date(update.saved_at).toLocaleString()),el("h3",null,"Previously saved"),el("p",null,update.before||"No removed lines"),el("h3",null,"Newly saved"),el("p",null,update.after||"No added lines"),el("p","small",update.coverage));const open=el("button","text-button","Open saved material");open.type="button";open.onclick=()=>openSource(update.material_id);d.append(open);root.append(d);});}catch(e){coachError(e);}};


/* Email preferences are independent of model consent. Previews never send. */
function renderNotificationSurvey(){const p=state.notifications?.preferences||{};$("survey-notify-enabled").checked=!!p.enabled;$("survey-notify-email").value=p.email||"";$("survey-notify-email").disabled=!p.enabled;$("survey-notify-email").required=!!p.enabled;}
$("survey-notify-enabled").onchange=()=>{$("survey-notify-email").disabled=!$("survey-notify-enabled").checked;$("survey-notify-email").required=$("survey-notify-enabled").checked;};
function notificationValues(){return {delivery:$("notify-delivery").value,enabled:$("notify-enabled").checked,email:$("notify-email").value,frequency:$("notify-frequency").value,time:$("notify-time").value,timezone:$("notify-timezone").value,assignments:$("notify-assignments").checked,exams:$("notify-exams").checked,progress:$("notify-progress").checked,changes:$("notify-changes").checked,major_days:Number($("notify-major-days").value),small_days:Number($("notify-small-days").value)};}
async function loadNotifications(){if(!state)return;try{state.notifications=await api("/api/notifications/status");const p=state.notifications.preferences;for(const [id,key] of [["notify-enabled","enabled"],["notify-assignments","assignments"],["notify-exams","exams"],["notify-progress","progress"],["notify-changes","changes"]])$(id).checked=p[key];for(const key of ["email","delivery","frequency","time","timezone","major_days","small_days"])$("notify-"+key.replaceAll("_","-")).value=p[key];renderHostedStatus();renderStudentReminderStatus();$("notify-state").textContent=p.delivery==="student"?(state.notifications.student?.connected?"Your own Google scheduler is connected. Sync changes before closing the app.":"Connect your Google reminder script below. No emails can send before setup."):p.delivery==="hosted"?(state.notifications.cloud.verified?(p.enabled?"Hosted delivery selected. ":"Emails off locally. ")+((!p.enabled&&state.notifications.cloud.enabled)?"Hosted cancellation not confirmed. Use the email’s unsubscribe link or retry sync.":""):"Email verification is required before hosted reminders can send."):(p.enabled?"Emails on. ":"Emails off. ")+(state.notifications.configured?"Sender configured. ":"Email sender needs setup; previews work now. ")+state.notifications.delivery_mode+(state.notifications.cloud?.error?" "+state.notifications.cloud.error:"")+(state.notifications.last_error?" "+state.notifications.last_error:"");}catch(e){$("notify-state").textContent=e.message;}}
$("notification-settings").addEventListener("toggle",()=>{if($("notification-settings").open)loadNotifications();});
$("notification-form").onsubmit=async e=>{e.preventDefault();try{await api("/api/notifications/preferences",notificationValues());await loadNotifications();renderNotificationSurvey();}catch(e){$("notify-state").textContent=e.message;}};
function renderEmailPreview(report){const root=$("notify-preview-body");root.replaceChildren();const header=el("div","email-header");header.append(el("span","email-brand","ACADEMIC WEAPON"),el("h2",null,report.items.length?report.items.length+" upcoming deadlines":report.empty?"No upcoming reminders":"Your study update"),el("p",null,report.date+" · "+report.timezone));root.append(header);const content=el("div","email-content");report.items.slice(0,2).forEach(item=>{const card=el("article","email-deadline");card.append(el("div","email-class",item.course),el("h3",null,item.title));const due=el("p","email-due");due.append(el("span",null,item.day),el("strong",null,item.time));card.append(due);if(item.conflict)card.append(el("p","email-warning","Saved dates disagree. Check the original."));content.append(card);});if(report.items.length>2)content.append(el("p",null,"+"+(report.items.length-2)+" more upcoming items in your calendar."));if(report.practice){const p=report.practice,card=el("article","email-practice");card.append(el("div","email-class",p.course+" · PRACTICE"));const score=el("div","email-score");score.append(el("strong",null,p.percent+"%"),el("span",null,p.correct+" of "+p.total+" correct · "+(p.kind==="AI_assessed"?"AI-assessed":"Student-recorded")));card.append(score,el("p",null,"Next: "+p.next_step));content.append(card);}if(report.changes.length)content.append(el("p",null,"Updated material: "+report.changes[0].title+". Review in Study tools."));const open=el("button","email-action","Open my calendar");open.type="button";open.onclick=()=>{$("notification-preview-dialog").close();tab("calendar");};content.append(open,el("p","email-footer",report.freshness));root.append(content);$("notify-preview-subject").textContent="Subject: "+report.subject;$("notify-preview-note").textContent=report.sample?"Design preview only. These dates and scores are fictional; nothing was sent.":"Preview uses your saved preferences and sources; nothing was sent. The delivered local-app email directs you to open the app on your Mac.";$("notification-preview-dialog").showModal();}
async function previewNotifications(sample){try{const result=await api("/api/notifications/preview",{sample});renderEmailPreview(result.report);}catch(e){$("notify-state").textContent=e.message;}}
$("notify-preview").onclick=()=>previewNotifications(false);$("notify-sample").onclick=()=>previewNotifications(true);$("notify-close-preview").onclick=()=>$("notification-preview-dialog").close();
$("notify-test").onclick=async()=>{try{const p=state.notifications?.preferences;if(!p?.enabled||!p.email)throw Error("Save your email preferences and turn emails on first.");if(!confirm("Send one test email containing your saved deadlines and selected practice information to "+p.email+"?"))return;if(p.delivery==="student"){await studentReminderAction("test",{consent:true});return;}if(p.delivery==="hosted"){await hostedAction("sync");await hostedAction("test",{consent:true,request_id:crypto.randomUUID().replaceAll("-","")});return;}const result=await api("/api/notifications/test",{consent:true});$("notify-state").textContent=result.sent?"Test email accepted by the email server. Check your inbox.":"No email sent: "+result.reason;}catch(e){$("notify-state").textContent=e.message;}};
let lastRecordedPractice=null;
function resetPracticeRecord(){lastRecordedPractice=null;$("practice-record-form").reset();$("practice-record-undo").hidden=true;$("practice-record-status").textContent="";}
$("practice-record-form").onsubmit=async e=>{e.preventDefault();const course=currentClass;try{const row=await api("/api/notifications/practice",{course_id:course,correct:Number($("practice-correct").value),total:Number($("practice-total").value),topic:$("practice-topic").value,next_step:$("practice-next").value});if(course!==currentClass)return;lastRecordedPractice={id:row.id,course_id:course};$("practice-record-undo").hidden=false;$("practice-record-status").textContent="Saved: "+row.percent+"% (student-recorded practice).";}catch(e){$("practice-record-status").textContent=e.message;}};

$("practice-record-undo").onclick=async()=>{if(!lastRecordedPractice)return;try{await api("/api/notifications/practice-delete",lastRecordedPractice);lastRecordedPractice=null;$("practice-record-undo").hidden=true;$("practice-record-status").textContent="Removed from future reports.";}catch(e){$("practice-record-status").textContent=e.message;}};


function renderStudentReminderStatus(){const c=state?.notifications?.student||{};$("student-reminder-setup").hidden=$("notify-delivery").value!=="student";$("notify-hosted-option").hidden=!state?.notifications?.cloud?.configured;$("student-state").textContent=c.error||(!c.connected?"Not connected. Complete the four setup steps with your own Google account.":(c.sync_pending?"Changes waiting to sync. ":c.enabled?"Reminders on. ":"Reminders off. ")+(c.last_synced_at?"Last sync: "+new Date(c.last_synced_at).toLocaleString()+". ":"")+(c.deliveries?.length?"Latest send: "+c.deliveries.at(-1).status+". ":"")+"Google schedules can run with this app closed.");}
async function studentReminderAction(action,body={}){const result=await api("/api/notifications/student/"+action,body);await loadNotifications();if(action==="test")$("student-state").textContent="Test scheduled in your Google account for about a minute from now. Check your inbox; accepted means Google accepted the send, not confirmed inbox delivery.";return result;}
$("student-prepare").onclick=async()=>{try{const r=await api("/api/notifications/student/prepare",{});$("student-script").value=r.script;$("student-script").hidden=false;$("student-copy").hidden=false;}catch(e){$("student-state").textContent=e.message;}};
$("student-copy").onclick=async()=>{try{await navigator.clipboard.writeText($("student-script").value);$("student-state").textContent="Installer copied. Paste it only into your own private Google Apps Script project.";}catch{$("student-script").focus();$("student-script").select();$("student-state").textContent="Select and copy the installer above.";}};
$("student-connect").onclick=async()=>{try{await studentReminderAction("connect",{url:$("student-url").value.trim()});$("student-script").value="";$("student-script").hidden=true;$("student-copy").hidden=true;$("student-url").value="";}catch(e){$("student-state").textContent=e.message;}};
$("student-sync").onclick=()=>studentReminderAction("sync").catch(e=>$("student-state").textContent=e.message);
$("student-status").onclick=()=>studentReminderAction("status").catch(e=>$("student-state").textContent=e.message);
$("student-disconnect").onclick=async()=>{if(!confirm("Turn off your Google reminder schedule and disconnect this app?"))return;try{await studentReminderAction("disconnect");}catch(e){$("student-state").textContent=e.message;}};

function renderHostedStatus(){const c=state?.notifications?.cloud||{};$("hosted-reminder-setup").hidden=$("notify-delivery").value!=="hosted";$("hosted-state").textContent=c.error||(!c.configured?"Hosted service is not configured yet.":!c.verified?"Save your preferences, then verify your email.":"Email verified · "+(c.sync_pending?"Changes waiting for protected sync":c.scheduler_state||"awaiting sync")+(c.next_send_at?" · Next: "+new Date(c.next_send_at).toLocaleString():"")+(c.deliveries?.length?" · Latest delivery: "+c.deliveries.at(-1).status:""));}
$("notify-delivery").onchange=()=>{renderHostedStatus();renderStudentReminderStatus();};
let reminderBridgeWindow=null,reminderBridgeNonce="",reminderBridgeReady=false,reminderBridgeQueue=Promise.resolve();
const reminderBridgeReplies=new Map();
function openReminderBridge(){
 const url=state?.notifications?.cloud?.service_url;if(!url)throw Error("The hosted reminder service is not configured.");
 if(reminderBridgeWindow&&!reminderBridgeWindow.closed)return;
 reminderBridgeNonce=crypto.randomUUID().replaceAll("-","");reminderBridgeReady=false;
 reminderBridgeWindow=window.open(url+"/connect#origin="+encodeURIComponent(location.origin)+"&nonce="+reminderBridgeNonce,"academic-weapon-protected-connection","popup,width=650,height=600");
 if(!reminderBridgeWindow)throw Error("Allow the protected connection popup, then retry.");
 $("hosted-state").textContent="Sign into Vercel in the protected connection window. Then return here.";
}
window.addEventListener("message",event=>{
 const origin=state?.notifications?.cloud?.service_url;
 if(!origin||event.origin!==origin||event.source!==reminderBridgeWindow||event.data?.nonce!==reminderBridgeNonce)return;
 if(event.data.type==="aw-reminder-ready"){reminderBridgeReady=true;return;}
 if(event.data.type==="aw-reminder-result"){const reply=reminderBridgeReplies.get(event.data.id);if(reply){reminderBridgeReplies.delete(event.data.id);event.data.error?reply.reject(Error(event.data.error)):reply.resolve(event.data.result);}}
});
async function waitForReminderBridge(){for(let n=0;n<240;n++){if(reminderBridgeReady&&reminderBridgeWindow&&!reminderBridgeWindow.closed)return;if(!reminderBridgeWindow||reminderBridgeWindow.closed)throw Error("The protected connection window was closed. Open it again to sync.");await new Promise(resolve=>setTimeout(resolve,500));}throw Error("Sign into Vercel in the connection window, then retry the action.");}
function hostedAction(action,body={}){
 try{openReminderBridge();}catch(e){$("hosted-state").textContent=e.message;return Promise.reject(e);}
 const run=async()=>{let packet;try{
  await waitForReminderBridge();packet=await api("/api/notifications/hosted/packet",{action,body});
  const result=await new Promise((resolve,reject)=>{const timer=setTimeout(()=>{reminderBridgeReplies.delete(packet.id);reject(Error("The service did not confirm the action. Check delivery status before retrying a send."));},90000);reminderBridgeReplies.set(packet.id,{resolve:v=>{clearTimeout(timer);resolve(v);},reject:e=>{clearTimeout(timer);reject(e);}});reminderBridgeWindow.postMessage({type:"aw-reminder-request",nonce:reminderBridgeNonce,packet},packet.origin);});
  await api("/api/notifications/hosted/result",{id:packet.id,result});await loadNotifications();
  if(result.code_sent)$("hosted-state").textContent="Code sent. Enter it below; it expires in 15 minutes.";
  if(result.scheduled)$("hosted-state").textContent="Test scheduled for "+new Date(result.at).toLocaleTimeString()+". Close the local app if you wish; the hosted workflow will send it. Check your inbox and refresh delivery status afterward.";
  return result;
 }catch(e){if(packet)await api("/api/notifications/hosted/result",{id:packet.id,error:true}).catch(()=>{});$("hosted-state").textContent=e.message;throw e;}};
 const pending=reminderBridgeQueue.then(run,run);reminderBridgeQueue=pending.catch(()=>{});return pending;
}
$("hosted-connect").onclick=()=>hostedAction("connect").catch(()=>{});
$("hosted-verify").onclick=async()=>{try{await hostedAction("verify",{code:$("hosted-code").value.trim()});$("hosted-code").value="";await hostedAction("sync");}catch{}};
$("hosted-sync").onclick=()=>hostedAction("sync").catch(()=>{});
$("hosted-status").onclick=()=>hostedAction("status").catch(()=>{});
$("hosted-delayed-test").onclick=async()=>{const p=state?.notifications?.preferences;if(!p?.enabled||p.delivery!=="hosted"){message("Save hosted delivery and turn emails on first.");return;}if(!confirm("Schedule one real test email to "+p.email+" in 60 seconds?"))return;try{await hostedAction("sync");await hostedAction("test",{consent:true,delay_seconds:60,request_id:crypto.randomUUID().replaceAll("-","")});}catch{}};

setInterval(()=>{if(!reminderBridgeWindow||reminderBridgeWindow.closed||!reminderBridgeReady||!state?.notifications?.cloud?.verified)return;if(state.notifications.preferences.delivery==="hosted"||state.notifications.cloud.enabled)hostedAction("sync").catch(()=>{});},60000);

function allocateCourseVisuals(courses,saved={}){
  const result={};for(const [id,value] of Object.entries(saved||{}))if(Number.isInteger(value)&&value>=0&&value<8)result[id]=value;
  const ordered=[...courses].sort((a,b)=>a.id.localeCompare(b.id)),used=new Set();
  for(const course of ordered){const value=result[course.id];if(Number.isInteger(value)&&!used.has(value))used.add(value);else delete result[course.id];}
  for(const course of ordered){if(Object.hasOwn(result,course.id))continue;const seed=[...course.id].reduce((n,c)=>(n*31+c.charCodeAt(0))>>>0,0)%8;const value=Array.from({length:8},(_,i)=>(seed+i*5)%8).find(i=>!used.has(i))??seed;result[course.id]=value;used.add(value);}
  return result;
}
function courseArtwork(index){
  const names=["water","forest","architecture","glass","mountain","dunes","moon","ice"],name=names[index%names.length];
  return {name,src:name==="glass"?"/course-swirl.webp":"/card-"+name+".webp"};
}
