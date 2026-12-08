import {start} from 'workflow/api';
import {HookConflictError} from 'workflow/errors';
import {service} from '../../../lib/runtime.mjs';
import {AppError,hash,accountId} from '../../../lib/core.mjs';
import {ready} from '../../../lib/provider.mjs';
import {reminders,delayedTest} from '../../../workflows/reminders.js';
export const runtime='nodejs';export const dynamic='force-dynamic';export const maxDuration=60;
const json=(x,status=200)=>Response.json(x,{status,headers:{'Cache-Control':'no-store','Referrer-Policy':'no-referrer','X-Content-Type-Options':'nosniff'}});
export async function POST(request){try{
 if(Number(request.headers.get('content-length')||0)>200000)return json({error:'Request too large.'},413);
 if(request.headers.get('origin')&&request.headers.get('origin')!==new URL(request.url).origin)return json({error:'Use the local app connection.'},403);
 const token=(request.headers.get('authorization')||'').replace(/^Bearer /,'');accountId(token);
 const raw=await request.text();if(raw.length>200000)return json({error:'Request too large.'},413);const body=JSON.parse(raw);const s=service();let result;
 if(body.action==='enroll'){if(!ready())throw new AppError('Email sender configuration is incomplete.',503);result=await s.enroll(token,body.email);}
 else if(body.action==='verify')result=await s.verify(token,body.code);
 else if(body.action==='sync'){
  result=await s.sync(token,body.snapshot,{reactivate:body.reactivate===true});
  if(result.needs_start){try{let runId;try{runId=(await start(reminders,[result.id,result.generation],{hook:{token:'reminders:'+result.id+':'+result.generation}})).runId;}catch(e){if(HookConflictError.is(e))runId=e.conflictingRunId;else throw e;}await s.started(result.id,result.generation,runId);result=await s.status(token);}catch{throw new AppError('Data saved, but the scheduler did not confirm startup. Retry sync.',503);}}
 }else if(body.action==='status')result=await s.status(token,body.refresh===true);
 else if(body.action==='test'){
  if(body.consent!==true)throw new AppError('Confirm sending this test email.');const test=await s.test(token,body.delay_seconds||0);
  const idempotency=cleanRequest(body.request_id);let runId;try{runId=(await start(delayedTest,[test.id,test.generation,test.at],{hook:{token:'test:'+test.id+':'+idempotency}})).runId;}catch(e){if(HookConflictError.is(e))runId=e.conflictingRunId;else throw e;}result={scheduled:true,at:test.at,run_id:runId};
 }else throw new AppError('Unknown reminder action.');return json(result);
 }catch(e){return json({error:e instanceof AppError?e.message:'The reminder service could not finish. Retry status or sync; no delivery is assumed.'},e instanceof AppError?e.status:503);}}
function cleanRequest(value){if(typeof value!=='string'||!/^[-_a-fA-F0-9]{16,100}$/.test(value))throw new AppError('Retry using the same test request ID.');return hash(value);}
