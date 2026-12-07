"use strict";
/* One local renderer shared by the study orb and its launch icons. No network/audio/AI. */
(() => {
  const body=document.body,button=document.getElementById("motion-toggle");
  const preference=window.matchMedia("(prefers-reduced-motion: reduce)");
  let paused=false;try{paused=localStorage.getItem("aw-motion-paused")==="true";}catch{}
  let handle=0,lastDraw=0;
  const states=new Map();
  const observer=typeof IntersectionObserver!=="undefined"?new IntersectionObserver(entries=>{
    entries.forEach(e=>{const state=states.get(e.target);if(state)state.visible=e.isIntersecting;});sync();
  },{threshold:.05}):null;
  function pointsFor(count){const points=[];for(let i=0;i<count;i++){const y=1-(i/(count-1))*2,r=Math.sqrt(Math.max(0,1-y*y)),angle=i*Math.PI*(3-Math.sqrt(5));points.push({x:Math.cos(angle)*r,y,z:Math.sin(angle)*r,phase:angle});}return points;}
  function draw(state,time=0){
    const {canvas,context,points,mini}=state;if(!context)return;
    const w=canvas.width,h=canvas.height,t=time*.00032,rotation=t*.8;
    context.clearRect(0,0,w,h);
    const glow=context.createRadialGradient(w*.5,h*.51,2,w*.5,h*.5,w*.46);glow.addColorStop(0,"rgba(152,80,230,.2)");glow.addColorStop(1,"rgba(112,59,185,0)");context.fillStyle=glow;context.fillRect(0,0,w,h);
    const transformed=points.map(p=>{const ripple=1+.12*Math.sin(p.y*5+t*2.5)+.07*Math.cos(p.phase*.3+t*3);return {x:(p.x*Math.cos(rotation)-p.z*Math.sin(rotation))*ripple,z:(p.x*Math.sin(rotation)+p.z*Math.cos(rotation))*ripple,y:p.y*ripple};}).sort((a,b)=>a.z-b.z);
    for(const p of transformed){const perspective=3/(3-p.z*.4),scale=w*(mini?.34:.285)*perspective;const hue=260+60*Math.sin(p.y*2+t)+35*p.x;const alpha=.3+(p.z+1.3)/2.6*.65;context.fillStyle=`hsla(${hue},${body.dataset.chatState==="thinking"?95:83}%,${59+(p.z+1)*9}%,${Math.min(.98,alpha)})`;context.beginPath();context.arc(w*.5+p.x*scale,h*.48+p.y*scale,mini?Math.max(.65,w*.013*(1+p.z*.25)):Math.max(.7,(1.2+(p.z+1)*.45)*perspective),0,Math.PI*2);context.fill();}
  }
  function globallyRunning(){return !paused&&!preference.matches&&!document.hidden;}
  function active(){return [...states.values()].some(s=>s.visible&&s.canvas.isConnected!==false);}
  function frame(time){handle=0;if(!globallyRunning()||!active())return;if(time-lastDraw>32){for(const s of states.values())if(s.visible&&s.canvas.isConnected!==false)draw(s,time);lastDraw=time;}handle=requestAnimationFrame(frame);}
  function sync(){
    const off=paused||preference.matches;body.dataset.motion=off?"paused":"on";
    if(button){button.textContent=preference.matches?"Motion: reduced by system":off?"Motion: paused":"Motion: on";button.setAttribute("aria-pressed",String(off));button.disabled=preference.matches;}
    if((!globallyRunning()||!active())&&handle){cancelAnimationFrame(handle);handle=0;}
    if(globallyRunning()&&active()&&!handle)handle=requestAnimationFrame(frame);
    if(off)for(const s of states.values())draw(s,0);
  }
  function scan(){
    const canvases=document.querySelectorAll?document.querySelectorAll("canvas[data-orb]"):[document.getElementById("study-orb")].filter(Boolean);
    for(const canvas of canvases){if(states.has(canvas))continue;const context=canvas.getContext("2d");if(!context)continue;const mini=canvas.dataset?.orb==="mini";const state={canvas,context,mini,points:pointsFor(mini?112:1000),visible:!observer};states.set(canvas,state);draw(state,0);if(observer)observer.observe(canvas);}
    for(const [canvas] of states){if(canvas.isConnected===false){if(observer)observer.unobserve(canvas);states.delete(canvas);}}
  }
  if(button)button.addEventListener("click",()=>{paused=!paused;try{localStorage.setItem("aw-motion-paused",String(paused));}catch{}sync();});
  if(preference.addEventListener)preference.addEventListener("change",sync);document.addEventListener("visibilitychange",sync);
  scan();sync();
  if(typeof MutationObserver!=="undefined")new MutationObserver(changes=>{
    const containsOrb=n=>n.nodeType===1&&(n.matches?.("canvas[data-orb]")||n.querySelector?.("canvas[data-orb]"));
    if(changes.some(c=>[...c.addedNodes,...c.removedNodes].some(containsOrb))){scan();sync();}
  }).observe(body,{childList:true,subtree:true});
})();
