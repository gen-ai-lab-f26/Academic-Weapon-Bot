"use strict";
(() => {
 const body=document.body,button=document.getElementById("motion-toggle"),preference=window.matchMedia("(prefers-reduced-motion: reduce)");
 let paused=false;try{paused=localStorage.getItem("aw-motion-paused")==="true";}catch{}
 function sync(){const off=paused||preference.matches;body.dataset.motion=off?"paused":"on";if(button){button.textContent=preference.matches?"Motion: reduced by system":off?"Motion: paused":"Motion: on";button.disabled=preference.matches;button.setAttribute("aria-pressed",String(off));}}
 if(button)button.addEventListener("click",()=>{paused=!paused;try{localStorage.setItem("aw-motion-paused",String(paused));}catch{}sync();});
 if(preference.addEventListener)preference.addEventListener("change",sync);sync();
})();
