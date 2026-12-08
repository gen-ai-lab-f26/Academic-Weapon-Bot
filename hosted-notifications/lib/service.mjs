import {randomInt} from 'node:crypto';
import {AppError,accountId,email,allowed,hash,hmac,constant,validateSnapshot,nextSlot,reportFor,render,newGeneration} from './core.mjs';
import {mutate} from './store.mjs';
const path=id=>'students/'+id+'.json';
export function publicStatus(r){return {verified:!!r?.verified,email:r?.email||'',enabled:!!r?.snapshot?.preferences.enabled,next_send_at:r?.next_send_at||null,scheduler_state:r?.scheduler_state||'not_started',last_synced_at:r?.last_synced_at||null,error:r?.error||null,unsubscribed:!!r?.unsubscribed_at,deliveries:Object.values(r?.deliveries||{}).slice(-5).map(d=>({at:d.at,status:d.status,provider_id:d.provider_id||null}))};}
export class ReminderService{
 constructor(store,mail,clock=()=>new Date(),base=process.env.AW_SERVICE_URL||(process.env.VERCEL_PROJECT_PRODUCTION_URL?'https://'+process.env.VERCEL_PROJECT_PRODUCTION_URL:'')){this.store=store;this.mail=mail;this.clock=clock;this.base=base;}
 async row(id){return (await this.store.read(path(id)))?.data;}
 async enroll(token,address){
  const id=accountId(token);address=email(address);if(!allowed(address))throw new AppError('This email is not enabled for the reminder beta.',403);
  const now=this.clock();const old=await this.row(id);if(old?.email===address&&old.verified&&!old.replaced_by)return publicStatus(old);
  const code=String(randomInt(100000,1000000));const codeHash=hmac(id+':'+code);const day=now.toISOString().slice(0,10);
  await mutate(this.store,'rates/'+hash(address)+'.json',r=>{r=r||{day,count:0};if(r.day!==day)r={day,count:0};if(r.count>=5||r.last_at&&now.getTime()-Date.parse(r.last_at)<60000)throw new AppError('Please wait before requesting another code.',429);r.count++;r.last_at=now.toISOString();return r;});
  const row=await mutate(this.store,path(id),r=>({...r,email:address,verified:false,generation:newGeneration(),snapshot:null,deliveries:r?.deliveries||{},verify:{hash:codeHash,expires:now.getTime()+15*60000,attempts:0},scheduler_state:'awaiting_verification',error:null}));
  try{await this.mail.send(address,'Academic Weapon verification code: '+code,{html:'<h1>'+code+'</h1><p>Enter this code in Academic Weapon to enable hosted reminders. It expires in 15 minutes.</p>',text:'Academic Weapon verification code: '+code+'\nExpires in 15 minutes.'},'verify/'+id+'/'+hash(codeHash));}
  catch(e){await mutate(this.store,path(id),r=>({...r,error:'Verification email failed or is uncertain. Check your inbox before requesting again.'}));throw e;}
  return {...publicStatus(row),code_sent:true};
 }
 async verify(token,code){
  const id=accountId(token);if(typeof code!=='string'||!/^\d{6}$/.test(code))throw new AppError('Enter the six-digit email code.');let ok=false;
  const row=await mutate(this.store,path(id),r=>{if(!r||!r.verify||r.verify.expires<this.clock().getTime()||r.verify.attempts>=6)throw new AppError('The code expired. Request a new one.',403);r.verify.attempts++;ok=constant(r.verify.hash,hmac(id+':'+code));if(ok){r.verified=true;r.verify=null;r.replaced_by=null;r.error=null;r.scheduler_state='awaiting_sync';}return r;});
  if(!ok)throw new AppError('That code did not match.',403);
  let previous=null;await mutate(this.store,'emails/'+hash(row.email)+'.json',r=>{previous=r?.id;return {id};});
  if(previous&&previous!==id)await mutate(this.store,path(previous),r=>{if(!r)return {verified:false};r.verified=false;r.replaced_by=id;if(r.snapshot)r.snapshot.preferences.enabled=false;r.generation=newGeneration();r.scheduler_state='off';r.next_send_at=null;return r;});
  return publicStatus(row);
 }
 async sync(token,snapshot,{reactivate=false}={}){
  const id=accountId(token);const value=validateSnapshot(snapshot);const contentHash=hash(JSON.stringify(value));
  const row=await mutate(this.store,path(id),r=>{if(!r?.verified)throw new AppError('Verify your email first.',403);
   if(r.unsubscribed_at&&!reactivate)value.preferences.enabled=false;if(reactivate)r.unsubscribed_at=null;
   const prev=r.snapshot?.preferences;const p=value.preferences;const timingChanged=!prev||p.enabled!==prev.enabled||p.time!==prev.time||p.timezone!==prev.timezone||p.frequency!==prev.frequency;
   if(timingChanged||r.scheduler_state==='failed'||r.scheduler_state==='expired'){r.generation=newGeneration();r.run_id=null;r.error=null;r.scheduler_state=p.enabled?'pending_start':'off';}
   r.snapshot=value;r.snapshot_hash=contentHash;r.last_synced_at=this.clock().toISOString();
   if(!p.enabled){r.scheduler_state='off';r.next_send_at=null;}
   return r;
  });return {id,generation:row.generation,needs_start:row.snapshot.preferences.enabled&&!row.run_id&&!row.error,...publicStatus(row)};
 }
 async started(id,generation,runId){return mutate(this.store,path(id),r=>{if(r?.generation!==generation)return r;r.run_id=runId;r.scheduler_state='scheduled';r.next_send_at=nextSlot(r.snapshot.preferences,this.clock()).toISOString();return r;});}
 async plan(id,generation){
  const r=await this.row(id);if(!r?.verified||r.generation!==generation||!r.snapshot?.preferences.enabled||r.error)return null;
  if(this.clock().getTime()-Date.parse(r.last_synced_at)>120*86400000){await mutate(this.store,path(id),x=>({...x,scheduler_state:'expired',next_send_at:null}));return null;}
  const at=nextSlot(r.snapshot.preferences,this.clock()).toISOString();await mutate(this.store,path(id),x=>{if(x.generation===generation){x.next_send_at=at;x.scheduler_state='scheduled';}return x;});return at;
 }
 unsubscribeSignature(id){return hmac('unsubscribe:'+id);}
 async unsubscribe(id,signature){if(!/^[a-f0-9]{64}$/.test(id)||!constant(this.unsubscribeSignature(id),signature))throw new AppError('Invalid unsubscribe link.',403);await mutate(this.store,path(id),r=>{if(!r)throw new AppError('Subscription not found.',404);if(r.snapshot)r.snapshot.preferences.enabled=false;r.unsubscribed_at=this.clock().toISOString();r.generation=newGeneration();r.scheduler_state='off';r.next_send_at=null;return r;});return {disabled:true};}
 async status(token,refresh=false){const id=accountId(token);let r=await this.row(id);if(!r)throw new AppError('Connect this device first.',401);if(refresh){for(const [key,d] of Object.entries(r.deliveries||{}).slice(-5)){if(d.provider_id&&!['delivered','bounced','failed','suppressed'].includes(d.status)){try{const state=await this.mail.get(d.provider_id);await mutate(this.store,path(id),x=>{x.deliveries[key].status=state;return x;});}catch{ /* retain prior known state */ }}}r=await this.row(id);}return publicStatus(r);}
 async sendDue(id,generation,at,{test=false}={}){
  const now=this.clock();let r=await this.row(id);if(!r?.verified||r.generation!==generation||!r.snapshot?.preferences.enabled||r.error)return {sent:false,reason:'inactive'};
  if(!test&&(now.getTime()<Date.parse(at)-1000||now.getTime()-Date.parse(at)>6*3600000))return {sent:false,reason:'outside_window'};
  const seen=Object.values(r.deliveries||{}).flatMap(d=>d.signals||[]);const report=reportFor(r.snapshot,now,seen);
  if(report.empty&&!test)return {sent:false,reason:'empty'};
  const key=test?'test:'+at:'digest:'+report.date+':'+report.timezone;const providerKey=hash(id+':'+key);const fingerprint=r.snapshot_hash;
  let claimed=false;
  await mutate(this.store,path(id),x=>{claimed=false;if(x.generation!==generation||!x.snapshot.preferences.enabled||x.deliveries?.[key])return x;
   if(test&&Object.keys(x.deliveries||{}).filter(k=>k.startsWith('test:')&&k.includes(now.toISOString().slice(0,10))).length>=3)throw new AppError('Three test emails per day maximum.',429);
   x.deliveries=x.deliveries||{};x.deliveries[key]={at:now.toISOString(),status:'reserved',signals:report.signals};x.deliveries=Object.fromEntries(Object.entries(x.deliveries).slice(-90));claimed=true;return x;});
  if(!claimed)return {sent:false,reason:'duplicate'};
  r=await this.row(id);if(r.generation!==generation||!r.snapshot.preferences.enabled||r.snapshot_hash!==fingerprint){await this.setDelivery(id,key,{status:'cancelled'});return {sent:false,reason:'changed_before_send'};}
  const unsubscribe=this.base+'/unsubscribe?id='+id+'&sig='+this.unsubscribeSignature(id);const content=render(report,unsubscribe);
  try{const providerId=await this.mail.send(r.email,test?'Academic Weapon test — '+report.subject:report.subject,content,providerKey);await this.setDelivery(id,key,{status:'accepted',provider_id:providerId});return {sent:true,key,provider_id:providerId};}
  catch(e){await this.setDelivery(id,key,{status:'uncertain'});await mutate(this.store,path(id),x=>({...x,error:'Delivery uncertain. Check your inbox and delivery status before sending another test.',scheduler_state:'paused'}));throw e;}
 }
 async setDelivery(id,key,fields){return mutate(this.store,path(id),r=>{if(r?.deliveries[key])Object.assign(r.deliveries[key],fields);return r;});}
 async refreshDelivery(id,key){const r=await this.row(id);const d=r?.deliveries[key];if(!d?.provider_id)return null;try{const state=await this.mail.get(d.provider_id);await this.setDelivery(id,key,{status:state});return state;}catch{return d.status;}}
 async test(token,delaySeconds=0){const id=accountId(token);const r=await this.row(id);if(!r?.verified||!r.snapshot?.preferences.enabled)throw new AppError('Verify and enable reminders first.',403);if(![0,60].includes(delaySeconds))throw new AppError('Choose immediate or 60-second test.');return {id,generation:r.generation,at:new Date(this.clock().getTime()+delaySeconds*1000).toISOString(),test:true};}
}
