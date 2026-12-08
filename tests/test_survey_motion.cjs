const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const source=fs.readFileSync('academic_assistant/static/survey-motion.js','utf8');
function boot(options={}){
 let intersection,visibility,preferenceChange,id=0,draws=0,contexts=0;const pending=new Map(),mutations=[],events={},values={};
 const body={dataset:{motion:'on'}},form={dataset:{question:'1'}},preference={matches:!!options.reduced,addEventListener(n,f){preferenceChange=f;}};
 const gl=new Proxy({getShaderParameter(){return !options.compileFailure;},getProgramParameter(){return true;},getUniformLocation(p,k){return k;},uniform1f(k,v){values[k]=v;},drawArrays(){draws++;}}, {get(o,k){return k in o?o[k]:()=>({});}});
 const surface={getContext(){contexts++;return options.noGL?null:gl;},addEventListener(n,f){events[n]=f;}};
 function canvas(id,kind='main'){const c={id,dataset:{liquid:kind},width:64,height:64,isConnected:true,parentElement:{dataset:{}},copies:0,getBoundingClientRect(){return {width:kind==='mini'?40:240};}};c.getContext=()=>({clearRect(){},drawImage(){c.copies++;}});return c;}
 const survey=canvas('survey-liquid'),study=canvas('study-orb'),mini=canvas('icon','mini'),targets=[survey,study,mini];
 const document={body,hidden:false,createElement(){return surface;},querySelectorAll(){return targets.filter(t=>t.isConnected);},getElementById(){return form;},addEventListener(n,f){visibility=f;}};
 const context={document,window:{innerWidth:1000,matchMedia(){return preference;},addEventListener(){}},requestAnimationFrame(f){pending.set(++id,f);return id;},cancelAnimationFrame(k){pending.delete(k);},IntersectionObserver:class{constructor(f){intersection=f;}observe(){}unobserve(){}},MutationObserver:class{constructor(f){this.f=f;}observe(target,config){mutations.push({target,config,f:this.f});}}};
 vm.runInNewContext(source,context);
 return {survey,study,mini,targets,canvas,pending,body,form,document,preference,values,events,get draws(){return draws;},get contexts(){return contexts;},intersect(target,v){intersection([{target,isIntersecting:v}]);},visibility(){visibility();},prefer(){preferenceChange();},mutate(target,childList=false){mutations.find(m=>m.target===target&&!!m.config.childList===childList).f();},tick(t){const [k,f]=pending.entries().next().value;pending.delete(k);f(t);}};
}
let s=boot();assert.equal(s.pending.size,0);assert.equal(s.contexts,1);
s.intersect(s.survey,true);s.intersect(s.mini,true);assert.equal(s.pending.size,1);s.tick(80);assert.equal(s.draws,1);assert.equal(s.survey.copies,1);assert.equal(s.mini.copies,1);assert.equal(s.study.copies,0,'hidden study canvas must not be copied');
s.body.dataset.motion='paused';s.mutate(s.body);assert.equal(s.pending.size,0);
s.form.dataset.question='3';s.mutate(s.form);assert.equal(s.values.stage,2);
s.intersect(s.survey,false);s.intersect(s.study,true);assert.equal(s.values.stage,0,'study appearance does not depend on previous survey step');assert.ok(s.study.copies>0);
s.body.dataset.motion='on';s.mutate(s.body);assert.equal(s.pending.size,1);
s.document.hidden=true;s.visibility();assert.equal(s.pending.size,0);const count=s.draws;s.mutate(s.body);assert.equal(s.draws,count);
s.document.hidden=false;s.visibility();assert.equal(s.pending.size,1);
s.intersect(s.study,false);s.intersect(s.mini,false);assert.equal(s.pending.size,0);
const added=s.canvas('new-icon','mini');s.targets.push(added);s.mutate(s.body,true);s.intersect(added,true);assert.equal(s.pending.size,1);s.tick(160);assert.ok(added.copies>0);assert.equal(s.contexts,1,'new icons share the same GPU context');
added.isConnected=false;s.mutate(s.body,true);assert.equal(s.pending.size,0,'removed icons must not keep animation alive');
s=boot({reduced:true});s.intersect(s.survey,true);assert.equal(s.pending.size,0);assert.ok(s.draws>0);
for(const options of [{noGL:true},{compileFailure:true}]){s=boot(options);for(const c of s.targets){assert.equal(c.hidden,true);assert.equal(c.parentElement.dataset.fallback,'true');}assert.equal(s.pending.size,0);}
s=boot();s.intersect(s.study,true);s.events.webglcontextlost({preventDefault(){}});assert.equal(s.pending.size,0);assert.equal(s.study.hidden,true);
console.log('Shared liquid renderer: single context, visible-only copies, dynamic icons, pause, reduced motion and fallback checks passed.');
