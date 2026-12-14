import streamlit as st
import plotly.graph_objects as go
import numpy as np


def render_observatory():

    st.markdown("---")
    st.markdown("## ⚛️ QUANTUM OBSERVATORY")
    st.caption("Explore the four BB84 states on the Bloch sphere.")

    states = {
        "|0⟩": (0, 0, 1, "Z basis", "Computational zero state"),
        "|1⟩": (0, 0, -1, "Z basis", "Computational one state"),
        "|+⟩": (1, 0, 0, "X basis", "Positive superposition state"),
        "|−⟩": (-1, 0, 0, "X basis", "Negative superposition state"),
    }

    selected = st.selectbox(
        "Choose a quantum state",
        list(states.keys())
    )

    x, y, z, basis, description = states[selected]

    # ---------- Bloch sphere (glassy, lit, glowing) ----------
    u = np.linspace(0, 2 * np.pi, 60)
    v = np.linspace(0, np.pi, 60)

    sx = np.outer(np.cos(u), np.sin(v))
    sy = np.outer(np.sin(u), np.sin(v))
    sz = np.outer(np.ones_like(u), np.cos(v))

    fig = go.Figure()

    # inner glass sphere
    fig.add_trace(go.Surface(
        x=sx, y=sy, z=sz,
        opacity=0.22,
        colorscale=[[0, "#0a2a5e"], [0.5, "#176bba"], [1, "#55dfff"]],
        showscale=False,
        hoverinfo="skip",
        lighting=dict(ambient=0.45, diffuse=0.9, specular=0.8,
                      roughness=0.25, fresnel=1.2),
        lightposition=dict(x=120, y=160, z=220)
    ))

    # outer soft halo shell
    fig.add_trace(go.Surface(
        x=sx * 1.07, y=sy * 1.07, z=sz * 1.07,
        opacity=0.05,
        colorscale=[[0, "#55dfff"], [1, "#55dfff"]],
        showscale=False,
        hoverinfo="skip"
    ))

    # latitude / longitude grid (one trace, NaN-separated)
    t = np.linspace(0, 2 * np.pi, 120)
    gx, gy, gz = [], [], []
    for lat in np.deg2rad(np.arange(-60, 61, 30)):
        gx += list(np.cos(lat) * np.cos(t)) + [np.nan]
        gy += list(np.cos(lat) * np.sin(t)) + [np.nan]
        gz += list(np.full_like(t, np.sin(lat))) + [np.nan]
    for lon in np.deg2rad(np.arange(0, 180, 30)):
        gx += list(np.cos(t) * np.cos(lon)) + [np.nan]
        gy += list(np.cos(t) * np.sin(lon)) + [np.nan]
        gz += list(np.sin(t)) + [np.nan]

    fig.add_trace(go.Scatter3d(
        x=gx, y=gy, z=gz,
        mode="lines",
        line=dict(color="rgba(95,225,255,0.20)", width=2),
        hoverinfo="skip"
    ))

    # great circles: XZ (where all four BB84 states live) in gold,
    # equator in violet, YZ in cyan
    fig.add_trace(go.Scatter3d(
        x=np.cos(t), y=np.zeros_like(t), z=np.sin(t),
        mode="lines", line=dict(color="#ffcc66", width=5),
        hoverinfo="skip", name="BB84 plane"
    ))
    fig.add_trace(go.Scatter3d(
        x=np.cos(t), y=np.sin(t), z=np.zeros_like(t),
        mode="lines", line=dict(color="#b58aff", width=3),
        hoverinfo="skip"
    ))
    fig.add_trace(go.Scatter3d(
        x=np.zeros_like(t), y=np.cos(t), z=np.sin(t),
        mode="lines", line=dict(color="#5fe1ff", width=3),
        hoverinfo="skip"
    ))

    # deep-space star dust
    rng = np.random.default_rng(7)
    pts = rng.uniform(-1.6, 1.6, (500, 3))
    pts = pts[np.linalg.norm(pts, axis=1) > 1.45]
    fig.add_trace(go.Scatter3d(
        x=pts[:, 0], y=pts[:, 1], z=pts[:, 2],
        mode="markers",
        marker=dict(size=1.6, color="#cfe6ff", opacity=0.55),
        hoverinfo="skip"
    ))

    # Coordinate axes
    fig.add_trace(go.Scatter3d(
        x=[-1.3, 1.3], y=[0, 0], z=[0, 0],
        mode="lines+text",
        line=dict(color="#ffcc66", width=5),
        text=["−X", "+X"],
        textfont=dict(color="#ffcc66", size=13),
        textposition="top center",
        name="X axis"
    ))

    fig.add_trace(go.Scatter3d(
        x=[0, 0], y=[-1.3, 1.3], z=[0, 0],
        mode="lines+text",
        line=dict(color="#b58aff", width=5),
        text=["−Y", "+Y"],
        textfont=dict(color="#b58aff", size=13),
        textposition="top center",
        name="Y axis"
    ))

    fig.add_trace(go.Scatter3d(
        x=[0, 0], y=[0, 0], z=[-1.3, 1.3],
        mode="lines+text",
        line=dict(color="#5fe1ff", width=5),
        text=["|1⟩", "|0⟩"],
        textfont=dict(color="#5fe1ff", size=15),
        textposition="middle right",
        name="Z axis"
    ))

    # all four BB84 states as dim beacons (Z = cyan, X = gold)
    fig.add_trace(go.Scatter3d(
        x=[0, 0, 1, -1], y=[0, 0, 0, 0], z=[1, -1, 0, 0],
        mode="markers",
        marker=dict(size=7,
                    color=["#5fe1ff", "#5fe1ff", "#ffcc66", "#ffcc66"],
                    opacity=0.85),
        hoverinfo="skip"
    ))

    # Selected quantum state: glow layers + arrow + cone head
    for size, op in [(34, 0.10), (22, 0.20), (13, 0.55)]:
        fig.add_trace(go.Scatter3d(
            x=[x], y=[y], z=[z],
            mode="markers",
            marker=dict(size=size, color="#ff5d73", opacity=op),
            hoverinfo="skip"
        ))

    fig.add_trace(go.Scatter3d(
        x=[0, 0.86 * x], y=[0, 0.86 * y], z=[0, 0.86 * z],
        mode="lines",
        line=dict(color="#ff5d73", width=11),
        name=selected
    ))

    fig.add_trace(go.Cone(
        x=[x], y=[y], z=[z],
        u=[0.3 * x], v=[0.3 * y], w=[0.3 * z],
        anchor="tip", sizemode="absolute", sizeref=0.32,
        colorscale=[[0, "#ff5d73"], [1, "#ffb3bd"]],
        showscale=False, hoverinfo="skip"
    ))

    fig.update_layout(
        height=520,
        paper_bgcolor="#01020a",
        plot_bgcolor="#01020a",
        font=dict(color="#e9f4ff"),
        scene=dict(
            bgcolor="#01020a",
            xaxis=dict(visible=False, range=[-1.6, 1.6]),
            yaxis=dict(visible=False, range=[-1.6, 1.6]),
            zaxis=dict(visible=False, range=[-1.6, 1.6]),
            aspectmode="cube",
            camera=dict(eye=dict(x=1.7, y=0.9, z=0.6))
        ),
        margin=dict(l=0, r=0, t=0, b=0),
        showlegend=False
    )

    # ---------- make it revolve (pauses while you drag, resumes after) ----------
    spin_js = """
    (function(){
      var gd = document.getElementById('{plot_id}');
      var ang = Math.atan2(0.9, 1.7), R = 2.0, zb = 0.6;
      var paused = false, timer = null, last = 0;
      function loop(ts){
        if(!paused && ts - last > 28){
          last = ts; ang += 0.0075;
          Plotly.relayout(gd, {'scene.camera.eye': {
            x: R*Math.cos(ang), y: R*Math.sin(ang), z: zb + 0.18*Math.sin(ang*1.7)
          }});
        }
        requestAnimationFrame(loop);
      }
      function hold(){ paused = true; if(timer) clearTimeout(timer); }
      function release(){
        if(timer) clearTimeout(timer);
        timer = setTimeout(function(){
          try{
            var e = gd._fullLayout.scene.camera.eye;
            ang = Math.atan2(e.y, e.x); R = Math.sqrt(e.x*e.x + e.y*e.y); zb = e.z;
          }catch(err){}
          paused = false;
        }, 2200);
      }
      gd.addEventListener('mousedown', hold);
      gd.addEventListener('touchstart', hold, {passive:true});
      window.addEventListener('mouseup', release);
      window.addEventListener('touchend', release);
      requestAnimationFrame(loop);
    })();
    """

    import streamlit.components.v1 as components

    plot_html = fig.to_html(
        include_plotlyjs="cdn",
        full_html=True,
        config={"displayModeBar": False, "scrollZoom": False},
        post_script=spin_js,
    ).replace("<body>", '<body style="margin:0;background:#01020a;overflow:hidden">')

    components.html(plot_html, height=525, scrolling=False)

    st.markdown(f"### Selected state: `{selected}`")
    st.write(f"**Measurement basis:** {basis}")
    st.write(f"**Meaning:** {description}")

    st.markdown("### The four BB84 states")

    st.markdown("""
    | State | Basis | Bloch sphere direction |
    |---|---|---|
    | |0⟩ | Z | +Z |
    | |1⟩ | Z | −Z |
    | |+⟩ | X | +X |
    | |−⟩ | X | −X |
    """)

    st.info(
        "A measurement in the matching basis gives the prepared bit "
        "with certainty in this ideal model. Measuring in the other "
        "basis gives a random result."
    )
