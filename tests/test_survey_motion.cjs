const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const source=fs.readFileSync('academic_assistant/static/survey-motion.js','utf8');
function boot(options={}){
 let intersection,visibility,preferenceChange,id=0,draws=0;const pending=new Map(),mutations=new Map(),events={},values={};
 const body={dataset:{motion:'on'}},form={dataset:{question:'1'}},preference={matches:!!options.reduced,addEventListener(n,f){preferenceChange=f;}};
 const gl=new Proxy({getShaderParameter(){return !options.compileFailure;},getProgramParameter(){return true;},getUniformLocation(p,k){return k;},uniform1f(k,v){values[k]=v;},drawArrays(){draws++;}}, {get(o,k){return k in o?o[k]:()=>({});}});
 const canvas={width:440,height:440,parentElement:{dataset:{}},getContext(){return options.noGL?null:gl;},getBoundingClientRect(){return {width:440};},addEventListener(n,f){events[n]=f;}};
 const document={body,hidden:false,getElementById(k){return k==='survey-liquid'?canvas:form;},addEventListener(n,f){visibility=f;}};
 const context={document,window:{innerWidth:1000,matchMedia(){return preference;},addEventListener(){}},requestAnimationFrame(f){pending.set(++id,f);return id;},cancelAnimationFrame(k){pending.delete(k);},IntersectionObserver:class{constructor(f){intersection=f;}observe(){}},MutationObserver:class{constructor(f){this.f=f;}observe(target){mutations.set(target,this.f);}}};
 vm.runInNewContext(source,context);
 return {canvas,pending,body,form,document,preference,values,events,get draws(){return draws;},intersect(v){intersection([{isIntersecting:v}]);},visibility(){visibility();},prefer(){preferenceChange();},mutate(target){mutations.get(target)();},tick(t){const [k,f]=pending.entries().next().value;pending.delete(k);f(t);}};
}
let s=boot();assert.equal(s.pending.size,0);assert.equal(s.draws,1);
s.intersect(true);assert.equal(s.pending.size,1);s.tick(80);assert.ok(s.draws>1);
s.body.dataset.motion='paused';s.mutate(s.body);assert.equal(s.pending.size,0);
s.form.dataset.question='3';s.mutate(s.form);assert.equal(s.values.stage,2,'paused survey changes still render the current question');
s.body.dataset.motion='on';s.mutate(s.body);assert.equal(s.pending.size,1);
s.document.hidden=true;s.visibility();assert.equal(s.pending.size,0);
s.document.hidden=false;s.visibility();assert.equal(s.pending.size,1);
s.intersect(false);assert.equal(s.pending.size,0);s.intersect(true);
s.preference.matches=true;s.prefer();assert.equal(s.pending.size,0);
s=boot({reduced:true});s.intersect(true);assert.equal(s.pending.size,0);assert.ok(s.draws>0);
for(const options of [{noGL:true},{compileFailure:true}]){s=boot(options);assert.equal(s.canvas.hidden,true);assert.equal(s.canvas.parentElement.dataset.fallback,'true');assert.equal(s.pending.size,0);}
s=boot();s.intersect(true);let prevented=false;s.events.webglcontextlost({preventDefault(){prevented=true;}});assert.ok(prevented);assert.equal(s.pending.size,0);assert.equal(s.canvas.hidden,true);
console.log('Survey rendering, stage changes, pause, visibility, reduced motion and fallback checks passed.');
