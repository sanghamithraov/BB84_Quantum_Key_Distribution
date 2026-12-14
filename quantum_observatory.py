import random
import streamlit as st
import streamlit.components.v1 as components


STATES = {
    "|0⟩": {
        "description": "Zero state — vertical upward direction (+Z).",
        "vector": (0, 0, 1),
        "basis": "Z",
        "bit": 0,
    },
    "|1⟩": {
        "description": "One state — vertical downward direction (−Z).",
        "vector": (0, 0, -1),
        "basis": "Z",
        "bit": 1,
    },
    "|+⟩": {
        "description": "Plus state — positive X direction.",
        "vector": (1, 0, 0),
        "basis": "X",
        "bit": 0,
    },
    "|−⟩": {
        "description": "Minus state — negative X direction.",
        "vector": (-1, 0, 0),
        "basis": "X",
        "bit": 1,
    },
}


def render_bloch_sphere(state_name):
    x, y, z = STATES[state_name]["vector"]

    # Real 3D Bloch sphere: revolves on its own, drag to rotate by hand.
    scene = """
<!DOCTYPE html><html><head><meta charset="utf-8">
<style>
html,body{margin:0;height:100%;overflow:hidden;background:radial-gradient(ellipse at 50% 40%,#0b1c36 0%,#01020a 78%);border-radius:16px}
canvas{display:block;cursor:grab}
canvas:active{cursor:grabbing}
.hint{position:absolute;right:12px;bottom:8px;font:9px monospace;letter-spacing:2px;color:#4d6584}
</style></head><body>
<canvas id="c"></canvas>
<div class="hint">DRAG TO ROTATE</div>
<script>
(function(){
  var VX=__X__, VY=__Y__, VZ=__Z__, NAME="__NAME__";
  var cv=document.getElementById('c'), ctx=cv.getContext('2d');
  var W,H,DPR,R,cx,cy;
  function resize(){
    DPR=Math.min(window.devicePixelRatio||1,2); W=innerWidth; H=innerHeight;
    cv.width=W*DPR; cv.height=H*DPR; cv.style.width=W+'px'; cv.style.height=H+'px';
    ctx.setTransform(DPR,0,0,DPR,0,0);
    cx=W/2; cy=H/2+4; R=Math.min(W*0.30,H*0.34);
  }
  window.addEventListener('resize',resize); resize();

  var yaw=0.6, pitch=0.38, PITCH0=0.38, dragging=false, lx=0, ly=0, resumeAt=0;
  cv.addEventListener('pointerdown',function(e){dragging=true;lx=e.clientX;ly=e.clientY;});
  window.addEventListener('pointerup',function(){ if(dragging){dragging=false;resumeAt=performance.now()+1500;} });
  window.addEventListener('pointermove',function(e){
    if(!dragging) return;
    yaw-=(e.clientX-lx)*0.01; pitch=Math.max(-0.3,Math.min(1.15,pitch+(e.clientY-ly)*0.006));
    lx=e.clientX; ly=e.clientY;
  });

  function proj(x,y,z){
    var ca=Math.cos(yaw),sa=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch);
    var x1=x*ca-y*sa, y1=x*sa+y*ca;
    var y2=y1*cp-z*sp, z2=y1*sp+z*cp;
    var f=1/(1+y2*0.10);
    return {x:cx+R*x1*f, y:cy-R*z2*f, d:y2, f:f};
  }
  function near(d){ return Math.max(0,Math.min(1,(1-d)/2)); }

  // geometry
  var circles=[], i, j;
  function circle(fn){ var pts=[]; for(var k=0;k<=72;k++){ var t=k/72*Math.PI*2; pts.push(fn(t)); } return pts; }
  for(var lat=-60;lat<=60;lat+=30){
    (function(l){ var a=l*Math.PI/180; circles.push({pts:circle(function(t){return [Math.cos(a)*Math.cos(t),Math.cos(a)*Math.sin(t),Math.sin(a)];}),col:l===0?'181,138,255':'95,225,255',w:l===0?1.6:1,a0:l===0?.12:.05,a1:l===0?.55:.3});})(lat);
  }
  for(var lon=0;lon<180;lon+=30){
    (function(l){ var a=l*Math.PI/180; var isBB=(l===0); // lon 0 = the X-Z plane
      circles.push({pts:circle(function(t){return [Math.cos(t)*Math.cos(a),Math.cos(t)*Math.sin(a),Math.sin(t)];}),col:isBB?'255,196,107':'95,225,255',w:isBB?2.4:1,a0:isBB?.22:.05,a1:isBB?.95:.3});})(lon);
  }
  var dots=[], N=820, ga=Math.PI*(3-Math.sqrt(5));
  for(i=0;i<N;i++){ var yy=1-2*(i+.5)/N, rr=Math.sqrt(1-yy*yy), th=i*ga; dots.push([Math.cos(th)*rr,Math.sin(th)*rr,yy]); }
  var stars=[]; for(i=0;i<70;i++) stars.push([Math.random(),Math.random(),Math.random()*6.28,.4+Math.random()*1.1]);

  var axes=[
    {v:[1,0,0],  col:'95,225,255', lab:'+X |+⟩'},
    {v:[-1,0,0], col:'95,225,255', lab:'−X |−⟩'},
    {v:[0,0,1],  col:'255,196,107',lab:'+Z |0⟩'},
    {v:[0,0,-1], col:'255,196,107',lab:'−Z |1⟩'},
    {v:[0,1,0],  col:'181,138,255',lab:'+Y', dim:true},
    {v:[0,-1,0], col:'181,138,255',lab:'−Y', dim:true}
  ];

  var last=performance.now(), T=0;
  function frame(now){
    requestAnimationFrame(frame);
    var dt=Math.min((now-last)/1000,.05); last=now; T+=dt;
    if(!dragging && now>resumeAt){ yaw+=dt*0.5; pitch+=(PITCH0-pitch)*dt*1.2; }

    ctx.clearRect(0,0,W,H);
    // twinkling stars
    for(i=0;i<stars.length;i++){ var s=stars[i]; ctx.fillStyle='rgba(200,225,255,'+(.15+.35*Math.abs(Math.sin(T*.8+s[2])))+')'; ctx.fillRect(s[0]*W,s[1]*H,s[3],s[3]); }

    var back=[], front=[];
    function add(d,fn){ (d>0?back:front).push({d:d,fn:fn}); }

    // grid lines
    for(i=0;i<circles.length;i++){ (function(c){
      var P=c.pts.map(function(p){return proj(p[0],p[1],p[2]);});
      for(var k=0;k<P.length-1;k++){ (function(a,b){
        var d=(a.d+b.d)/2, n=near(d);
        add(d,function(){ ctx.strokeStyle='rgba('+c.col+','+(c.a0+(c.a1-c.a0)*n)+')'; ctx.lineWidth=c.w; ctx.beginPath(); ctx.moveTo(a.x,a.y); ctx.lineTo(b.x,b.y); ctx.stroke(); });
      })(P[k],P[k+1]); }
    })(circles[i]); }

    // particles on the surface
    for(i=0;i<dots.length;i++){ (function(p){
      var q=proj(p[0],p[1],p[2]), n=near(q.d);
      add(q.d,function(){ ctx.fillStyle='rgba(130,225,255,'+(.06+.75*n*n)+')'; var sz=.7+1.7*n*q.f; ctx.fillRect(q.x-sz/2,q.y-sz/2,sz,sz); });
    })(dots[i]); }

    // axes
    var o=proj(0,0,0);
    for(i=0;i<axes.length;i++){ (function(ax){
      var e=proj(ax.v[0]*1.22,ax.v[1]*1.22,ax.v[2]*1.22), n=near(e.d);
      add(e.d*.5,function(){ ctx.strokeStyle='rgba('+ax.col+','+((ax.dim?.18:.35)+(ax.dim?.25:.5)*n)+')'; ctx.lineWidth=ax.dim?1:1.6; ctx.beginPath(); ctx.moveTo(o.x,o.y); ctx.lineTo(e.x,e.y); ctx.stroke(); });
    })(axes[i]); }

    // state vector (arrow + glow + pulsing tip)
    var tip=proj(VX,VY,VZ);
    add(tip.d*.6,function(){
      ctx.save();
      ctx.shadowColor='rgba(255,255,255,.9)'; ctx.shadowBlur=16;
      ctx.strokeStyle='#ffffff'; ctx.lineWidth=4; ctx.lineCap='round';
      ctx.beginPath(); ctx.moveTo(o.x,o.y); ctx.lineTo(tip.x,tip.y); ctx.stroke();
      var ang=Math.atan2(tip.y-o.y,tip.x-o.x), hs=13;
      ctx.fillStyle='#ffffff'; ctx.beginPath(); ctx.moveTo(tip.x,tip.y);
      ctx.lineTo(tip.x-hs*Math.cos(ang-.4),tip.y-hs*Math.sin(ang-.4));
      ctx.lineTo(tip.x-hs*Math.cos(ang+.4),tip.y-hs*Math.sin(ang+.4)); ctx.closePath(); ctx.fill();
      ctx.restore();
      var pulse=1+.25*Math.sin(T*4);
      var g=ctx.createRadialGradient(tip.x,tip.y,0,tip.x,tip.y,30*pulse);
      g.addColorStop(0,'rgba(95,225,255,.75)'); g.addColorStop(1,'rgba(95,225,255,0)');
      ctx.fillStyle=g; ctx.beginPath(); ctx.arc(tip.x,tip.y,30*pulse,0,6.2832); ctx.fill();
      ctx.fillStyle='#5fe1ff'; ctx.strokeStyle='#ffffff'; ctx.lineWidth=2;
      ctx.beginPath(); ctx.arc(tip.x,tip.y,9*tip.f,0,6.2832); ctx.fill(); ctx.stroke();
    });

    function run(list){ list.sort(function(a,b){return b.d-a.d;}); for(var k=0;k<list.length;k++) list[k].fn(); }

    // back half, glass body, front half
    ctx.globalCompositeOperation='lighter';
    run(back);
    ctx.globalCompositeOperation='source-over';
    var gl=ctx.createRadialGradient(cx-R*.35,cy-R*.4,R*.1,cx,cy,R);
    gl.addColorStop(0,'rgba(90,200,255,.26)'); gl.addColorStop(.55,'rgba(20,80,140,.16)'); gl.addColorStop(1,'rgba(4,16,40,.5)');
    ctx.fillStyle=gl; ctx.beginPath(); ctx.arc(cx,cy,R,0,6.2832); ctx.fill();
    ctx.save(); ctx.shadowColor='rgba(95,225,255,.9)'; ctx.shadowBlur=22;
    ctx.strokeStyle='rgba(95,225,255,.6)'; ctx.lineWidth=1.6; ctx.beginPath(); ctx.arc(cx,cy,R,0,6.2832); ctx.stroke(); ctx.restore();
    ctx.globalCompositeOperation='lighter';
    run(front);
    ctx.globalCompositeOperation='source-over';

    // labels on top
    ctx.font='13px sans-serif'; ctx.textAlign='center'; ctx.textBaseline='middle';
    for(i=0;i<axes.length;i++){
      var ax=axes[i], p=proj(ax.v[0]*1.4,ax.v[1]*1.4,ax.v[2]*1.4), n=near(p.d);
      ctx.fillStyle='rgba('+ax.col+','+((ax.dim?.35:.6)+.4*n)+')';
      ctx.font=(ax.dim?'11px':'13px')+' sans-serif';
      ctx.fillText(ax.lab,p.x,p.y);
    }
  }
  requestAnimationFrame(frame);
})();
</script></body></html>
"""

    scene = (
        scene.replace("__X__", str(float(x)))
        .replace("__Y__", str(float(y)))
        .replace("__Z__", str(float(z)))
        .replace("__NAME__", state_name)
    )

    components.html(scene, height=310)


def render_quantum_observatory():
    st.markdown("---")
    st.title("⚛ QUANTUM OBSERVATORY")
    st.caption("Explore the four BB84 states and measurement bases.")

    state_name = st.selectbox(
        "SELECT A QUANTUM STATE",
        list(STATES.keys())
    )

    state = STATES[state_name]

    left, right = st.columns(2)

    with left:
        render_bloch_sphere(state_name)

    with right:
        st.subheader(f"State: {state_name}")
        st.write(state["description"])
        st.metric("Preparation basis", state["basis"])
        st.metric("Encoded bit", state["bit"])

        measurement_basis = st.radio(
            "CHOOSE MEASUREMENT BASIS",
            ["Z basis", "X basis"]
        )

        if st.button("MEASURE QUANTUM STATE"):
            chosen_basis = measurement_basis[0]

            if chosen_basis == state["basis"]:
                result = state["bit"]
                st.success(f"Measurement result: {result} — deterministic.")
            else:
                result = random.randint(0, 1)
                st.info(
                    f"Measurement result: {result} — "
                    "either 0 or 1 is possible with 50% probability."
                )

    st.caption(
        "Educational ideal-state demonstration. "
        "This measurement is a simplified simulation, not a hardware experiment."
    )
