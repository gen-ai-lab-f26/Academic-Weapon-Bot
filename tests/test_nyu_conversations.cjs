const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const src=fs.readFileSync('academic_assistant/static/app.js','utf8'),start=src.indexOf('async function selectClass('),end=src.indexOf('$("nav-materials")',start);
const nodes=new Map(),pending=[];let rendered;
const $=id=>{if(!nodes.has(id))nodes.set(id,{value:'',setAttribute(){},focus(){}});return nodes.get(id);};
const context={$,window:{},currentClass:'',currentThread:'',activeAssignment:'',loadingConversation:false,conversationRequest:0,closeCoachPanels(){},resetPracticeRecord(){},libraryData:{courses:[{id:'a',name:'Ethics'},{id:'b',name:'Finance'}],threads:[{id:'ta',course_id:'a'},{id:'tb',course_id:'b'}]},document:{querySelectorAll(){return [];}},api:async(path,body)=>new Promise(resolve=>pending.push({body,resolve})),renderChatWelcome(){},updateThreads(){},renderMessages(rows){rendered=rows;},showError(){},message(){},tab(){}};
vm.createContext(context);vm.runInContext(src.slice(start,end),context);
(async()=>{
 await context.selectClass('a');assert.equal(context.currentThread,'');assert.equal(pending.length,0,'opening the app/class must not automatically fetch old history');
 const a=context.openPastConversation('ta');assert.equal(context.loadingConversation,true);assert.equal(pending.length,1);
 await context.selectClass('b');assert.equal(context.currentThread,'');assert.equal(context.loadingConversation,false);
 pending[0].resolve({messages:['Ethics history']});await a;assert.equal(rendered,undefined,'a slow old conversation must not overwrite a different class');
 const b=context.openPastConversation('tb');pending[1].resolve({messages:['Finance history']});await b;assert.equal(rendered[0],'Finance history');assert.equal(context.currentThread,'tb');
 const before=pending.length;await context.openPastConversation('ta');assert.equal(pending.length,before,'another class history must not be requested');
 await context.selectClass('b',true);assert.equal(context.currentThread,'');assert.equal(context.activeAssignment,'');
 context.openAssignmentStudy({course:'Finance',title:'Valuation model',emphasis:{category:'major'}});assert.equal(context.activeAssignment,'Valuation model');assert.match($('chat-question').value,/saved assignment instructions first/);
 const helper=src.slice(src.indexOf('function calendarClassColor('),src.indexOf('function agendaDate('));vm.runInContext(helper,context);assert.equal(context.calendarClassColor('Ethics'),context.calendarClassColor('Ethics'));assert.match(context.calendarClassColor('An arbitrary future class'),/^#[a-f0-9]{6}$/i);
 console.log('Blank-by-default chat, explicit history opening, class isolation and fresh assignment checks passed.');
})().catch(e=>{console.error(e);process.exitCode=1;});
