const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const src=fs.readFileSync('academic_assistant/static/app.js','utf8');
const google=src.slice(src.indexOf('function googleAuthorizationURL('),src.indexOf('$("google-connect").onclick='));
const sync=src.slice(src.indexOf('async function syncDrive('),src.indexOf('$("drive-sync").onclick='));
async function scenario(options={}){
 const nodes=new Map(),calls=[],steps=[],messages=[];let opens=0,closed=0,loads=0;
 const popup={location:null,close(){closed++;}};
 const context={URL,libraryData:{drive:{configured:!!options.configured,google:{client_ready:!!options.ready}}},window:{open(){opens++;return options.blocked?null:popup;}},$:(id)=>{if(!nodes.has(id))nodes.set(id,{textContent:'Sync notes',disabled:false,scrollIntoView(){}});return nodes.get(id);},api:async(path)=>{calls.push(path);if(options.fail)throw Error('Google setup failed');return {authorization_url:options.bad?'https://brightspace.nyu.edu/d2l/home':'https://accounts.google.com/o/oauth2/v2/auth?state=fictional'};},showSetup(n){steps.push(n);},loadLibrary:async()=>{loads++;},message(s){messages.push(s);}};
 vm.createContext(context);vm.runInContext(google+'\n'+sync,context);await context.connectGoogle();
 return {context,nodes,calls,steps,popup,get opens(){return opens;},get closed(){return closed;},get loads(){return loads;}};
}
(async()=>{
 let s=await scenario();assert.equal(s.opens,0);assert.deepEqual(s.calls,[]);assert.equal(s.nodes.get('google-registration').open,true);assert.deepEqual(s.steps,[]);
 s=await scenario({ready:true});assert.deepEqual(s.calls,['/api/google/connect']);assert.match(s.popup.location,/^https:\/\/accounts.google.com\//);assert.deepEqual(s.steps,[]);
 s=await scenario({ready:true,bad:true});assert.equal(s.closed,1);assert.equal(s.popup.location,null);assert.match(s.nodes.get('google-auth-status').textContent,/unexpected address/);
 s=await scenario({ready:true,blocked:true});assert.equal(s.calls.length,0,'blocked popups must not start pending OAuth');
 s=await scenario({ready:true,fail:true});assert.equal(s.closed,1);assert.equal(s.nodes.get('google-connect').disabled,false);
 s=await scenario();await s.context.syncDrive({textContent:'Sync',disabled:false});assert.deepEqual(s.steps,[3]);assert.equal(s.calls.length,0);
 s=await scenario({configured:true});await s.context.syncDrive({textContent:'Sync',disabled:false});assert.deepEqual(s.calls,['/api/drive/sync']);assert.equal(s.loads,1);assert.deepEqual(s.steps,[]);
 console.log('Google setup, OAuth destination, popup failure and dedicated Drive-sync routing checks passed.');
})().catch(e=>{console.error(e);process.exitCode=1;});
