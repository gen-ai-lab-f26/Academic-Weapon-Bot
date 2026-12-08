'use client';
import {useEffect,useRef,useState} from 'react';
export default function Connect(){
 const [state,setState]=useState('Connecting to your local Academic Weapon app…');const active=useRef(false);
 useEffect(()=>{
  const params=new URLSearchParams(location.hash.slice(1)),origin=params.get('origin'),nonce=params.get('nonce');
  if(!origin||!/^http:\/\/(127\.0\.0\.1|localhost):[0-9]{1,5}$/.test(origin)||!nonce||!/^[a-f0-9]{32}$/.test(nonce)||!window.opener){setState('Open this connection from Academic Weapon → Email notifications.');return;}
  function ready(){window.opener.postMessage({type:'aw-reminder-ready',nonce},origin);}
  async function receive(event){
   if(event.origin!==origin||event.source!==window.opener||event.data?.type!=='aw-reminder-request'||event.data.nonce!==nonce)return;
   if(active.current)return;active.current=true;const {packet}=event.data;
   if(!packet||!/^[-_A-Za-z0-9]{43,100}$/.test(packet.token||'')||!['enroll','verify','sync','status','test'].includes(packet.payload?.action)){active.current=false;return;}
   setState('Securely processing '+packet.payload.action+'…');
   try{const response=await fetch('/api/reminders',{method:'POST',credentials:'same-origin',headers:{Authorization:'Bearer '+packet.token,'Content-Type':'application/json'},body:JSON.stringify(packet.payload)});const result=await response.json();if(!response.ok)throw Error(typeof result.error==='string'?result.error:'Sign into Vercel and retry.');window.opener.postMessage({type:'aw-reminder-result',nonce,id:packet.id,result},origin);setState('Connected. Keep this window open while you use the app. Scheduled emails keep running after you close it.');}
   catch(e){window.opener.postMessage({type:'aw-reminder-result',nonce,id:packet.id,error:e.message},origin);setState(e.message);}
   finally{active.current=false;}
  }
  window.addEventListener('message',receive);ready();const timer=setInterval(ready,3000);return()=>{clearInterval(timer);window.removeEventListener('message',receive);};
 },[]);
 return <main style={{fontFamily:'Arial,sans-serif',maxWidth:600,margin:'80px auto',padding:24,color:'#15374e'}}><h1>Protected reminder connection</h1><p style={{fontSize:18,lineHeight:1.6}}>{state}</p><p style={{lineHeight:1.6}}>Vercel login protection stays enabled. Browser login cookies stay in this browser; they are not copied into the local app. Only the selected reminder fields are synchronized.</p></main>;
}
