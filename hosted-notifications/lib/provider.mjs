import {AppError} from './core.mjs';
export function ready(){return !!(process.env.RESEND_API_KEY&&process.env.RESEND_FROM&&process.env.AW_SIGNING_SECRET);}
export class MailProvider{
 async request(path,method='GET',body,key){
  if(!ready())throw new AppError('The email sender still needs configuration.',503);
  let response;try{response=await fetch('https://api.resend.com'+path,{method,headers:{Authorization:'Bearer '+process.env.RESEND_API_KEY,'Content-Type':'application/json',...(key?{'Idempotency-Key':key}:{})},...(body?{body:JSON.stringify(body)}:{}),signal:AbortSignal.timeout(15000),redirect:'error'});}catch{throw new AppError('Email-provider response uncertain. Check delivery status before trying again.',502);}
  if(!response.ok)throw new AppError('Email provider rejected the request. Check sender configuration and account limits.',502);
  const value=await response.json();return value;
 }
 async send(to,subject,content,key){const result=await this.request('/emails','POST',{from:process.env.RESEND_FROM,to:[to],subject,html:content.html,text:content.text},key);if(!result.id)throw new AppError('Email-provider response uncertain.',502);return result.id;}
 async get(id){const r=await this.request('/emails/'+encodeURIComponent(id));return r.last_event||'accepted';}
}
