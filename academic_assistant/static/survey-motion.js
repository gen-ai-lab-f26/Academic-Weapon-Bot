"use strict";
/* One local liquid-glass renderer shared by setup, study and launch icons. */
(() => {
  const body=document.body,form=document.getElementById("profile-form"),surface=document.createElement("canvas");
  const vertex=`attribute vec2 position;void main(){gl_Position=vec4(position,0.,1.);}`;
  const fragment=`precision highp float;
uniform vec2 resolution;uniform float time;uniform float stage;
mat2 rotate2(float a){float s=sin(a),c=cos(a);return mat2(c,-s,s,c);}
float surface(vec3 p){p.xz=rotate2(time*.19)*p.xz;p.xy=rotate2(.12*sin(time*.3))*p.xy;vec3 d=normalize(p+vec3(.0001));float r=.87+.085*sin(3.*d.x+time*.64)*cos(2.5*d.y-time*.42)+.055*sin(3.6*d.z+time*.51)+.035*cos(5.*d.y+time*.3);return length(p)-r;}
vec3 normalAt(vec3 p){vec2 e=vec2(.0015,0.);return normalize(vec3(surface(p+e.xyy)-surface(p-e.xyy),surface(p+e.yxy)-surface(p-e.yxy),surface(p+e.yyx)-surface(p-e.yyx)));}
vec3 studio(vec3 d){vec3 c=vec3(.002,.004,.012);float flow=.12*sin(d.z*2.4+time*.16);float blue=pow(max(0.,dot(d,normalize(vec3(-.7,.2,.6)))),3.);c+=vec3(.005,.22,2.6)*blue;float blue2=exp(-pow((d.y+.55)*5.,2.));c+=vec3(.003,.035,.55)*blue2;float warm=exp(-pow((d.y+.45*d.x-.10+flow)*4.8,2.))*smoothstep(-.65,.3,d.z);c+=vec3(5.,.95,.025)*warm*(.9+.1*stage);float hot=exp(-pow((d.y+.45*d.x-.025+flow)*9.,2.))*smoothstep(-.65,.3,d.z);c+=vec3(2.,.07,.005)*hot;float strip=exp(-pow((d.y+.28*d.x+.4*d.z-.38)*20.,2.));c+=vec3(5.5,5.7,6.)*strip;float pink=exp(-pow((d.x-.32*d.y+.72)*15.,2.));c+=vec3(.65,.002,.25)*pink;return c;}
void main(){vec2 uv=(gl_FragCoord.xy-.5*resolution)/min(resolution.x,resolution.y);vec3 ro=vec3(0.,0.,3.2);vec3 rd=normalize(vec3(uv*2.75,-2.8));float travel=0.;bool hit=false;vec3 p=ro;for(int i=0;i<64;i++){p=ro+rd*travel;float distance=surface(p);if(distance<.0012){hit=true;break;}travel+=max(distance*.72,.002);if(travel>6.)break;}float halo=exp(-dot(uv,uv)*5.);vec3 color=vec3(.012,.026,.055)+vec3(.009,.018,.04)*halo;if(hit){vec3 n=normalAt(p);float facing=max(dot(-rd,n),0.);float fresnel=pow(1.-facing,2.8);vec3 reflected=studio(reflect(rd,n));vec3 through=refract(rd,n,.69);vec3 inner=studio(normalize(through+vec3(.2*sin(time*.21),.13*cos(time*.17),0.)));float depth=pow(facing,.6);vec3 glass=inner*vec3(.4,.6,.9)*(0.28+0.38*depth);color=mix(glass,reflected,.65+.32*fresnel);vec3 light=normalize(vec3(-.5,.8,1.4));float spec=pow(max(dot(n,normalize(light-rd)),0.),90.);color+=vec3(2.2)*spec;color+=vec3(.08,.2,.45)*pow(fresnel,3.);color=color/(vec3(1.)+color);color=pow(color,vec3(.82));}gl_FragColor=hit?vec4(color,1.):vec4(0.);}`;
  let gl,program,lost=false;
  try{
    gl=surface.getContext("webgl",{alpha:true,antialias:true,powerPreference:"low-power",preserveDrawingBuffer:false});
    if(!gl)throw Error("webgl");
    const compile=(type,source)=>{const shader=gl.createShader(type);gl.shaderSource(shader,source);gl.compileShader(shader);if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS))throw Error("shader");return shader;};
    program=gl.createProgram();gl.attachShader(program,compile(gl.VERTEX_SHADER,vertex));gl.attachShader(program,compile(gl.FRAGMENT_SHADER,fragment));gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error("program");
    gl.useProgram(program);const buffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buffer);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,-1,1,1,-1,1,1]),gl.STATIC_DRAW);const position=gl.getAttribLocation(program,"position");gl.enableVertexAttribArray(position);gl.vertexAttribPointer(position,2,gl.FLOAT,false,0,0);
  }catch{lost=true;}
  const uniforms=lost?{}:Object.fromEntries(["resolution","time","stage"].map(key=>[key,gl.getUniformLocation(program,key)]));
  const preference=window.matchMedia("(prefers-reduced-motion: reduce)"),states=new Map();let handle=0,last=0,clock=0,lastDraw=0,stage=0;
  const active=()=>[...states.values()].filter(s=>s.visible&&s.context&&!s.canvas.hidden&&s.canvas.isConnected!==false);
  const targetStage=()=>active().some(s=>s.canvas.id==="survey-liquid")?Math.max(0,Math.min(2,Number(form?.dataset.question||1)-1)):0;
  const running=()=>!lost&&!document.hidden&&!preference.matches&&body.dataset.motion!=="paused"&&active().length>0;
  function fallback(state){state.canvas.hidden=true;state.canvas.parentElement.dataset.fallback="true";}
  function draw(){
    const targets=active();if(lost||document.hidden||!targets.length)return;
    const size=Math.min(window.innerWidth<700?320:440,Math.max(64,...targets.map(s=>Math.round(s.canvas.getBoundingClientRect().width||64))));
    if(surface.width!==size||surface.height!==size){surface.width=size;surface.height=size;}
    gl.viewport(0,0,size,size);gl.uniform2f(uniforms.resolution,size,size);gl.uniform1f(uniforms.time,clock);gl.uniform1f(uniforms.stage,stage);gl.drawArrays(gl.TRIANGLES,0,6);
    for(const s of targets){const n=s.canvas.dataset.liquid==="mini"?64:size;if(s.canvas.width!==n||s.canvas.height!==n){s.canvas.width=n;s.canvas.height=n;}s.context.clearRect(0,0,n,n);s.context.drawImage(surface,0,0,n,n);}
  }
  function frame(now){handle=0;if(!running())return;if(last)clock+=Math.min((now-last)/1000,.06);last=now;stage+=(targetStage()-stage)*.035;if(now-lastDraw>=40){draw();lastDraw=now;}handle=requestAnimationFrame(frame);}
  function sync(){if(!running()){if(handle)cancelAnimationFrame(handle);handle=0;last=0;stage=targetStage();draw();}else if(!handle){last=0;handle=requestAnimationFrame(frame);}}
  const observer=typeof IntersectionObserver!=="undefined"?new IntersectionObserver(entries=>{for(const e of entries){const s=states.get(e.target);if(s)s.visible=e.isIntersecting;}sync();},{threshold:.05}):null;
  function scan(){
    for(const canvas of document.querySelectorAll("canvas[data-liquid]")){
      if(states.has(canvas))continue;
      const state={canvas,visible:!observer,context:canvas.getContext("2d")};states.set(canvas,state);
      if(lost||!state.context){fallback(state);continue;}
      if(observer)observer.observe(canvas);
    }
    for(const [canvas] of states){if(canvas.isConnected===false){if(observer)observer.unobserve(canvas);states.delete(canvas);}}
    sync();
  }
  if(typeof MutationObserver!=="undefined"){
    new MutationObserver(scan).observe(body,{childList:true,subtree:true});
    new MutationObserver(sync).observe(body,{attributes:true,attributeFilter:["data-motion"]});
    if(form)new MutationObserver(()=>{if(!running()){stage=targetStage();draw();}}).observe(form,{attributes:true,attributeFilter:["data-question"]});
  }
  document.addEventListener("visibilitychange",sync);if(preference.addEventListener)preference.addEventListener("change",sync);window.addEventListener("resize",draw);
  surface.addEventListener("webglcontextlost",event=>{event.preventDefault();lost=true;if(handle)cancelAnimationFrame(handle);handle=0;for(const state of states.values())fallback(state);});
  scan();
})();
