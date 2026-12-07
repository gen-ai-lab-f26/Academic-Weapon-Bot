const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const code=fs.readFileSync('academic_assistant/static/app.js','utf8');const start=code.indexOf('function allocateCourseVisuals(');const context={};vm.createContext(context);vm.runInContext(code.slice(start),context);
const courses=Array.from({length:8},(_,i)=>({id:'class-'+i,name:'Course '+i}));const first=context.allocateCourseVisuals(courses);
assert.equal(new Set(Object.values(first)).size,8);
const again=context.allocateCourseVisuals([...courses].reverse(),JSON.parse(JSON.stringify(first)));assert.equal(JSON.stringify(again),JSON.stringify(first));
const extended=context.allocateCourseVisuals([...courses,{id:'class-new'}],first);for(const c of courses)assert.equal(extended[c.id],first[c.id]);assert.notEqual(extended['class-new'],undefined);assert.equal(first['class-new'],undefined);
const selection=context.allocateCourseVisuals([courses[3]],first);assert.equal(selection[courses[3].id],first[courses[3].id]);
console.log('Distinct visual assignments survive reload, reorder, selection and new classes.');
