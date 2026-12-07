"use strict";
/* Local decorative motion. No microphone, AI, analytics or network access. */
(() => {
  const body=document.body,button=document.getElementById("motion-toggle");
  const preference=window.matchMedia("(prefers-reduced-motion: reduce)");
  let paused=false;
  try{paused=localStorage.getItem("aw-motion-paused")==="true";}catch{}
  const canvas=document.getElementById("study-orb");
  const context=canvas?.getContext("2d");
  let handle=0,lastDraw=0,visible=false;
  const points=[];
  for(let i=0;i<1000;i++){
    const y=1-(i/999)*2,r=Math.sqrt(Math.max(0,1-y*y)),angle=i*Math.PI*(3-Math.sqrt(5));
    points.push({x:Math.cos(angle)*r,y,z:Math.sin(angle)*r,phase:angle});
  }
  function draw(time=0){
    if(!context)return;
    const w=canvas.width,h=canvas.height,t=time*.00032,rotation=t*.8;
    context.clearRect(0,0,w,h);
    const glow=context.createRadialGradient(w*.5,h*.51,15,w*.5,h*.5,w*.45);
    glow.addColorStop(0,"rgba(110,74,210,.12)");glow.addColorStop(.7,"rgba(112,59,185,.05)");glow.addColorStop(1,"rgba(112,59,185,0)");context.fillStyle=glow;context.fillRect(0,0,w,h);
    const thinking=body.dataset.chatState==="thinking";
    const transformed=points.map(p=>{
      const ripple=1+.12*Math.sin(p.y*5+t*2.5)+.07*Math.cos(p.phase*.3+t*3);
      const x=(p.x*Math.cos(rotation)-p.z*Math.sin(rotation))*ripple;
      const z=(p.x*Math.sin(rotation)+p.z*Math.cos(rotation))*ripple;
      const y=p.y*ripple;
      return {x,y,z};
    }).sort((a,b)=>a.z-b.z);
    for(const p of transformed){
      const perspective=3/(3-p.z*.4),scale=w*.285*perspective;
      const x=w*.5+p.x*scale,y=h*.48+p.y*scale;
      const hue=260+60*Math.sin(p.y*2+t)+35*p.x;
      const alpha=.24+(p.z+1.3)/2.6*.66;
      context.fillStyle=`hsla(${hue},${thinking?95:83}%,${58+(p.z+1)*9}%,${Math.min(.95,alpha)})`;
      context.beginPath();context.arc(x,y,Math.max(.7,(1.2+(p.z+1)*.45)*perspective),0,Math.PI*2);context.fill();
    }
  }
  function running(){return !paused&&!preference.matches&&!document.hidden&&visible;}
  function frame(time){
    handle=0;if(!running())return;
    if(time-lastDraw>32){draw(time);lastDraw=time;}
    handle=requestAnimationFrame(frame);
  }
  function sync(){
    const off=paused||preference.matches;
    body.dataset.motion=off?"paused":"on";
    if(button){button.textContent=preference.matches?"Motion: reduced by system":off?"Motion: paused":"Motion: on";button.setAttribute("aria-pressed",String(off));button.disabled=preference.matches;}
    if(!running()&&handle){cancelAnimationFrame(handle);handle=0;}
    if(running()&&!handle)handle=requestAnimationFrame(frame);
    if(off||!visible)draw(0);
  }
  if(button)button.addEventListener("click",()=>{paused=!paused;try{localStorage.setItem("aw-motion-paused",String(paused));}catch{}sync();});
  if(preference.addEventListener)preference.addEventListener("change",sync);
  document.addEventListener("visibilitychange",sync);
  if(canvas&&typeof IntersectionObserver!=="undefined"){
    new IntersectionObserver(entries=>{visible=entries.some(e=>e.isIntersecting);sync();},{threshold:.05}).observe(canvas);
  }else if(canvas){visible=true;}
  draw(0);sync();
})();
