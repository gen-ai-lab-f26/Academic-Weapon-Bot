const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const src=fs.readFileSync('academic_assistant/static/app.js','utf8'),start=src.indexOf('async function selectClass('),end=src.indexOf('$("nav-materials")',start);
const nodes=new Map(),pending=[];let rendered;
const $=id=>{if(!nodes.has(id))nodes.set(id,{value:'',setAttribute(){},focus(){}});return nodes.get(id);};
const context={$,currentClass:'',currentThread:'',activeAssignment:'',loadingConversation:false,conversationRequest:0,classThreads:new Map(),libraryData:{courses:[{id:'a',name:'Ethics'},{id:'b',name:'Finance'}],threads:[{id:'ta',course_id:'a'},{id:'tb',course_id:'b'}]},document:{querySelectorAll(){return [];}},api:async(path,body)=>new Promise(resolve=>pending.push({body,resolve})),renderChatWelcome(){},updateThreads(){},renderMessages(rows){rendered=rows;},showError(){},message(){},tab(){}};
vm.createContext(context);vm.runInContext(src.slice(start,end),context);
(async()=>{
 const a=context.selectClass('a');const b=context.selectClass('b');assert.equal(context.loadingConversation,true);assert.equal(context.currentThread,'tb');
 pending[0].resolve({messages:['Ethics history']});await a;assert.equal(rendered,undefined,'a slow prior-class response must not overwrite current chat');
 pending[1].resolve({messages:['Finance history']});await b;assert.equal(rendered[0],'Finance history');assert.equal(context.loadingConversation,false);
 await context.selectClass('b',true);assert.equal(context.currentThread,'');assert.equal(context.activeAssignment,'');
 context.openAssignmentStudy({course:'Finance',title:'Valuation model',emphasis:{category:'major'}});assert.equal(context.activeAssignment,'Valuation model');assert.match($('chat-question').value,/saved assignment instructions first/);
 const helper=src.slice(src.indexOf('function calendarClassColor('),src.indexOf('function agendaDate('));vm.runInContext(helper,context);assert.equal(context.calendarClassColor('Ethics'),context.calendarClassColor('Ethics'));assert.match(context.calendarClassColor('An arbitrary future class'),/^#[a-f0-9]{6}$/i);
 console.log('Saved class conversation resume, slow-response isolation, fresh assignment context and stable color checks passed.');
})().catch(e=>{console.error(e);process.exitCode=1;});
