const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const src=fs.readFileSync('academic_assistant/static/app.js','utf8');
const tab=src.slice(src.indexOf('function tab(name)'),src.indexOf('document.querySelectorAll("[data-tab]")'));
const setup=src.slice(src.indexOf('async function showSetup(number)'),src.indexOf('$("setup-return").onclick='));
const returns=src.slice(src.indexOf('$("setup-return").onclick='),src.indexOf('document.querySelectorAll("[data-help-target]")'));
const nodes=new Map(),scrolls=[],views=['overview','calendar','study','connect-drive'].map(id=>({id,hidden:false}));let requests=0;
const $=id=>{if(!nodes.has(id))nodes.set(id,{hidden:false,textContent:''});return nodes.get(id);};
const context={$,document:{body:{dataset:{view:'calendar'},classList:{add(){},remove(){}}},querySelectorAll(q){return q==='.view'?views:[];}},window:{scrollTo(v){scrolls.push(v);}},goalsDirty:false,setupActive:false,setupStage:1,setupReturnTab:'overview',state:{profile:{},onboarding:{complete:true}},confirm(){return false;},renderProviderConnection(){},message(){},renderDriveSetup(){},displayStep(){},renderSetupReview(){},api:async()=>{requests++;},allCalendarData:{}};
vm.createContext(context);vm.runInContext(tab+setup+returns,context);
(async()=>{
 context.tab('calendar');assert.equal(scrolls.at(-1).top,0);assert.equal(views.find(v=>v.id==='calendar').hidden,false);
 await context.showSetup(3);assert.equal(context.document.body.dataset.view,'connect-drive');assert.equal($('setup-return').hidden,false);assert.equal(requests,0,'reopening a connection must not restart completed onboarding');
 $('setup-return').onclick();assert.equal(context.document.body.dataset.view,'calendar');assert.equal($('setup-progress').hidden,true);assert.equal(context.setupActive,false);assert.equal(context.state.onboarding.complete,true);
 context.goalsDirty=true;const before=scrolls.length;assert.equal(context.tab('study'),false);assert.equal(context.document.body.dataset.view,'calendar');assert.equal(scrolls.length,before,'cancelled navigation must not jump');
 console.log('Tab top-of-page, connection exit, completed setup preservation and unsaved-goal checks passed.');
})().catch(e=>{console.error(e);process.exitCode=1;});
