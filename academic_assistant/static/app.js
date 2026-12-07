"use strict";
const token = document.querySelector('meta[name="app-token"]').content;
const $ = id => document.getElementById(id);
let state, step = 0;
async function api(path, body) {
  const response = await fetch(path, {method: body === undefined ? "GET" : "POST", headers:{"X-App-Token":token,"Content-Type":"application/json"}, body:body===undefined?undefined:JSON.stringify(body)});
  const value = await response.json();
  if(!response.ok) throw new Error(value.error || "Something went wrong.");
  return value;
}
function message(text){$("message").textContent=text;}
function tab(name){document.querySelectorAll(".view").forEach(v=>v.hidden=v.id!==name);document.querySelectorAll("nav button").forEach(b=>b.classList.toggle("selected",b.dataset.tab===name));message("");}
document.querySelectorAll("[data-tab]").forEach(b=>b.addEventListener("click",()=>tab(b.dataset.tab)));
function choices(id, values, field, selected, radio){$(id).replaceChildren();values.forEach((value,index)=>{const wrap=document.createElement("div");wrap.className="choice";const input=document.createElement("input");input.type=radio?"radio":"checkbox";input.name=field;input.value=value;input.id=field+index;input.checked=selected.includes(value);const label=document.createElement("label");label.htmlFor=input.id;label.textContent=value;wrap.append(input,label);$(id).append(wrap);});}
function selected(field){return [...document.querySelectorAll(`input[name="${field}"]:checked`)].map(x=>x.value);}
function displayStep(){document.querySelectorAll(".form-step").forEach(s=>s.hidden=Number(s.dataset.step)!==step);$("back").hidden=step===0;$("next").textContent=step===2?"Save my priorities →":"Continue →";$("profile-error").textContent="";}
function render(){const p=state.profile;$("focus").textContent=p?p.main_uses.join(" + "):"Let’s get to know you.";$("goals-summary").textContent=p?p.semester_goals.join(" · "):"Three short questions shape your study desk.";$("setup-button").textContent=p?"Edit my priorities →":"Set my priorities →";$("course-count").textContent=state.courses.length;
choices("uses-options",state.uses,"uses",p?.main_uses||[],false);choices("goals-options",state.goals,"goals",p?.semester_goals||[],false);choices("styles-options",state.styles,"style",p?[p.study_style]:[],true);
$("library-courses").replaceChildren();if(!state.courses.length){const box=document.createElement("div");box.className="empty";const h=document.createElement("h2");h.textContent="A clean slate.";const p=document.createElement("p");p.textContent="No course snapshots found on this computer. Your saved preferences are separate from course materials.";box.append(h,p);$("library-courses").append(box);}state.courses.forEach(c=>{const box=document.createElement("article");box.className="course-card";const h=document.createElement("h2");h.textContent=c.title;const p=document.createElement("p");p.textContent=`Retrieved: ${c.retrieved_at||"unknown"} · Coverage: ${c.coverage}`;const a=document.createElement("a");a.textContent="Open original course on Brightspace ↗";a.href=c.source_url;a.target="_blank";a.rel="noopener noreferrer";box.append(h,p,a);$("library-courses").append(box);});displayStep();}
$("back").addEventListener("click",()=>{step--;displayStep();});
$("profile-form").addEventListener("submit",async event=>{event.preventDefault();const uses=selected("uses"),goals=selected("goals"),styles=selected("style");if(step===0&&(uses.length<1||uses.length>2)){ $("profile-error").textContent="Choose one or two priorities.";return;}if(step===1&&!goals.length){$("profile-error").textContent="Choose at least one goal.";return;}if(step<2){step++;displayStep();return;}if(styles.length!==1){$("profile-error").textContent="Choose one study preference.";return;}$("next").disabled=true;try{const result=await api("/api/profile",{main_uses:uses,semester_goals:goals,study_style:styles[0]});state.profile=result.profile;step=0;render();tab("overview");message("Your priorities are saved on this Mac. You can change them anytime.");}catch(error){$("profile-error").textContent=error.message;}finally{$("next").disabled=false;}});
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
api("/api/state").then(value=>{state=value;render();if(!state.profile)tab("priorities");}).catch(error=>message(error.message));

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
let calendarItems=[];
function localDay(iso){const [y,m,d]=iso.slice(0,10).split("-").map(Number);return new Date(y,m-1,d);}
function mondayOf(date){const d=new Date(date);const shift=(d.getDay()+6)%7;d.setDate(d.getDate()-shift);d.setHours(0,0,0,0);return d;}
function nyToday(){const parts=new Intl.DateTimeFormat("en-CA",{...NY,year:"numeric",month:"2-digit",day:"2-digit"}).format(new Date());return localDay(parts);}
function refMonday(){const t=nyToday();t.setDate(t.getDate()+1);return mondayOf(t);}
function weekTitle(monday){const diff=Math.round((monday-refMonday())/604800000);if(diff===0)return "This week";if(diff===1)return "Next week";if(diff<0)return "Recently due";return "Week of "+shortFmt.format(monday);}
function el(tag,cls,text){const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e;}
function since(iso){if(!iso)return "";const mins=Math.round((Date.now()-new Date(iso))/60000);if(mins<1)return "just now";if(mins<60)return mins+" min ago";const h=Math.round(mins/60);return h<24?h+" h ago":Math.round(h/24)+" d ago";}
function renderCalendar(data){
  calendarItems=data.items||[];
  $("cal-status").textContent=data.source==="brightspace"?"BRIGHTSPACE":data.source==="file"?"FROM .ICS FILE":data.connected?"CONNECTED · NOT SYNCED":"NOT CONNECTED";
  $("cal-status").classList.toggle("pill-live",!!data.source);
  const meta=[];if(data.synced_at)meta.push("Updated "+since(data.synced_at));
  $("cal-meta").textContent=meta.join(" · ");
  const pending=data.unlabeled_count||0;
  $("cal-estimate").hidden=!(calendarItems.length&&pending);
  $("cal-estimate").disabled=!data.ai_ready;
  $("cal-ai-note").hidden=!(calendarItems.length&&pending);
  $("cal-ai-note").textContent=data.ai_ready
    ?"Estimating sends the title, course and description of "+pending+(pending===1?" assignment":" assignments")+" to Claude (Anthropic) and uses your API credits (about 1¢ per 20). Syncing never sends anything to Claude."
    :"Effort estimates need an Anthropic API key in secrets.env (see README). Your calendar works without one.";
  $("cal-empty").hidden=calendarItems.length>0;
  const list=$("cal-list");list.replaceChildren();
  const summary=$("cal-summary");summary.replaceChildren();
  if(!calendarItems.length){summary.hidden=true;return;}
  const today=nyToday().getTime(),horizon=today+7*86400000;
  const thisWeek=calendarItems.filter(i=>{const t=localDay(i.due_at).getTime();return t>=today&&t<horizon;});
  const count=e=>thisWeek.filter(i=>i.effort===e).length;
  summary.hidden=false;
  const head=el("div","cal-summary-head");head.append(el("strong",null,String(thisWeek.length)),el("span",null,thisWeek.length===1?" assignment due in the next 7 days":" assignments due in the next 7 days"));
  const chips=el("div","cal-chips");
  [["heavy","Heavy"],["medium","Medium"],["light","Light"]].forEach(([k,label])=>{const c=el("span","effort-badge effort-"+k,count(k)+" "+label);chips.append(c);});
  const notEstimated=count("unlabeled");if(notEstimated)chips.append(el("span","effort-badge effort-unknown",notEstimated+" Not estimated"));
  summary.append(head,chips);
  let week=null,day=null,weekBox=null;
  calendarItems.forEach(item=>{
    const d=localDay(item.due_at);const monday=mondayOf(d).getTime();
    if(monday!==week){week=monday;day=null;weekBox=el("section","cal-week");weekBox.append(el("h3","cal-week-title",weekTitle(new Date(monday))));list.append(weekBox);}
    const dayKey=item.due_at.slice(0,10);
    if(dayKey!==day){day=dayKey;weekBox.append(el("div","cal-day",dayFmt.format(new Date(item.due_at))));}
    const effort=item.effort||"unlabeled";
    const row=el("article","cal-item edge-"+effort);
    const timed=item.time_provided!==false;
    const when=el("div","cal-time"+(timed?"":" cal-time-missing"),timed?timeFmt.format(new Date(item.due_at)):"Time not provided");
    const body=el("div","cal-body");
    body.append(el("div","cal-course",item.course),el("h4","cal-title",item.title));
    if(item.effort_reason)body.append(el("p","cal-reason",item.effort_reason));
    const actions=el("div","cal-actions");
    const notes=el("button","text-button","Add lecture notes →");notes.type="button";
    notes.addEventListener("click",()=>{tab("assignments");$("assign-text").value=item.title+"\nCourse: "+item.course+"\nDue: "+dayFmt.format(new Date(item.due_at))+(timed?" at "+timeFmt.format(new Date(item.due_at)):" (time not provided)")+"\n\n"+(item.description||"");$("notes-text").focus();});
    actions.append(notes);
    if(item.url){const a=el("a","cal-link","Open in Brightspace ↗");a.href=item.url;a.target="_blank";a.rel="noopener noreferrer";actions.append(a);}
    body.append(actions);
    const side=el("div","cal-side");side.append(el("span","effort-badge effort-"+(effort==="unlabeled"||effort==="unknown"?"unknown":effort),effortName[effort]||effort));
    row.append(when,body,side);weekBox.append(row);
  });
}
async function calendarAction(path,body,button,busyText){
  $("cal-error").textContent="";
  const original=button?button.textContent:"";if(button){button.disabled=true;button.textContent=busyText;}
  try{renderCalendar(await api(path,body));}catch(error){$("cal-error").textContent=error.message;}
  finally{if(button){button.disabled=false;button.textContent=original;}}
}
$("cal-sync").addEventListener("click",()=>calendarAction("/api/calendar/sync",{}, $("cal-sync"),"Syncing…"));
$("cal-estimate").addEventListener("click",()=>calendarAction("/api/calendar/estimate",{}, $("cal-estimate"),"Estimating effort…"));
$("cal-file").addEventListener("change",event=>{
  const file=event.target.files[0];event.target.value="";
  if(!file)return;
  if(file.size>3000000){$("cal-error").textContent="That calendar file is too large (over 3 MB).";return;}
  const reader=new FileReader();
  reader.onload=()=>calendarAction("/api/calendar/import",{ics_text:String(reader.result)},$("cal-sync"),"Importing…");
  reader.onerror=()=>{$("cal-error").textContent="Couldn't read that file.";};
  reader.readAsText(file);
});
api("/api/calendar").then(renderCalendar).catch(()=>{});
