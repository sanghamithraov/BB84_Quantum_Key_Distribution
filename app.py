import json

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components 
from observatory import render_observatory

from bb84 import run_bb84
from security_centre import render_security_centre
from error_correction import reconcile_keys
from privacy_amplification import toeplitz_hash, estimate_output_length, bits_to_string
from key_verification import verify_final_keys

# Force the dark theme from code so no separate config file is needed.
try:
    from streamlit import config as _cfg
    for _k, _v in {
        "theme.base": "dark",
        "theme.backgroundColor": "#01020a",
        "theme.secondaryBackgroundColor": "#0a1424",
        "theme.textColor": "#e9f4ff",
        "theme.primaryColor": "#5fe1ff",
    }.items():
        _cfg.set_option(_k, _v)
except Exception:
    pass


# ==================================================
# PAGE
# ==================================================

st.set_page_config(
    page_title="BEYOND THE CLASSICAL | BB84",
    page_icon="⚛️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

ss = st.session_state
ss.setdefault("bits", 100)
ss.setdefault("eve", False)


def html(s: str) -> str:
    """Strip indentation and blank lines so markdown never turns HTML into a code block."""
    return "\n".join(l.strip() for l in s.splitlines() if l.strip())


# ==================================================
# DESIGN SYSTEM
# ==================================================

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Inter:wght@300;400;500;600&family=Space+Grotesk:wght@300;400;500;600;700&display=swap');

:root{
  --void:#01020a; --ink:#e9f4ff; --mute:#8aa3c2;
  --cyan:#5fe1ff; --gold:#ffc46b; --violet:#b58aff; --red:#ff5d73; --green:#5ff0c4;
  --line:rgba(120,190,255,.15);
}
.stApp, [data-testid="stAppViewContainer"]{
  background:
    radial-gradient(ellipse at 15% -10%, #0a1a30 0%, transparent 50%),
    radial-gradient(ellipse at 100% 30%, #150d2e 0%, transparent 42%),
    var(--void) !important;
  color:var(--ink); font-family:'Inter',sans-serif;
}
header[data-testid="stHeader"]{background:transparent;}
#MainMenu, footer{visibility:hidden;}
.block-container{max-width:1400px; padding:1rem 1.6rem 4rem;}
h1,h2,h3{font-family:'Space Grotesk',sans-serif !important; color:var(--ink) !important;}

iframe{
  border-radius:22px; border:1px solid var(--line) !important;
  box-shadow:0 40px 120px #000d, 0 0 90px #2b9dce14;
}

/* section headers */
.sec{display:flex; align-items:center; gap:16px; margin:64px 0 8px;}
.sec-num{font-family:'DM Mono',monospace; color:var(--gold); font-size:12px; letter-spacing:4px;}
.sec-title{font-family:'Space Grotesk',sans-serif; font-weight:300; font-size:24px; letter-spacing:7px;}
.sec-line{flex:1; height:1px; background:linear-gradient(90deg,var(--line),transparent);}
.sec-sub{color:var(--mute); font-size:13px; margin:0 0 18px; letter-spacing:.4px;}

/* glass */
.panel{
  background:linear-gradient(160deg, rgba(16,32,54,.62), rgba(5,10,20,.78));
  backdrop-filter:blur(16px);
  border:1px solid var(--line); border-radius:18px; padding:26px;
  box-shadow:inset 0 1px 0 #ffffff10, 0 24px 60px #000a;
}
.mono-cyan{color:var(--cyan); font-family:'DM Mono',monospace; font-size:11px; letter-spacing:3px;}
.muted{color:var(--mute); font-size:13px; line-height:1.7;}

/* stats (they lift toward you on hover) */
.grid3{display:grid; grid-template-columns:repeat(3,1fr); gap:14px; margin-bottom:16px;}
@media(max-width:800px){.grid3{grid-template-columns:1fr;}}
.stat{
  position:relative; overflow:hidden; padding:20px 22px; border-radius:16px;
  background:linear-gradient(160deg, rgba(16,32,54,.7), rgba(5,10,20,.8));
  border:1px solid var(--line);
  transition:transform .35s cubic-bezier(.2,.8,.2,1), box-shadow .35s;
}
.stat:hover{transform:perspective(900px) translateZ(26px) rotateX(5deg); box-shadow:0 30px 60px #000c, 0 0 40px #5fe1ff22;}
.stat::after{content:""; position:absolute; left:0; top:0; height:2px; width:100%;
  background:linear-gradient(90deg,var(--gold),var(--cyan),transparent);}
.stat-l{font-family:'DM Mono',monospace; font-size:10px; letter-spacing:3px; color:var(--mute);}
.stat-v{font-family:'Space Grotesk',sans-serif; font-size:40px; font-weight:300; color:var(--cyan);
        text-shadow:0 0 28px #5fe1ff55; margin-top:6px;}
.stat-s{font-size:11px; color:#6b84a3;}

/* controls */
.stButton > button{
  background:linear-gradient(100deg,#0b5f88,#2a4fb8 60%,#6a43d0);
  color:#fff; border:1px solid #7be8ff; border-radius:12px; min-height:56px;
  font-family:'DM Mono',monospace; font-weight:500; letter-spacing:3px; font-size:13px;
  transition:all .25s ease; animation:pulse 3.2s ease-in-out infinite;
}
.stButton > button:hover{border-color:#fff; box-shadow:0 0 44px #5fe1ff77; transform:translateY(-2px); color:#fff;}
@keyframes pulse{0%,100%{box-shadow:0 0 0 #5fe1ff00;}50%{box-shadow:0 0 28px #5fe1ff40;}}
.stDownloadButton > button{background:transparent; border:1px solid var(--gold); color:var(--gold);
  font-family:'DM Mono',monospace; letter-spacing:2px; border-radius:12px;}
.stDownloadButton > button:hover{background:#ffc46b18; color:#ffd9a0; border-color:#ffd9a0;}
[data-testid="stWidgetLabel"] p{font-family:'DM Mono',monospace; font-size:11px; letter-spacing:3px; color:var(--mute);}
[data-testid="stExpander"]{border:1px solid var(--line) !important; border-radius:16px; background:rgba(8,16,30,.55);}
[data-testid="stExpander"] summary{font-family:'DM Mono',monospace; letter-spacing:3px; font-size:12px; color:var(--mute);}

/* verdicts */
.verdict{padding:18px 20px; border-radius:14px; font-size:13px; line-height:1.7; letter-spacing:.3px;}
.v-good{color:var(--green); border:1px solid #1f7a66; background:linear-gradient(90deg,#0b2b27,#06171a);}
.v-warn{color:#ffd29a; border:1px solid #9a6a2c; background:linear-gradient(90deg,#33220d,#1a1208);}
.v-bad{color:#ffa3b0; border:1px solid #b03a50; background:linear-gradient(90deg,#3d1322,#1a0a12); box-shadow:0 0 50px #ff5d7326;}

/* gauge */
.gauge{width:100%; max-width:380px; display:block; margin:0 auto;}
.g-val{font-family:'Space Grotesk',sans-serif; font-size:30px; font-weight:300; fill:#e9f4ff;}
.g-lbl{font-family:'DM Mono',monospace; font-size:7px; letter-spacing:3px; fill:#7f98b8;}

/* the key: aligned Alice/Bob bit pairs */
.keypanel{display:flex; gap:20px; align-items:center;}
.key-axis{display:flex; flex-direction:column; gap:22px; font-family:'DM Mono',monospace; font-size:10px; letter-spacing:3px; color:var(--mute);}
.pairs{display:flex; flex-wrap:wrap; gap:7px; flex:1;}
.pair{display:flex; flex-direction:column; gap:3px; padding:3px; border-radius:9px; border:1px solid transparent;}
.pair i{font-style:normal; width:24px; height:28px; display:grid; place-items:center; border-radius:7px;
  font-family:'DM Mono',monospace; font-size:12px;}
.pair .a.b1{background:#0b3b50; color:#8cecff; box-shadow:0 0 14px #5fe1ff40;}
.pair .a.b0{background:#0a1626; color:#46647f;}
.pair .b.b1{background:#2b1b57; color:#cdb9ff; box-shadow:0 0 14px #b58aff40;}
.pair .b.b0{background:#0a1626; color:#594f85;}
.pair.bad{border-color:var(--red); background:#3a1220; box-shadow:0 0 22px #ff5d7366;}
.key-foot{margin-top:18px; font-family:'DM Mono',monospace; font-size:11px; letter-spacing:2px; color:#6b84a3;}
.dist{display:flex; align-items:center; gap:14px; margin-top:12px; font-family:'DM Mono',monospace; font-size:11px; color:var(--mute);}
.dist > span:first-child{width:60px; letter-spacing:3px;}
.dbar{flex:1; height:6px; border-radius:6px; background:#12233a; overflow:hidden;}
.dbar b{display:block; height:100%;}

/* record table */
.rec{max-height:360px; overflow:auto; border:1px solid var(--line); border-radius:12px;}
.rec table{width:100%; border-collapse:collapse; font-family:'DM Mono',monospace; font-size:12px;}
.rec th{position:sticky; top:0; background:#0a1626; color:#6f89aa; letter-spacing:2px; font-weight:400; padding:10px 14px; text-align:left;}
.rec td{padding:7px 14px; border-top:1px solid #0f2036; color:#b8cde6;}
.rec tr.err td{background:#2a0f1a; color:#ff9aa8;}
.rec .yes{color:var(--green);} .rec .no{color:#4c6482;}
/* dark-theme safety net (works even if the browser is in light theme) */
:where(.stApp) :where(p, label, li, h1, h2, h3){color:#e9f4ff;}
[data-testid="stCaptionContainer"]{color:#8aa3c2 !important;}
[data-testid="stSliderThumbValue"], [data-testid="stTickBarMin"], [data-testid="stTickBarMax"]{color:#e9f4ff !important;}
div[data-baseweb="slider"] div[role="slider"]{background:#5fe1ff !important; box-shadow:0 0 14px #5fe1ff88;}
[data-testid="stExpander"] details, [data-testid="stExpander"] summary{background:transparent !important; color:#8aa3c2;}
</style>
""",
    unsafe_allow_html=True,
)


# ==================================================
# THE 3D SCENE
# Two particle-built quantum nodes (Alice / Bob) in deep space.
# Photons fly between them carrying polarization.  Eve is a red crystal in the middle.
# After a run, the REAL simulation data drives the photons.
# ==================================================

SCENE_HTML = r"""
<!DOCTYPE html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Space+Grotesk:wght@200;300;400;600&display=swap" rel="stylesheet">
<style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:100%;height:100%;background:#01020a;overflow:hidden;font-family:'Space Grotesk',sans-serif;color:#eaf6ff}
body.fine{cursor:none}
#stage{position:absolute;inset:0;animation:fade 1.4s ease both}
@keyframes fade{from{opacity:0}to{opacity:1}}
.ui{position:absolute;inset:0;pointer-events:none}
.brand{position:absolute;left:36px;top:30px;font-family:'DM Mono',monospace;font-size:11px;letter-spacing:5px;color:#7be8ff}
.pill{position:absolute;right:36px;top:24px;font-family:'DM Mono',monospace;font-size:11px;letter-spacing:3px;color:#5ff0c4;
  border:1px solid #1f7a66;background:#08231fcc;padding:9px 16px;border-radius:99px;backdrop-filter:blur(8px)}
.pill.red{color:#ff8a9b;border-color:#a8364b;background:#2a0d17cc}
.pill i{display:inline-block;width:7px;height:7px;border-radius:50%;background:currentColor;margin-right:10px;box-shadow:0 0 10px currentColor;animation:b 1.6s infinite}
@keyframes b{50%{opacity:.25}}
.title{position:absolute;left:0;right:0;top:12%;text-align:center}
.t1{font-weight:200;font-size:clamp(22px,3.4vw,46px);letter-spacing:.7em;margin-right:-.7em;opacity:0;animation:rise 1.8s 2.2s forwards}
.t2{font-weight:600;font-size:clamp(34px,6.4vw,92px);letter-spacing:.12em;margin-right:-.12em;line-height:1.05;
  background:linear-gradient(95deg,#8ff0ff 5%,#ffffff 45%,#ffc46b 100%);-webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 0 34px #5fe1ff44);opacity:0;animation:rise 1.9s 2.5s forwards}
.sub{margin-top:18px;font-family:'DM Mono',monospace;font-size:11px;letter-spacing:5px;color:#8aa3c2;opacity:0;animation:rise 1.8s 3s forwards}
body.fast .t1{animation-delay:.2s}body.fast .t2{animation-delay:.4s}body.fast .sub{animation-delay:.7s}
@keyframes rise{from{opacity:0;transform:translateY(30px) scale(.97);filter:blur(12px)}to{opacity:1;transform:none;filter:blur(0)}}
.lbl{position:absolute;transform:translate(-50%,-50%);text-align:center;font-family:'DM Mono',monospace;font-size:12px;letter-spacing:6px;text-shadow:0 0 18px #000}
.lbl small{display:block;margin-top:7px;font-size:9px;letter-spacing:3px;color:#7f98b8}
.lbl.eve{color:#ff8a9b}
.hud{position:absolute;left:36px;bottom:30px;font-family:'DM Mono',monospace;font-size:11px;letter-spacing:3px;color:#cfe6ff}
.legend{position:absolute;right:36px;bottom:30px;display:flex;gap:22px;font-family:'DM Mono',monospace;font-size:10px;letter-spacing:2px;color:#8aa3c2}
.legend i{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:8px;vertical-align:middle}
.hint{position:absolute;left:0;right:0;bottom:30px;text-align:center;font-family:'DM Mono',monospace;font-size:10px;letter-spacing:4px;color:#4d6584}
#cur{position:fixed;left:0;top:0;width:34px;height:34px;border:1px solid #7be8ff99;border-radius:50%;pointer-events:none;opacity:0;
  transition:opacity .3s;box-shadow:0 0 18px #5fe1ff55, inset 0 0 12px #5fe1ff33;z-index:9}
#nogl{display:none;position:absolute;inset:0;align-items:center;justify-content:center;text-align:center;
  font-family:'DM Mono',monospace;letter-spacing:3px;font-size:12px;color:#8aa3c2;padding:40px;line-height:2}
@media(max-width:760px){.legend{display:none}.hint{display:none}.brand{left:20px}.pill{right:16px}.hud{left:20px;font-size:10px}}
</style></head><body>
<div id="stage"></div>
<div class="ui">
  <div class="brand">⚛ QUANTUM KEY DISTRIBUTION</div>
  <div class="pill" id="pill"></div>
  <div class="title">
    <div class="t1">BEYOND</div>
    <div class="t2">THE CLASSICAL.</div>
    <div class="sub">BB84 · LIVE QUANTUM CHANNEL</div>
  </div>
  <div class="lbl" id="la">ALICE<small>PREPARES QUBITS</small></div>
  <div class="lbl" id="lb">BOB<small>MEASURES QUBITS</small></div>
  <div class="lbl eve" id="le" style="display:none">EVE<small>INTERCEPT · RESEND</small></div>
  <div class="hud" id="hud"></div>
  <div class="hint">DRAG TO ROTATE · MOVE TO DISTURB THE PARTICLES</div>
  <div class="legend">
    <span><i style="background:#59e0ff;box-shadow:0 0 8px #59e0ff"></i>Z BASIS</span>
    <span><i style="background:#e873ff;box-shadow:0 0 8px #e873ff"></i>X BASIS</span>
    <span><i style="background:#ffc46b;box-shadow:0 0 8px #ffc46b"></i>KEY BIT</span>
    <span><i style="background:#ff4d63;box-shadow:0 0 8px #ff4d63"></i>ERROR</span>
  </div>
</div>
<div id="cur"></div>
<div id="nogl">WEBGL IS UNAVAILABLE IN THIS BROWSER.<br>ENABLE HARDWARE ACCELERATION TO SEE THE 3D CHANNEL.</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/shaders/CopyShader.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/shaders/LuminosityHighPassShader.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/postprocessing/EffectComposer.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/postprocessing/RenderPass.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/postprocessing/ShaderPass.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/postprocessing/UnrealBloomPass.js"></script>
<script>
(function(){
'use strict';
function nogl(){ document.getElementById('nogl').style.display='flex'; }
if(typeof THREE==='undefined'){ nogl(); return; }

const D=__DATA__;
const EVE=!!D.eve, HAS=D.photons.length>0;
const TOUCH=matchMedia('(pointer:coarse)').matches;
const BLOOM={strength:0.95, radius:0.7, threshold:0.16};   // <- tune the glow here

if(!TOUCH) document.body.classList.add('fine');
let INTRO=true;
try{ if(window.parent.__bkIntro) INTRO=false; window.parent.__bkIntro=true; }catch(e){}
if(!INTRO) document.body.classList.add('fast');

/* ---------- HUD text ---------- */
const pill=document.getElementById('pill');
if(EVE){ pill.className='pill red'; pill.innerHTML='<i></i>EAVESDROPPER ACTIVE'; }
else if(HAS){ pill.innerHTML='<i></i>TRANSMISSION COMPLETE'; }
else { pill.innerHTML='<i></i>SYSTEM READY'; }
if(D.summary){
  document.getElementById('hud').textContent=
    'SIFTED '+D.summary.sifted+' / '+D.summary.n+'   ·   ERRORS '+D.summary.errors+'   ·   QBER '+D.summary.qber.toFixed(2)+'%';
}
if(EVE) document.getElementById('le').style.display='block';

/* ---------- renderer ---------- */
let renderer;
try{ renderer=new THREE.WebGLRenderer({antialias:false,powerPreference:'high-performance'}); }
catch(e){ nogl(); return; }
const PR=Math.min(window.devicePixelRatio||1, TOUCH?1.5:1.75);
renderer.setPixelRatio(PR);
renderer.setSize(innerWidth,innerHeight);
renderer.setClearColor(0x01020a,1);
document.getElementById('stage').appendChild(renderer.domElement);

const scene=new THREE.Scene();
const camera=new THREE.PerspectiveCamera(50,innerWidth/innerHeight,.1,400);
const world=new THREE.Group(); scene.add(world);

const ADD={transparent:true,depthWrite:false,blending:THREE.CustomBlending,
           blendEquation:THREE.AddEquation,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor};
const mouseW=new THREE.Vector3(999,999,999);
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const smooth=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t);};
const lerp=(a,b,t)=>a+(b-a)*t;

function glowTex(){
  const c=document.createElement('canvas'); c.width=c.height=128;
  const x=c.getContext('2d'), g=x.createRadialGradient(64,64,0,64,64,64);
  g.addColorStop(0,'rgba(255,255,255,1)'); g.addColorStop(.2,'rgba(255,255,255,.5)'); g.addColorStop(.55,'rgba(255,255,255,.12)'); g.addColorStop(1,'rgba(255,255,255,0)');
  x.fillStyle=g; x.fillRect(0,0,128,128); return new THREE.CanvasTexture(c);
}
const GT=glowTex();
function glow(color,scale,opacity){
  const s=new THREE.Sprite(new THREE.SpriteMaterial({map:GT,color:color,transparent:true,opacity:opacity==null?1:opacity,
    blending:THREE.AdditiveBlending,depthWrite:false}));
  s.scale.set(scale,scale,1); return s;
}
function lineMat(color,opacity){
  return new THREE.MeshBasicMaterial({color:color,transparent:true,opacity:opacity,blending:THREE.AdditiveBlending,depthWrite:false});
}

/* ---------- layout ---------- */
const S={vertical:false,L:9,sc:1,yoff:-0.8,R0:3.4,axis:new THREE.Vector3(1,0,0),p1:new THREE.Vector3(0,1,0),p2:new THREE.Vector3(0,0,1)};
function computeLayout(){
  const a=innerWidth/innerHeight;
  if(a<1){ S.vertical=true; S.sc=0.64; S.L=6.2; S.yoff=-1.6; S.axis.set(0,-1,0); S.p1.set(1,0,0); }
  else   { S.vertical=false; S.sc=Math.min(1,a/1.75); S.L=9.2*S.sc; S.yoff=-0.8; S.axis.set(1,0,0); S.p1.set(0,1,0); }
  world.position.y=S.yoff;
}

/* ---------- background: deep-space stars ---------- */
(function(){
  const N=4200,pos=new Float32Array(N*3),col=new Float32Array(N*3);
  for(let i=0;i<N;i++){
    const r=160+Math.random()*200,th=Math.random()*6.2832,ph=Math.acos(2*Math.random()-1);
    pos[i*3]=r*Math.sin(ph)*Math.cos(th);pos[i*3+1]=r*Math.cos(ph);pos[i*3+2]=r*Math.sin(ph)*Math.sin(th);
    const b=.25+Math.random()*.75,w=Math.random();
    col[i*3]=b*(.75+.25*w);col[i*3+1]=b*.9;col[i*3+2]=b;
  }
  const g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.BufferAttribute(pos,3));
  g.setAttribute('color',new THREE.BufferAttribute(col,3));
  window._stars=new THREE.Points(g,new THREE.PointsMaterial({size:1.5,sizeAttenuation:false,vertexColors:true,transparent:true,opacity:.9,depthWrite:false}));
  scene.add(window._stars);
})();
const bgA=glow(0x1a7fc8,48,.2), bgB=glow(0x6a3ad8,48,.2);
bgA.position.z=-20; bgB.position.z=-20; scene.add(bgA); scene.add(bgB);

/* ---------- flying dust + foreground bokeh (this is what makes it feel like it is coming out of the screen) ---------- */
function makeDust(N,z0,range,sizeMin,sizeMax,speedMin,speedMax,spread,scalePx,bokeh){
  const P=new Float32Array(N*3),V=new Float32Array(N),Z=new Float32Array(N),H=new Float32Array(N),pos=new Float32Array(N*3);
  for(let i=0;i<N;i++){
    P[i*3]=(Math.random()-.5)*spread; P[i*3+1]=(Math.random()-.5)*spread*.55; P[i*3+2]=z0+Math.random()*range;
    V[i]=speedMin+Math.random()*(speedMax-speedMin); Z[i]=sizeMin+Math.random()*(sizeMax-sizeMin); H[i]=Math.random();
  }
  const g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.BufferAttribute(pos,3));
  g.setAttribute('aP',new THREE.BufferAttribute(P,3));
  g.setAttribute('aV',new THREE.BufferAttribute(V,1));
  g.setAttribute('aS',new THREE.BufferAttribute(Z,1));
  g.setAttribute('aH',new THREE.BufferAttribute(H,1));
  const m=new THREE.ShaderMaterial(Object.assign({
    uniforms:{uTime:{value:0},uPx:{value:PR},uZ0:{value:z0},uRange:{value:range},uScale:{value:scalePx},uBokeh:{value:bokeh?1:0}},
    vertexShader:`
      attribute vec3 aP; attribute float aV,aS,aH; uniform float uTime,uPx,uZ0,uRange,uScale;
      varying vec3 vC; varying float vA;
      void main(){
        float z=mod(aP.z-uZ0+uTime*aV,uRange)+uZ0;
        vec3 p=vec3(aP.x+sin(uTime*.2+aH*6.28)*.7,aP.y+cos(uTime*.17+aH*9.)*.5,z);
        vec4 mv=modelViewMatrix*vec4(p,1.);
        vec3 cyan=vec3(.35,.85,1.),vio=vec3(.75,.5,1.),gold=vec3(1.,.77,.42);
        vC=mix(mix(cyan,vio,step(.5,aH)),gold,step(.86,aH));
        vA=smoothstep(15.,9.,z)*smoothstep(-70.,-45.,z);
        gl_PointSize=aS*uPx*(uScale/-mv.z);
        gl_Position=projectionMatrix*mv;
      }`,
    fragmentShader:`
      uniform float uBokeh; varying vec3 vC; varying float vA;
      void main(){
        float d=length(gl_PointCoord-.5)*2.;
        float a;
        if(uBokeh>.5){ float disk=smoothstep(1.,.9,d); float ring=smoothstep(.55,.92,d)*smoothstep(1.,.93,d); a=disk*(.12+.55*ring)*.55; }
        else { a=smoothstep(1.,0.,d); a*=a; }
        gl_FragColor=vec4(vC*a*vA,1.);
      }`
  },ADD));
  const pts=new THREE.Points(g,m); pts.frustumCulled=false; scene.add(pts); return m;
}
const dustMat =makeDust(TOUCH?700:1500,-70,84,.5,1.5,1.2,3.0,70,95,false);
const bokehMat=makeDust(TOUCH?18:46,-24,38,3,9,.9,2.0,34,260,true);

/* ---------- Alice / Bob: living particle spheres ---------- */
function makeOrb(colOuter,colMid,ringHex){
  const R0=S.R0,N=TOUCH?3400:6500;
  const aDir=new Float32Array(N*3),aAxis=new Float32Array(N*3),aR=new Float32Array(N),aS=new Float32Array(N),aP=new Float32Array(N),aZ=new Float32Array(N),pos=new Float32Array(N*3);
  for(let i=0;i<N;i++){
    let u=Math.random()*2-1,th=Math.random()*6.2832,s=Math.sqrt(1-u*u);
    aDir[i*3]=s*Math.cos(th);aDir[i*3+1]=u;aDir[i*3+2]=s*Math.sin(th);
    u=Math.random()*2-1;th=Math.random()*6.2832;s=Math.sqrt(1-u*u);
    aAxis[i*3]=s*Math.cos(th);aAxis[i*3+1]=u;aAxis[i*3+2]=s*Math.sin(th);
    aR[i]=R0*(.12+.88*Math.pow(Math.random(),.45));
    aS[i]=(.35+Math.random()*.9)*(Math.random()<.5?-1:1)*(1.25-.7*aR[i]/R0);
    aP[i]=Math.random()*6.2832;
    aZ[i]=.6+Math.random()*1.3*Math.random()+(Math.random()<.04?1.6:0);
  }
  const g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.BufferAttribute(pos,3));
  g.setAttribute('aDir',new THREE.BufferAttribute(aDir,3));
  g.setAttribute('aAxis',new THREE.BufferAttribute(aAxis,3));
  g.setAttribute('aR',new THREE.BufferAttribute(aR,1));
  g.setAttribute('aS',new THREE.BufferAttribute(aS,1));
  g.setAttribute('aP',new THREE.BufferAttribute(aP,1));
  g.setAttribute('aZ',new THREE.BufferAttribute(aZ,1));
  const mat=new THREE.ShaderMaterial(Object.assign({
    uniforms:{uTime:{value:0},uPx:{value:PR},uR:{value:R0},uMouse:{value:mouseW},uPulse:{value:0},
              uColA:{value:new THREE.Vector3(colOuter[0],colOuter[1],colOuter[2])},
              uColB:{value:new THREE.Vector3(colMid[0],colMid[1],colMid[2])}},
    vertexShader:`
      attribute vec3 aDir,aAxis; attribute float aR,aS,aP,aZ;
      uniform float uTime,uPx,uR,uPulse; uniform vec3 uMouse,uColA,uColB;
      varying vec3 vCol; varying float vA;
      vec3 rot(vec3 v,vec3 k,float a){ float c=cos(a),s=sin(a); return v*c+cross(k,v)*s+k*dot(k,v)*(1.-c); }
      void main(){
        vec3 d=rot(aDir,aAxis,uTime*aS);
        float breathe=1.+.045*sin(uTime*1.4+aP)+uPulse*.14;
        vec4 wp=modelMatrix*vec4(d*aR*breathe,1.);
        vec3 dm=wp.xyz-uMouse; float dist=length(dm);
        float push=exp(-dist*dist/4.8);
        wp.xyz+=normalize(dm+vec3(1e-4))*push*2.6;
        vec4 mv=viewMatrix*wp;
        float t=aR/uR;
        vCol=mix(vec3(1.,.96,.88)*1.8,mix(uColB,uColA,smoothstep(.3,1.,t)),smoothstep(0.,.5,t));
        vA=(.45+.2*aZ)*(.4+.6*t)+push*.7;
        gl_PointSize=aZ*uPx*(1.+push*1.5)*(44./-mv.z);
        gl_Position=projectionMatrix*mv;
      }`,
    fragmentShader:`
      varying vec3 vCol; varying float vA;
      void main(){ float d=length(gl_PointCoord-.5); float a=smoothstep(.5,0.,d); a=a*a*1.5; gl_FragColor=vec4(vCol*a*vA,1.); }`
  },ADD));
  const pts=new THREE.Points(g,mat); pts.frustumCulled=false;
  const grp=new THREE.Group(); grp.add(pts);
  const core=glow(ringHex,8,.95); grp.add(core);
  const shell=new THREE.Mesh(new THREE.IcosahedronGeometry(R0*1.08,2),
    new THREE.MeshBasicMaterial({color:ringHex,wireframe:true,transparent:true,opacity:.07,blending:THREE.AdditiveBlending,depthWrite:false}));
  grp.add(shell);
  const rings=[],radii=[1.28,1.55,1.85],tilts=[[1.2,.3],[.4,1.1],[-.8,-.5]];
  for(let k=0;k<3;k++){
    const tilt=new THREE.Group(); tilt.rotation.set(tilts[k][0],tilts[k][1],0);
    tilt.add(new THREE.Mesh(new THREE.TorusGeometry(R0*radii[k],.016,8,200),lineMat(ringHex,.5)));
    const holder=new THREE.Group();
    const e=new THREE.Mesh(new THREE.SphereGeometry(.1,12,12),new THREE.MeshBasicMaterial({color:0xffffff}));
    e.position.x=R0*radii[k]; e.add(glow(ringHex,1.3,1)); holder.add(e); tilt.add(holder);
    grp.add(tilt); rings.push({holder:holder,sp:(.55+k*.28)*(k%2?-1:1)});
  }
  world.add(grp);
  return {g:grp,mat:mat,rings:rings,core:core,shell:shell};
}
const A=makeOrb([.20,.72,1.0],[.45,.9,1.0],0x4cc8ff);
const B=makeOrb([.62,.42,1.0],[.85,.62,1.0],0xa98bff);

/* ---------- Eve: red crystal ---------- */
const eve=new THREE.Group(); eve.visible=EVE; world.add(eve);
const eveShards=[];
(function(){
  eve.add(new THREE.Mesh(new THREE.IcosahedronGeometry(1.15,0),new THREE.MeshBasicMaterial({color:0xff3d5a,wireframe:true})));
  eve.add(new THREE.Mesh(new THREE.OctahedronGeometry(.62,0),new THREE.MeshBasicMaterial({color:0xffd0d8})));
  eve.add(new THREE.Mesh(new THREE.IcosahedronGeometry(1.9,1),
    new THREE.MeshBasicMaterial({color:0xff5d73,wireframe:true,transparent:true,opacity:.16,blending:THREE.AdditiveBlending,depthWrite:false})));
  eve.add(glow(0xff2d4d,10,.9));
  for(let i=0;i<16;i++){
    const m=new THREE.Mesh(new THREE.TetrahedronGeometry(.17+Math.random()*.12),new THREE.MeshBasicMaterial({color:0xff7a8c}));
    const u=Math.random()*2-1,th=Math.random()*6.2832,s=Math.sqrt(1-u*u),r=2.3+Math.random()*1.2;
    m.position.set(s*Math.cos(th)*r,u*r,s*Math.sin(th)*r);
    eve.add(m); eveShards.push({m:m,sp:new THREE.Vector3(Math.random()*2-1,Math.random()*2-1,Math.random()*2-1)});
  }
  const ring=new THREE.Mesh(new THREE.TorusGeometry(2.7,.018,8,140),lineMat(0xff5d73,.7)); ring.rotation.x=1.2; eve.add(ring); eve.userData.ring=ring;
})();

/* ---------- beam guide ---------- */
const beamGeo=new THREE.BufferGeometry();
beamGeo.setAttribute('position',new THREE.BufferAttribute(new Float32Array(6),3));
beamGeo.setAttribute('color',new THREE.BufferAttribute(new Float32Array([.3,.85,1,.7,.5,1]),3));
const beam=new THREE.Line(beamGeo,new THREE.LineBasicMaterial({vertexColors:true,transparent:true,opacity:.28,blending:THREE.AdditiveBlending}));
beam.frustumCulled=false; world.add(beam);

/* ---------- photons (driven by REAL simulation data after a run) ---------- */
const M=HAS?D.photons.length:56, K=6, ST=K+1;
const ph=[];
for(let i=0;i<M;i++){
  let ab,bb,err;
  if(HAS){ ab=D.photons[i][0]; bb=D.photons[i][1]; err=D.photons[i][2]; }
  else { ab=Math.random()<.5?1:0; bb=Math.random()<.5?1:0; err=(EVE&&ab===bb&&Math.random()<.25)?1:0; }
  ph.push({ab:ab,bb:bb,err:err,matched:ab===bb,eb:Math.random()<.5?1:0,phase:Math.random()*6.2832,last:0});
}
const pPos=new Float32Array(M*ST*3),pCol=new Float32Array(M*ST*3),pSize=new Float32Array(M*ST),pAl=new Float32Array(M*ST);
const pg=new THREE.BufferGeometry();
pg.setAttribute('position',new THREE.BufferAttribute(pPos,3));
pg.setAttribute('aCol',new THREE.BufferAttribute(pCol,3));
pg.setAttribute('aSize',new THREE.BufferAttribute(pSize,1));
pg.setAttribute('aAl',new THREE.BufferAttribute(pAl,1));
const pMat=new THREE.ShaderMaterial(Object.assign({
  uniforms:{uPx:{value:PR}},
  vertexShader:`attribute vec3 aCol; attribute float aSize,aAl; uniform float uPx; varying vec3 vC; varying float vA;
    void main(){ vC=aCol; vA=aAl; vec4 mv=modelViewMatrix*vec4(position,1.); gl_PointSize=aSize*uPx*(70./-mv.z); gl_Position=projectionMatrix*mv; }`,
  fragmentShader:`varying vec3 vC; varying float vA;
    void main(){ float d=length(gl_PointCoord-.5); float a=smoothstep(.5,0.,d); a=a*a*1.6+smoothstep(.12,0.,d)*.8; gl_FragColor=vec4(vC*a*vA,1.); }`
},ADD));
const photons=new THREE.Points(pg,pMat); photons.frustumCulled=false; world.add(photons);

const CZ=[.35,.88,1.0], CX=[.91,.45,1.0], CR=[1.0,.30,.39], CG=[1.0,.77,.42];
let pulseA=0,pulseB=0,pulseE=0;
const tmp=new THREE.Vector3();

function updatePhotons(t){
  const r=S.R0*S.sc*.92, len=2*(S.L-r), speed=.078;
  const ax=S.axis,p1=S.p1,p2=S.p2;
  for(let i=0;i<M;i++){
    const p=ph[i], base=t*speed+i/M, u0=base-Math.floor(base);
    if(u0<p.last) pulseA=1;
    if(p.last<.96&&u0>=.96) pulseB=1;
    if(EVE&&p.last<.5&&u0>=.5) pulseE=1;
    p.last=u0;
    for(let j=0;j<ST;j++){
      const idx=i*ST+j, u=u0-j*.0105;
      if(u<0){ pAl[idx]=0; continue; }
      const along=-len/2+u*len;
      const post=EVE?smooth(.47,.53,u):0;
      const ang=(p.ab?.7854:0)*(1-post)+(p.eb?.7854:0)*post;
      const amp=.62*(1-.35*post);
      const w=Math.sin(along*2.3+p.phase)*amp;
      let o1=w*Math.cos(ang), o2=w*Math.sin(ang);
      if(!p.matched&&u>.9){ o1-=(u-.9)*12; }
      tmp.set(0,0,0).addScaledVector(ax,along).addScaledVector(p1,o1).addScaledVector(p2,o2);
      pPos[idx*3]=tmp.x; pPos[idx*3+1]=tmp.y; pPos[idx*3+2]=tmp.z;

      let c=p.ab?CX:CZ, r_=c[0], g_=c[1], b_=c[2];
      if(post>0){ const m=.55*post; r_=lerp(r_,CR[0],m); g_=lerp(g_,CR[1],m); b_=lerp(b_,CR[2],m); }
      const head=j===0;
      let size=head?2.6:1.9*(1-j/ST);
      let al=head?1:Math.pow(1-j/ST,1.6)*.8;
      al*=smooth(0,.04,u)*(1-smooth(.97,1,u));
      if(!p.matched){ al*=.4; }
      if(p.matched&&u>.93){
        const k=smooth(.93,1,u);
        r_=lerp(r_,CG[0],k); g_=lerp(g_,CG[1],k); b_=lerp(b_,CG[2],k);
        const boost=1+k*1.6; r_*=boost; g_*=boost; b_*=boost; size*=1+k*.8;
      }
      if(p.err&&u>.8){
        const k=smooth(.8,.9,u);
        r_=lerp(r_,CR[0]*1.4,k); g_=lerp(g_,CR[1],k); b_=lerp(b_,CR[2],k);
        if(u>.95) size*=2.2;
      }
      pCol[idx*3]=r_; pCol[idx*3+1]=g_; pCol[idx*3+2]=b_;
      pSize[idx]=size; pAl[idx]=al;
    }
  }
  pg.attributes.position.needsUpdate=true; pg.attributes.aCol.needsUpdate=true;
  pg.attributes.aSize.needsUpdate=true; pg.attributes.aAl.needsUpdate=true;
}

/* ---------- layout application ---------- */
function applyLayout(){
  computeLayout();
  const a=S.axis, L=S.L;
  A.g.position.copy(a).multiplyScalar(-L); B.g.position.copy(a).multiplyScalar(L);
  A.g.scale.setScalar(S.sc); B.g.scale.setScalar(S.sc); eve.scale.setScalar(S.sc);
  const r=S.R0*S.sc*.92, ba=beamGeo.attributes.position.array;
  ba[0]=-a.x*(L-r); ba[1]=-a.y*(L-r); ba[2]=0; ba[3]=a.x*(L-r); ba[4]=a.y*(L-r); ba[5]=0;
  beamGeo.attributes.position.needsUpdate=true;
  bgA.position.set(A.g.position.x,A.g.position.y+S.yoff,-20); bgB.position.set(B.g.position.x,B.g.position.y+S.yoff,-20);
  bgA.scale.setScalar(48*S.sc+10); bgB.scale.setScalar(48*S.sc+10);
}

/* ---------- post-processing: bloom + chromatic aberration + vignette + grain ---------- */
let composer=null,bloom=null,fin=null;
if(THREE.EffectComposer&&THREE.RenderPass&&THREE.UnrealBloomPass&&THREE.ShaderPass){
  composer=new THREE.EffectComposer(renderer);
  composer.addPass(new THREE.RenderPass(scene,camera));
  bloom=new THREE.UnrealBloomPass(new THREE.Vector2(innerWidth,innerHeight),BLOOM.strength,BLOOM.radius,BLOOM.threshold);
  composer.addPass(bloom);
  fin=new THREE.ShaderPass({
    uniforms:{tDiffuse:{value:null},uTime:{value:0},uAb:{value:.0018}},
    vertexShader:`varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader:`uniform sampler2D tDiffuse; uniform float uTime,uAb; varying vec2 vUv;
      float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
      void main(){
        vec2 d=vUv-.5; float r=dot(d,d); vec2 o=d*r*uAb*9.;
        vec3 c=vec3(texture2D(tDiffuse,vUv+o).r,texture2D(tDiffuse,vUv).g,texture2D(tDiffuse,vUv-o).b);
        c*=1.-r*1.7;
        c+=(h(vUv*vec2(1200.)+uTime)-.5)*.03;
        gl_FragColor=vec4(max(c,0.),1.);
      }`
  });
  composer.addPass(fin);
}

/* ---------- interaction: parallax, drag-to-orbit, particles you can disturb ---------- */
const cam={yaw:0,pitch:0,ty:0,tp:0,mx:0,my:0,tmx:0,tmy:0};
let dragging=false,lx=0,ly=0,inside=false,nx=.5,ny=.5;
const cur=document.getElementById('cur');
addEventListener('pointermove',function(e){
  nx=e.clientX/innerWidth; ny=e.clientY/innerHeight; inside=true;
  cam.tmx=nx*2-1; cam.tmy=ny*2-1;
  if(dragging){ cam.ty=clamp(cam.ty-(e.clientX-lx)*.006,-.9,.9); cam.tp=clamp(cam.tp+(e.clientY-ly)*.004,-.45,.45); lx=e.clientX; ly=e.clientY; }
  if(!TOUCH){ cur.style.opacity=1; cur.style.transform='translate('+e.clientX+'px,'+e.clientY+'px) translate(-50%,-50%) scale('+(dragging?.6:1)+')'; }
});
addEventListener('pointerdown',function(e){ dragging=true; lx=e.clientX; ly=e.clientY; });
addEventListener('pointerup',function(){ dragging=false; });
document.documentElement.addEventListener('mouseleave',function(){ inside=false; dragging=false; cur.style.opacity=0; });

const ray=new THREE.Raycaster(), plane=new THREE.Plane(new THREE.Vector3(0,0,1),0), ndc=new THREE.Vector2(), hit=new THREE.Vector3(), park=new THREE.Vector3(999,999,999);
function updateMouse(){
  if(!inside){ mouseW.lerp(park,.05); return; }
  ndc.set(nx*2-1,-(ny*2-1)); camera.updateMatrixWorld(); ray.setFromCamera(ndc,camera);
  if(ray.ray.intersectPlane(plane,hit)) mouseW.lerp(hit,.3);
}

/* ---------- labels ---------- */
const lA=document.getElementById('la'),lB=document.getElementById('lb'),lE=document.getElementById('le'),v3=new THREE.Vector3();
function place(el,obj,off){
  obj.getWorldPosition(v3); v3.add(off); v3.project(camera);
  el.style.left=((v3.x*.5+.5)*innerWidth)+'px'; el.style.top=((-v3.y*.5+.5)*innerHeight)+'px';
}

/* ---------- resize ---------- */
function onResize(){
  renderer.setSize(innerWidth,innerHeight); camera.aspect=innerWidth/innerHeight; camera.updateProjectionMatrix();
  if(composer) composer.setSize(innerWidth,innerHeight);
  applyLayout();
}
addEventListener('resize',onResize); applyLayout();

/* ---------- main loop ---------- */
const clock=new THREE.Clock(), INTRO_T=3.4;
const offA=new THREE.Vector3(),offB=new THREE.Vector3(),offE=new THREE.Vector3();
(function frame(){
  requestAnimationFrame(frame);
  const t=clock.getElapsedTime();

  /* camera: cinematic fly-in, then parallax + orbit */
  let dist=20, fov=50;
  if(INTRO){ const k=Math.min(1,t/INTRO_T), e=1-Math.pow(1-k,4); dist=lerp(42,20,e); fov=50+(1-e)*22; }
  if(!dragging){ cam.ty*=.985; cam.tp*=.985; }
  cam.yaw+=(cam.ty-cam.yaw)*.07; cam.pitch+=(cam.tp-cam.pitch)*.07;
  cam.mx+=(cam.tmx-cam.mx)*.04; cam.my+=(cam.tmy-cam.my)*.04;
  if(Math.abs(camera.fov-fov)>.01){ camera.fov=fov; camera.updateProjectionMatrix(); }
  const cp=Math.cos(cam.pitch);
  camera.position.set(dist*Math.sin(cam.yaw)*cp+cam.mx*2.4+Math.sin(t*.09)*.9,
                      dist*Math.sin(cam.pitch)+1.3-cam.my*1.3+Math.sin(t*.07)*.3,
                      dist*Math.cos(cam.yaw)*cp);
  camera.lookAt(0,0,0);
  updateMouse();

  /* uniforms */
  A.mat.uniforms.uTime.value=t; B.mat.uniforms.uTime.value=t+7.3;
  dustMat.uniforms.uTime.value=t; bokehMat.uniforms.uTime.value=t;
  updatePhotons(t);
  pulseA*=.93; pulseB*=.93; pulseE*=.92;
  A.mat.uniforms.uPulse.value=pulseA; B.mat.uniforms.uPulse.value=pulseB;
  A.core.material.opacity=.8+pulseA*.2; B.core.material.opacity=.8+pulseB*.2;
  A.core.scale.setScalar(8+pulseA*3.5); B.core.scale.setScalar(8+pulseB*3.5);

  [A,B].forEach(function(o,idx){
    o.rings.forEach(function(r){ r.holder.rotation.z=t*r.sp+idx*2; });
    o.shell.rotation.y=t*.05*(idx?-1:1);
  });
  if(EVE){
    eve.rotation.y=t*.9; eve.rotation.z=t*.4;
    const s=S.sc*(1+pulseE*.5); eve.scale.setScalar(s);
    eveShards.forEach(function(sh){ sh.m.rotation.x+=sh.sp.x*.03; sh.m.rotation.y+=sh.sp.y*.03; sh.m.rotation.z+=sh.sp.z*.03; });
    eve.userData.ring.rotation.z=t*1.2;
  }
  window._stars.rotation.y=t*.002;

  /* labels */
  if(S.vertical){ offA.set(S.R0*S.sc*1.55,0,0); offB.copy(offA); offE.set(S.R0*S.sc*1.1,0,0); }
  else { offA.set(0,-S.R0*S.sc*1.45,0); offB.copy(offA); offE.set(0,-3.0*S.sc,0); }
  place(lA,A.g,offA); place(lB,B.g,offB); if(EVE) place(lE,eve,offE);

  if(composer){ fin.uniforms.uTime.value=t; composer.render(); } else { renderer.render(scene,camera); }
})();
})();
</script>
</body></html>
"""


# ==================================================
# HELPERS
# ==================================================

def section(num: str, title: str, sub: str = ""):
    st.markdown(
        html(
            f'<div class="sec"><span class="sec-num">{num}</span>'
            f'<span class="sec-title">{title}</span><span class="sec-line"></span></div>'
            + (f'<div class="sec-sub">{sub}</div>' if sub else "")
        ),
        unsafe_allow_html=True,
    )


def stat(label, value, sub=""):
    return (
        f'<div class="stat"><div class="stat-l">{label}</div>'
        f'<div class="stat-v">{value}</div><div class="stat-s">{sub}</div></div>'
    )


def gauge_svg(qber, threshold=11.0, scale_max=25.0):
    import math

    L = math.pi * 80
    frac = max(0.0, min(qber / scale_max, 1.0))
    color = "#ff5d73" if qber > threshold else "#5fe1ff"
    th = math.pi * (threshold / scale_max)
    x1, y1 = 100 - 68 * math.cos(th), 100 - 68 * math.sin(th)
    x2, y2 = 100 - 94 * math.cos(th), 100 - 94 * math.sin(th)
    return html(
        f"""
    <svg viewBox="0 0 200 125" class="gauge">
      <path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="#14263d" stroke-width="10" stroke-linecap="round"/>
      <path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="{color}" stroke-width="10" stroke-linecap="round"
            stroke-dasharray="{L * frac:.1f} 400" style="filter:drop-shadow(0 0 8px {color})"/>
      <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#ffc46b" stroke-width="2"/>
      <text x="100" y="92" text-anchor="middle" class="g-val">{qber:.1f}%</text>
      <text x="100" y="110" text-anchor="middle" class="g-lbl">QBER</text>
      <text x="100" y="121" text-anchor="middle" class="g-lbl" style="fill:#ffc46b">THRESHOLD {threshold:.0f}%</text>
    </svg>"""
    )


def key_pairs(a, b, cap=140):
    cells = []
    for x, y in list(zip(a, b))[:cap]:
        bad = " bad" if x != y else ""
        cells.append(f'<div class="pair{bad}"><i class="a b{x}">{x}</i><i class="b b{y}">{y}</i></div>')
    more = len(a) - cap
    foot = f'<div class="key-foot">+ {more} MORE BITS NOT SHOWN</div>' if more > 0 else ""
    return (
        '<div class="keypanel"><div class="key-axis"><span>ALICE</span><span>BOB</span></div>'
        f'<div class="pairs">{"".join(cells)}</div></div>{foot}'
    )


def dist_html(name, seq, color):
    z, o = seq.count(0), seq.count(1)
    tot = max(z + o, 1)
    return (
        f'<div class="dist"><span>{name}</span><div class="dbar"><b style="width:{z / tot * 100:.1f}%;background:{color}"></b></div>'
        f"<span>0 · {z} &nbsp; 1 · {o}</span></div>"
    )


def record_table(res):
    rows = []
    n = len(res["alice_bits"])
    for i in range(n):
        ab, bb = res["alice_bases"][i], res["bob_bases"][i]
        match = ab == bb
        err = match and res["alice_bits"][i] != res["bob_bits"][i]
        rows.append(
            f'<tr class="{"err" if err else ""}"><td>{i + 1}</td><td>{res["alice_bits"][i]}</td>'
            f'<td>{"X" if ab else "Z"}</td><td>{"X" if bb else "Z"}</td><td>{res["bob_bits"][i]}</td>'
            f'<td class="{"yes" if match else "no"}">{"Yes" if match else "No"}</td>'
            f'<td>{"ERROR" if err else "-"}</td></tr>'
        )
    head = "<tr><th>#</th><th>ALICE BIT</th><th>ALICE BASIS</th><th>BOB BASIS</th><th>BOB BIT</th><th>BASIS MATCH</th><th>KEY ERROR</th></tr>"
    return f'<div class="rec"><table>{head}{"".join(rows)}</table></div>'



def build_cryptographic_pipeline(res):
    """
    Run the educational post-processing pipeline on the unsampled sifted key:
    Hamming reconciliation -> Toeplitz privacy amplification -> key verification.
    """
    if not res.get("key_accepted", False):
        return {
            "status": "aborted",
            "reason": "The disclosed sample did not pass the illustrative QBER threshold.",
        }

    alice_key = list(res.get("remaining_alice", []))
    bob_key = list(res.get("remaining_bob", []))

    if not alice_key or len(alice_key) != len(bob_key):
        return {
            "status": "insufficient",
            "reason": "There are not enough matching-length candidate key bits to continue.",
        }

    # 1. Reconcile Alice's and Bob's candidate keys.
    reconciliation = reconcile_keys(alice_key, bob_key)
    if not reconciliation["keys_match"]:
        return {
            "status": "reconciliation_failed",
            "reconciliation": reconciliation,
            "reason": (
                "The educational Hamming (7,4) step could not reconcile the keys. "
                "The pipeline stops rather than using mismatched keys."
            ),
        }

    # 2. Choose a short demonstration output length. This estimate is not a
    # formal finite-key security bound; the UI labels it accordingly.
    output_length = estimate_output_length(
        input_length=len(alice_key),
        disclosed_bits=reconciliation["disclosed_parity_bits"],
        security_margin_bits=16,
    )
    if output_length < 1:
        return {
            "status": "insufficient",
            "reconciliation": reconciliation,
            "reason": (
                "The candidate key is too short for this demonstration's "
                "illustrative leakage and margin deductions."
            ),
        }

    # Alice chooses one public random Toeplitz seed and Bob uses the same seed.
    alice_hash = toeplitz_hash(alice_key, output_length=output_length)
    public_seed = alice_hash["seed_bits"]
    bob_hash = toeplitz_hash(
        reconciliation["corrected_bob_key"],
        output_length=output_length,
        seed=public_seed,
    )

    # 3. Compare verification tags for the resulting demonstration keys.
    verification = verify_final_keys(
        alice_hash["output_bits"],
        bob_hash["output_bits"],
    )

    return {
        "status": "complete" if verification["keys_match"] else "verification_failed",
        "reconciliation": reconciliation,
        "output_length": output_length,
        "alice_final_key": alice_hash["output_bits"],
        "bob_final_key": bob_hash["output_bits"],
        "toeplitz_seed": public_seed,
        "verification": verification,
        "reason": "",
    }


def get_cryptographic_pipeline(res):
    """Keep one generated Toeplitz seed and result per transmission."""
    launch_id = ss.get("launch_id", 0)
    if ss.get("crypto_pipeline_launch") != launch_id:
        ss["crypto_pipeline"] = build_cryptographic_pipeline(res)
        ss["crypto_pipeline_launch"] = launch_id
    return ss["crypto_pipeline"]



def create_experiment_pdf(res, pipeline, analytics_summary):
    """Build a downloadable PDF report for the current simulation run."""
    from io import BytesIO
    from datetime import datetime
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
        PageBreak, KeepTogether
    )
    from reportlab.graphics.shapes import Drawing, String
    from reportlab.graphics.charts.barcharts import HorizontalBarChart

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=18*mm, leftMargin=18*mm,
        topMargin=18*mm, bottomMargin=18*mm,
        title="BB84 Quantum Key Distribution Experiment Report",
        author="BEYOND THE CLASSICAL"
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="ReportTitle", parent=styles["Title"], fontName="Helvetica-Bold",
        fontSize=20, leading=25, alignment=TA_CENTER, textColor=colors.HexColor("#12304a"),
        spaceAfter=5*mm
    ))
    styles.add(ParagraphStyle(
        name="SectionHeading", parent=styles["Heading2"],
        textColor=colors.HexColor("#12617b"), spaceBefore=5*mm, spaceAfter=2*mm
    ))
    styles.add(ParagraphStyle(
        name="SmallNote", parent=styles["BodyText"], fontSize=8, leading=11,
        textColor=colors.HexColor("#4b5563")
    ))

    sent = len(res.get("alice_bits", []))
    sifted = int(res.get("sifted_length", 0))
    sample_size = int(res.get("sample_size", 0))
    sample_errors = int(res.get("sample_errors", res.get("errors", 0)))
    qber = float(res.get("sample_qber", res.get("qber", 0.0)))
    threshold = float(res.get("threshold", 11.0))
    eve_on = bool(ss.get("last_eve", False))
    candidate_len = len(res.get("remaining_alice", []))
    final_len = int(pipeline.get("output_length", 0)) if pipeline.get("status") == "complete" else 0
    rec = pipeline.get("reconciliation", {})
    verified = (
        pipeline.get("status") == "complete"
        and pipeline.get("verification", {}).get("keys_match", False)
    )

    story = [
        Paragraph("BEYOND THE CLASSICAL", styles["ReportTitle"]),
        Paragraph("BB84 QUANTUM KEY DISTRIBUTION", styles["Heading2"]),
        Paragraph("Experiment Report", styles["Heading1"]),
        Paragraph(
            f"Generated: {datetime.now().strftime('%d %B %Y, %H:%M:%S')}",
            styles["SmallNote"]
        ),
        Spacer(1, 4*mm),
        Paragraph("1. Experiment configuration", styles["SectionHeading"]),
    ]

    config_rows = [
        ["Parameter", "Recorded value"],
        ["Qubits transmitted", str(sent)],
        ["Eavesdropper (Eve)", "Enabled" if eve_on else "Disabled"],
        ["Illustrative QBER threshold", f"{threshold:.2f}%"],
        ["Disclosed sample size", str(sample_size)],
    ]
    config_table = Table(config_rows, colWidths=[75*mm, 85*mm])
    config_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#12304a")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("GRID", (0,0), (-1,-1), .4, colors.HexColor("#cbd5e1")),
        ("BACKGROUND", (0,1), (-1,-1), colors.HexColor("#f3f7fa")),
        ("PADDING", (0,0), (-1,-1), 7),
    ]))
    story += [config_table, Paragraph("2. Transmission results", styles["SectionHeading"])]

    result_rows = [
        ["Metric", "Result"],
        ["Sifted key length", str(sifted)],
        ["Sample errors", str(sample_errors)],
        ["Sample QBER", f"{qber:.2f}%"],
        ["Sample threshold decision", "Above threshold" if qber > threshold else "At or below threshold"],
        ["Candidate key length", str(candidate_len)],
        ["Cryptographic pipeline status", str(pipeline.get("status", "unknown")).replace("_", " ").title()],
    ]
    result_table = Table(result_rows, colWidths=[75*mm, 85*mm])
    result_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#12304a")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("GRID", (0,0), (-1,-1), .4, colors.HexColor("#cbd5e1")),
        ("BACKGROUND", (0,1), (-1,-1), colors.HexColor("#f3f7fa")),
        ("PADDING", (0,0), (-1,-1), 7),
    ]))
    story += [result_table, Paragraph("3. Key processing lifecycle", styles["SectionHeading"])]

    lifecycle_rows = [
        ["Stage", "Result"],
        ["Basis sifting", f"{sifted} sifted bits from {sent} transmitted qubits"],
    ]
    if rec:
        lifecycle_rows.append([
            "Error reconciliation",
            f"{rec.get('errors_corrected', 0)} corrected; "
            f"{rec.get('remaining_errors', 0)} remaining; "
            f"{rec.get('disclosed_parity_bits', 0)} parity bits disclosed"
        ])
    else:
        lifecycle_rows.append(["Error reconciliation", "Not completed"])
    lifecycle_rows.append([
        "Privacy amplification",
        f"Toeplitz hashing; {final_len} output bits" if final_len else "Not completed"
    ])
    lifecycle_rows.append([
        "Final key verification",
        "Alice and Bob's demonstration keys match" if verified else "Not verified"
    ])
    lifecycle_table = Table(lifecycle_rows, colWidths=[48*mm, 112*mm])
    lifecycle_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#12304a")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("GRID", (0,0), (-1,-1), .4, colors.HexColor("#cbd5e1")),
        ("BACKGROUND", (0,1), (-1,-1), colors.HexColor("#f3f7fa")),
        ("PADDING", (0,0), (-1,-1), 7),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
    ]))
    story += [lifecycle_table, Paragraph("4. Key length comparison", styles["SectionHeading"])]

    chart_data = [
        [float(sifted), float(candidate_len), float(final_len)]
    ]
    drawing = Drawing(460, 125)
    chart = HorizontalBarChart()
    chart.x = 105
    chart.y = 18
    chart.height = 88
    chart.width = 320
    chart.data = chart_data
    chart.categoryAxis.categoryNames = ["Sifted", "Candidate", "Final demo"]
    chart.categoryAxis.labels.fontSize = 8
    chart.valueAxis.labels.fontSize = 8
    chart.valueAxis.valueMin = 0
    chart.valueAxis.valueMax = max(10, sifted * 1.15)
    chart.valueAxis.valueStep = max(1, int(max(10, sifted * 1.15) / 5))
    chart.bars[0].fillColor = colors.HexColor("#1686a8")
    drawing.add(chart)
    story += [drawing, Paragraph(
        "The final demonstration key length is zero when the pipeline is blocked. "
        "These lengths are protocol outputs, not certified secure-key lengths.",
        styles["SmallNote"]
    )]

    story += [
        Paragraph("5. Interpretation", styles["SectionHeading"]),
        Paragraph(
            (
                "Eve was enabled during this run. " if eve_on else
                "Eve was disabled during this run. "
            )
            + (
                "The disclosed sample QBER was above the illustrative threshold, "
                "so the app rejected the run before post-processing."
                if qber > threshold else
                "The disclosed sample QBER was at or below the illustrative threshold. "
                "Passing this sample test does not prove that the channel is free of eavesdropping."
            ),
            styles["BodyText"]
        ),
        Paragraph("6. Security limitations", styles["SectionHeading"]),
        Paragraph(
            "This is an educational BB84 simulator, not a production QKD system. "
            "The sample QBER threshold and output-length deduction are illustrative. "
            "The Hamming (7,4) reconciliation step is a simplified teaching example. "
            "A real implementation requires a defensible finite-key security analysis, "
            "accounting for all information disclosed during reconciliation, privacy "
            "amplification with an appropriately justified output length, and an "
            "authenticated classical channel. The SHA-256 comparison shown by the app "
            "does not itself authenticate that channel or prove unconditional security.",
            styles["SmallNote"]
        ),
        Spacer(1, 4*mm),
        Paragraph(
            "Report generated by BEYOND THE CLASSICAL · BB84 Quantum Key Distribution Simulator",
            styles["SmallNote"]
        ),
    ]

    doc.build(story)
    return buffer.getvalue()


def launch():
    n, eve = ss["bits"], ss["eve"]
    ss["bb84_results"] = run_bb84(n=n, eve_enabled=eve)
    ss["last_eve"] = eve
    ss["launch_id"] = ss.get("launch_id", 0) + 1


def scene_payload():
    res = ss.get("bb84_results")
    eve = bool(ss.get("eve", False))
    photons, summary = [], None
    if res and ss.get("last_eve") == eve:
        n = len(res["alice_bits"])
        for i in range(min(64, n)):
            ab = int(bool(res["alice_bases"][i]))
            bb = int(bool(res["bob_bases"][i]))
            err = int(ab == bb and res["alice_bits"][i] != res["bob_bits"][i])
            photons.append([ab, bb, err])
        summary = {
            "n": n,
            "sifted": int(res["sifted_length"]),
            "errors": int(res["errors"]),
            "qber": round(float(res["qber"]), 2),
        }
    return {"eve": eve, "photons": photons, "summary": summary, "launch": ss.get("launch_id", 0)}


# ==================================================
# 00 / HERO (the 3D quantum channel)
# ==================================================

components.html(
    SCENE_HTML.replace("__DATA__", json.dumps(scene_payload())),
    height=740,
    scrolling=False,
)


# ==================================================
# 01 / CONTROL
# ==================================================

section("01", "TRANSMISSION CONTROL", "Pick the size, decide whether Eve is listening, and launch.")

c1, c2, c3 = st.columns([1.6, 1.2, 1.4], gap="large")
with c1:
    st.slider("TRANSMISSION SIZE", min_value=20, max_value=500, step=20, key="bits")
with c2:
    st.toggle("ACTIVATE EAVESDROPPER (EVE)", key="eve")
    st.caption("Eve intercepts and resends every qubit.")
with c3:
    st.write("")
    st.button("INITIALIZE QUANTUM TRANSMISSION", use_container_width=True, on_click=launch)


# ==================================================
# 02 / TELEMETRY  &  03 / THE KEY
# ==================================================

res = ss.get("bb84_results")

if res:
    qber = res["qber"]
    threshold = float(res.get("threshold", 11.0))
    last_eve = ss.get("last_eve", False)

    section("02", "TELEMETRY", "Readout of the transmission you just ran.")

    left, right = st.columns([1, 1.7], gap="large")

    with left:
        st.markdown(f'<div class="panel">{gauge_svg(qber, threshold=threshold)}</div>', unsafe_allow_html=True)

    with right:
        st.markdown(
            html(
                '<div class="grid3">'
                + stat("QUBITS SENT", len(res["alice_bits"]), "Alice → Bob")
                + stat("SIFTED KEY", res["sifted_length"], "Matching bases")
                + stat("SAMPLE ERRORS", res["errors"], "In disclosed sample")
                + "</div>"
            ),
            unsafe_allow_html=True,
        )
        if last_eve and qber > threshold:
            st.markdown(
                '<div class="verdict v-bad">⚠ <b>POSSIBLE EAVESDROPPING DETECTED.</b> '
                "The error rate is above the illustrative threshold.</div>",
                unsafe_allow_html=True,
            )
        elif last_eve:
            st.markdown(
                '<div class="verdict v-warn">◈ <b>EVE WAS ACTIVE, BUT THIS SAMPLE STAYED UNDER THE THRESHOLD.</b> '
                "That does not prove the channel is secure. Small samples are noisy.</div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="verdict v-good">✓ <b>IDEAL CHANNEL, NO EAVESDROPPER.</b> '
                "No errors were observed in this ideal simulation.</div>",
                unsafe_allow_html=True,
            )
        st.caption(
            "Sample QBER = disclosed sample errors ÷ disclosed sample bits. "
            "Full intercept-resend produces about 25% QBER on average; small samples can vary."
        )

    section("03", "THE KEY", "Each column is one sifted bit: Alice on top, Bob below. Red means they disagree.")
    st.markdown(
        '<div class="panel">'
        + key_pairs(res["sifted_alice"], res["sifted_bob"])
        + dist_html("ALICE", res["sifted_alice"], "#4cc8ff")
        + dist_html("BOB", res["sifted_bob"], "#a98bff")
        + "</div>",
        unsafe_allow_html=True,
    )

    st.write("")
    with st.expander("FULL TRANSMISSION RECORD"):
        st.markdown(record_table(res), unsafe_allow_html=True)
        n = len(res["alice_bits"])
        table = pd.DataFrame(
            {
                "Alice Bit": res["alice_bits"],
                "Alice Basis": ["X" if x else "Z" for x in res["alice_bases"]],
                "Bob Basis": ["X" if x else "Z" for x in res["bob_bases"]],
                "Bob Bit": res["bob_bits"],
                "Basis Match": ["Yes" if res["alice_bases"][i] == res["bob_bases"][i] else "No" for i in range(n)],
                "Key Error": [
                    "Yes"
                    if (res["alice_bases"][i] == res["bob_bases"][i] and res["alice_bits"][i] != res["bob_bits"][i])
                    else "No"
                    for i in range(n)
                ],
            }
        )
        st.write("")
        st.download_button(
            "DOWNLOAD TRANSMISSION REPORT",
            data=table.to_csv(index=False).encode("utf-8"),
            file_name="bb84_transmission_report.csv",
            mime="text/csv",
        )

    section("04", "SECURITY ANALYSIS", "Inspect the sampled quantum channel.")

    render_security_centre(
        res,
        eve_active=ss.get("last_eve", False)
    )

    section("05", "CRYPTOGRAPHIC KEY PIPELINE", "Reconcile the candidate keys, compress them, and verify that Alice and Bob agree.")

    pipeline = get_cryptographic_pipeline(res)
    if pipeline["status"] == "complete":
        rec = pipeline["reconciliation"]
        verification = pipeline["verification"]

        st.markdown(
            html(
                '<div class="grid3">'
                + stat("ERRORS CORRECTED", rec["errors_corrected"], "Hamming (7,4) demonstration")
                + stat("PARITY BITS DISCLOSED", rec["disclosed_parity_bits"], "Information leakage to account for")
                + stat("FINAL KEY BITS", pipeline["output_length"], "After Toeplitz hashing")
                + "</div>"
            ),
            unsafe_allow_html=True,
        )

        if verification["keys_match"]:
            st.markdown(
                '<div class="verdict v-good">✓ <b>FINAL KEY VERIFIED.</b> '
                "Alice and Bob produced matching demonstration keys.</div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="verdict v-bad">⚠ <b>FINAL KEY MISMATCH.</b> '
                "Do not use this key.</div>",
                unsafe_allow_html=True,
            )

        with st.expander("CRYPTOGRAPHIC PIPELINE DETAILS"):
            st.write("**1 · Error reconciliation**")
            st.write(f"Candidate key length: {len(rec['alice_key'])} bits")
            st.write(f"Corrected errors: {rec['errors_corrected']}")
            st.write(f"Remaining errors: {rec['remaining_errors']}")
            st.write(f"Reconciled keys match: {'Yes' if rec['keys_match'] else 'No'}")

            st.write("**2 · Privacy amplification**")
            st.write("Algorithm: Toeplitz universal hashing over GF(2)")
            st.write(f"Input bits: {len(rec['alice_key'])}")
            st.write(f"Output bits: {pipeline['output_length']}")
            st.write("The Toeplitz seed is public and is shared by Alice and Bob.")

            st.write("**3 · Final key verification**")
            st.code(f"Alice tag: {verification['alice_tag']}\\nBob tag:   {verification['bob_tag']}")
            st.write(f"Result: {verification['status']}")

            st.warning(
                "Educational simulation only. The output-length deduction is illustrative, "
                "not a finite-key security proof. Hamming (7,4) is not production QKD "
                "reconciliation, and this app does not authenticate the classical channel."
            )

            st.write("**Demo final key (not a real secret key):**")
            st.code(bits_to_string(pipeline["alice_final_key"]))
    else:
        st.markdown(
            '<div class="verdict v-warn"><b>CRYPTOGRAPHIC PIPELINE NOT COMPLETED.</b> '
            + pipeline.get("reason", "The pipeline could not safely continue.")
            + '</div>',
            unsafe_allow_html=True,
        )
        if "reconciliation" in pipeline:
            rec = pipeline["reconciliation"]
            st.caption(
                f"Hamming reconciliation: {rec['errors_corrected']} corrections; "
                f"{rec['remaining_errors']} errors remain; "
                f"{rec['disclosed_parity_bits']} parity bits disclosed."
            )
        st.caption(
            "Try a larger transmission. A short candidate key may not leave enough "
            "bits after the illustrative leakage and margin deductions."
        )

    # Visual summary of how the candidate key moves through the protocol.
    section("06", "KEY LIFECYCLE", "Follow the key from basis sifting to final verification.")
    rec_data = pipeline.get("reconciliation", {})
    sifted_count = int(res.get("sifted_length", 0))
    reconciled_count = (
        len(rec_data.get("alice_key", []))
        if rec_data and rec_data.get("keys_match", False)
        else 0
    )
    privacy_count = int(pipeline.get("output_length", 0))
    final_verified = (
        pipeline.get("status") == "complete"
        and pipeline.get("verification", {}).get("keys_match", False)
    )

    lifecycle_cols = st.columns(4, gap="small")
    lifecycle = [
        ("01 · SIFTING", sifted_count, "Matching measurement bases", True),
        ("02 · RECONCILIATION", reconciled_count, "After error correction", bool(rec_data.get("keys_match", False))),
        ("03 · PRIVACY AMPLIFICATION", privacy_count, "Toeplitz hash output", pipeline.get("status") == "complete"),
        ("04 · VERIFICATION", "MATCH" if final_verified else "—", "Alice and Bob agree" if final_verified else "Not verified", final_verified),
    ]
    for col, (label, value, description, completed) in zip(lifecycle_cols, lifecycle):
        with col:
            st.markdown(
                f"""
                <div class="stat" style="min-height:142px;">
                  <div class="stat-l">{label}</div>
                  <div class="stat-v" style="font-size:27px;">{value}</div>
                  <div class="stat-s">{description}</div>
                  <div style="margin-top:12px;font-family:'DM Mono',monospace;font-size:9px;letter-spacing:2px;color:{'#5ff0c4' if completed else '#8aa3c2'};">
                    {'COMPLETED' if completed else 'PENDING / BLOCKED'}
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.caption(
        "The lifecycle displays protocol-stage lengths, not a proof of secrecy. "
        "A production BB84 system requires finite-key security analysis and an authenticated classical channel."
    )

    # Per-transmission analytics. This reports only measurements from this run;
    # it does not invent a multi-run history.
    section("07", "TRANSMISSION ANALYTICS", "A quantitative summary of the current BB84 experiment.")

    sent_count = len(res.get("alice_bits", []))
    sifted_count = int(res.get("sifted_length", 0))
    sample_size = int(res.get("sample_size", 0))
    sample_errors = int(res.get("sample_errors", res.get("errors", 0)))
    qber_value = float(res.get("sample_qber", res.get("qber", 0.0)))
    sift_rate = (sifted_count / sent_count * 100.0) if sent_count else 0.0
    sample_error_rate = (sample_errors / sample_size * 100.0) if sample_size else 0.0
    final_bits = int(pipeline.get("output_length", 0)) if pipeline.get("status") == "complete" else 0
    candidate_bits = len(res.get("remaining_alice", []))

    metric_cols = st.columns(4, gap="small")
    analytics_metrics = [
        ("SIFTING EFFICIENCY", f"{sift_rate:.1f}%", "Sifted bits / qubits sent"),
        ("SAMPLE ERROR RATE", f"{sample_error_rate:.1f}%", f"{sample_errors} errors / {sample_size} sampled"),
        ("CANDIDATE KEY", candidate_bits, "Bits after sample disclosure"),
        ("FINAL DEMO KEY", final_bits, "Bits after privacy amplification" if final_bits else "Pipeline did not complete"),
    ]
    for col, (label, value, description) in zip(metric_cols, analytics_metrics):
        with col:
            st.markdown(
                f'<div class="stat"><div class="stat-l">{label}</div>'
                f'<div class="stat-v" style="font-size:30px;">{value}</div>'
                f'<div class="stat-s">{description}</div></div>',
                unsafe_allow_html=True,
            )

    chart_left, chart_right = st.columns(2, gap="large")
    with chart_left:
        st.markdown("**KEY LENGTH BY PROTOCOL STAGE**")
        stage_data = {
            "Stage": ["Sifted", "Candidate", "Final demo"],
            "Bits": [sifted_count, candidate_bits, final_bits],
        }
        st.bar_chart(pd.DataFrame(stage_data).set_index("Stage"), height=250)
        st.caption(
            "The final demo key is zero when the pipeline is blocked. "
            "The displayed length is not a certified secure-key length."
        )

    with chart_right:
        st.markdown("**BIT DISTRIBUTION IN SIFTED KEY**")
        sifted_alice = list(res.get("sifted_alice", []))
        zero_count = sifted_alice.count(0)
        one_count = sifted_alice.count(1)
        bit_data = pd.DataFrame(
            {"Bit": ["0", "1"], "Count": [zero_count, one_count]}
        ).set_index("Bit")
        st.bar_chart(bit_data, height=250)
        st.caption("Counts are calculated from Alice's sifted key for this run.")

    analytics_summary = pd.DataFrame(
        [
            {"Metric": "Qubits transmitted", "Value": sent_count},
            {"Metric": "Sifted key bits", "Value": sifted_count},
            {"Metric": "Disclosed sample size", "Value": sample_size},
            {"Metric": "Errors in disclosed sample", "Value": sample_errors},
            {"Metric": "Sample QBER (%)", "Value": round(qber_value, 3)},
            {"Metric": "Sifting efficiency (%)", "Value": round(sift_rate, 3)},
            {"Metric": "Candidate key bits", "Value": candidate_bits},
            {"Metric": "Final demonstration key bits", "Value": final_bits},
            {"Metric": "Eavesdropper enabled", "Value": "Yes" if ss.get("last_eve", False) else "No"},
            {"Metric": "Pipeline status", "Value": pipeline.get("status", "unknown")},
        ]
    )
    with st.expander("VIEW EXPERIMENT DATA TABLE"):
        st.dataframe(analytics_summary, use_container_width=True, hide_index=True)

    st.download_button(
        "DOWNLOAD EXPERIMENT DATA (CSV)",
        data=analytics_summary.to_csv(index=False).encode("utf-8"),
        file_name="bb84_experiment_analytics.csv",
        mime="text/csv",
        use_container_width=True,
    )
    try:
        pdf_report = create_experiment_pdf(res, pipeline, analytics_summary)
        st.download_button(
            "DOWNLOAD EXPERIMENT REPORT (PDF)",
            data=pdf_report,
            file_name="bb84_experiment_report.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
    except ImportError:
        st.warning(
            "PDF export needs ReportLab. Install it in your project environment with: "
            "pip install reportlab"
        )
    st.caption(
        "Analytics describe this single simulation run. No historical trend is inferred. "
        "This educational simulator does not establish unconditional security."
    )
else:
    st.markdown(
        html(
            """
        <div class="panel" style="margin-top:34px;text-align:center;padding:46px 20px">
          <div class="mono-cyan">AWAITING TRANSMISSION</div>
          <h3 style="font-weight:300;letter-spacing:6px;margin-top:14px">Quantum channel standing by.</h3>
          <p class="muted">Launch a transmission and the photons above will carry your real simulation data.</p>
        </div>"""
        ),
        unsafe_allow_html=True,
    )

st.markdown(
    html(
        """
    <div style="text-align:center;padding:50px 5px 10px;">
      <div class="mono-cyan">BEYOND THE CLASSICAL</div>
      <p style="color:#5b708c;font-size:11px;letter-spacing:3px;margin-top:10px">
      BB84 QUANTUM KEY DISTRIBUTION SIMULATOR · PYTHON · QISKIT · STREAMLIT</p>
    </div>"""
    ),
    unsafe_allow_html=True,
)

render_observatory()