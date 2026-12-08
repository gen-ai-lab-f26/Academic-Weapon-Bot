import {sleep} from 'workflow';
import {start} from 'workflow/api';
import {service} from '../lib/runtime.mjs';
async function plan(id,generation){
 'use step';
 console.log('reminder.plan');return service().plan(id,generation);}
async function send(id,generation,at,test=false){
 'use step';
 console.log('reminder.send');return service().sendDue(id,generation,at,{test});}
send.maxRetries=0;
async function recordRun(id,generation,runId){
 'use step';
 console.log('reminder.renew');await service().started(id,generation,runId);}
async function receipt(id,key){
 'use step';
 console.log('reminder.receipt');return service().refreshDelivery(id,key);}
export async function reminders(id,generation,segment=0){
 'use workflow';

 for(let n=0;n<30;n++){const at=await plan(id,generation);if(!at)return;await sleep(new Date(at));const result=await send(id,generation,at);if(result.sent){for(let i=0;i<3;i++){await sleep('30s');const state=await receipt(id,result.key);if(['delivered','bounced','failed','suppressed'].includes(state))break;}}}
 const run=await start(reminders,[id,generation,segment+1],{hook:{token:'reminders:'+id+':'+generation+':'+(segment+1)}});await recordRun(id,generation,run.runId);
}
export async function delayedTest(id,generation,at){
 'use workflow';
 await sleep(new Date(at));const result=await send(id,generation,at,true);if(result.sent){for(let i=0;i<3;i++){await sleep('30s');const state=await receipt(id,result.key);if(['delivered','bounced','failed','suppressed'].includes(state))break;}}return result;}
