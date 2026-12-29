"""Interactive page for the 3D-printed 7-inch quadcopter chassis."""
from pathlib import Path

import numpy as np
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).parent
REPO = "https://github.com/MehtaShlok1/quadcopter-chassis"
G = 9.81          # m/s2
RHO_AIR = 1.225   # kg/m3
PETG = 1.27e-3    # g/mm3
PROP_D = 0.1778   # m, 7 inches

st.set_page_config(page_title="Quadcopter chassis", layout="wide")


# ---------- hand calculations (same method as Chassis_Calculations.pdf) ----------

def arm(force, depth, skin, wall, modulus):
    """Bend the Revision 2 arm as a tapered hollow box held at its outer bolt."""
    reach, x0, s1, s2, bolt_gap = 144.25, 55.0, 64.0, 127.25, 21.5
    x = np.linspace(x0, s2, 3000)
    r = np.clip((x - s1) / (s2 - s1), 0, 1)
    w = 23 + (15 - 23) * r
    h = depth + (13.6 - depth) * r
    root_skin = max(3.3, skin)
    ts = np.interp(x, [65.5, 76.0], [root_skin, skin])
    inertia = (w * h**3 - (w - 2 * wall) * (h - 2 * ts) ** 3) / 12
    moment = force * (reach - x)
    stress = moment * (h / 2) / inertia
    shear_mod = modulus / 2.76
    bend = np.trapezoid(moment * (reach - x) / (modulus * inertia), x)
    shear = np.trapezoid(force / (shear_mod * 2 * wall * h), x)
    turn = force * (reach - x0) ** 2 * bolt_gap / (3 * modulus * inertia[0])
    area = w * h - (w - 2 * wall) * (h - 2 * ts)
    grams = np.trapezoid(area, x) * PETG
    return {"x": x, "stress": stress, "peak": stress.max(),
            "bend": bend + shear + turn, "grams": grams}


def flight(mass_g, thrust_4s_g, volts, amp_hours, merit, motor_eff):
    """Thrust, hover power and flight time from momentum theory."""
    mass = mass_g / 1000
    thrust = thrust_4s_g / 1000 * (volts / 14.8) ** 2
    hover = mass * G / 4
    disk = np.pi * PROP_D**2 / 4
    ideal = hover**1.5 / np.sqrt(2 * RHO_AIR * disk)
    total = 4 * ideal / (merit * motor_eff) + 5
    return {"thrust": thrust * G, "tw": 4 * thrust / mass, "power": total,
            "minutes": 0.8 * volts * amp_hours / total * 60}


@st.cache_data
def load_model():
    data = np.load(ROOT / "app_data" / "rev2_model.npz")
    names = sorted({k.split("|")[0] for k in data.files})
    return {n: (data[f"{n}|v"], data[f"{n}|f"]) for n in names}


COLORS = {"Arms": "#d9501e", "Bottom plate": "#d9d5cb", "Top plate": "#e9e6df",
          "Battery deck and posts": "#e06a3c", "Battery": "#256a86",
          "Electronics": "#2f7d4f", "Motors": "#3a3d42", "Propellers": "#a9b0b8",
          "Screws and nuts": "#8a8f96"}
LIFT = {"Bottom plate": -45, "Arms": 0, "Top plate": 45, "Electronics": 80,
        "Battery deck and posts": 120, "Battery": 165, "Motors": 45,
        "Propellers": 90, "Screws and nuts": 210}


def model_figure(shown, explode):
    fig = go.Figure()
    for name, (v, f) in load_model().items():
        if name not in shown:
            continue
        fig.add_trace(go.Mesh3d(
            x=v[:, 0], y=v[:, 1], z=v[:, 2] + explode * LIFT[name],
            i=f[:, 0], j=f[:, 1], k=f[:, 2], color=COLORS[name], name=name,
            flatshading=True, hoverinfo="name",
            lighting=dict(ambient=0.55, diffuse=0.7, specular=0.15)))
    hidden = dict(visible=False)
    fig.update_layout(height=620, margin=dict(l=0, r=0, t=0, b=0),
                      scene=dict(aspectmode="data", xaxis=hidden, yaxis=hidden, zaxis=hidden,
                                 camera=dict(eye=dict(x=-0.9, y=-1.2, z=0.8))),
                      uirevision="keep")
    return fig


# ---------- page ----------

st.title("3D-printed 7-inch quadcopter chassis")
st.write("A 184 g PETG frame designed around parts I already had. "
         "It has been designed and simulated, but not printed or flown yet.")
st.markdown(f"[View the files on GitHub]({REPO})")

tab_model, tab_calc, tab_results, tab_story = st.tabs(
    ["3D model", "Design calculator", "Simulations", "How it changed"])

with tab_model:
    left, right = st.columns([1, 3])
    names = list(COLORS)
    with left:
        explode = st.slider("Pull the parts apart", 0.0, 1.0, 0.0, 0.05)
        shown = st.multiselect("Parts to show", names, default=names)
    with right:
        st.plotly_chart(model_figure(shown, explode), key="model")
        st.caption("Drag to turn, scroll to zoom.")

with tab_calc:
    st.write("Change the arm or the drone and see what happens. These are hand calculations, "
             "so use them to compare designs. The sliders start at the final design.")
    a_col, f_col = st.columns(2)
    with a_col:
        st.subheader("Arm")
        force = st.slider("Upward force at the motor (N)", 5.0, 40.0, 15.0, 0.5)
        depth = st.slider("Arm depth at the body (mm)", 15.0, 28.0, 21.0, 0.5)
        skin = st.slider("Top and bottom skin (mm)", 0.8, 3.0, 1.4, 0.1)
        wall = st.slider("Side walls (mm)", 0.8, 3.0, 1.2, 0.1)
        hot = st.toggle("Held for 20 hours at 40 °C", True,
                        help="Warm PETG under a steady load keeps about 38% of its strength "
                             "and 55% of its stiffness.")
        modulus = 2000 * (0.55 if hot else 1)
        strength = 45 * (0.38 if hot else 1)
        now, base = arm(force, depth, skin, wall, modulus), arm(15, 21, 1.4, 1.2, 1100)
        m1, m2, m3 = st.columns(3)
        m1.metric("Peak bending stress", f"{now['peak']:.2f} MPa",
                  help=f"Assumed limit along the layers: {strength:.1f} MPa")
        m2.metric("Bend at the motor", f"{now['bend']:.2f} mm")
        m3.metric("Arm weight change", f"{now['grams'] - base['grams']:+.1f} g",
                  help="Compared with the final 31.7 g arm")
        fig = go.Figure(go.Scatter(x=now["x"], y=now["stress"], line=dict(color="#d9501e", width=3)))
        fig.update_layout(height=280, margin=dict(l=0, r=0, t=30, b=0),
                          title="Bending stress along the arm",
                          xaxis_title="Distance from the center (mm)", yaxis_title="MPa",
                          yaxis_rangemode="tozero")
        st.plotly_chart(fig, key="stress")
        st.info("The full simulation bends about twice as far as this (1.25 mm against 0.65 mm for "
                "the final arm), and its weak spot is the motor pad, which this doesn't model.")
    with f_col:
        st.subheader("Flight")
        mass = st.slider("All-up weight (g)", 500, 1200, 730, 10)
        thrust = st.slider("Listed thrust per motor at 14.8 V (g)", 1000, 2500, 2100, 50)
        cells = st.select_slider("Battery cells", [3, 4], 3, format_func=lambda c: f"{c}S")
        amp_hours = st.slider("Battery capacity (Ah)", 1.0, 5.0, 3.0, 0.1)
        fl = flight(mass, thrust, 3.7 * cells, amp_hours, 0.60, 0.80)
        n1, n2 = st.columns(2)
        n1.metric("Thrust to weight", f"{fl['tw']:.1f}")
        n2.metric("Thrust per motor", f"{fl['thrust']:.1f} N")
        n1.metric("Hover power", f"{fl['power']:.0f} W")
        n2.metric("Hover time", f"{fl['minutes']:.0f} min")
        st.caption("Assumes a propeller figure of merit of 0.60, 80% motor efficiency, 5 W of "
                   "electronics and 80% of the battery used. Changing the battery doesn't change "
                   "the weight, so move that slider too.")

with tab_results:
    st.write("Finite element and airflow results for the final design. All are estimates and "
             "none has been checked on a real part.")
    c1, c2 = st.columns(2)
    sims = ROOT / "simulations"
    c1.image(str(sims / "fea_arm_bending.gif"))
    c2.image(str(sims / "fea_whole_frame.png"))
    c1.image(str(sims / "fea_arm_light_landing.png"))
    c2.image(str(sims / "cfd_streamlines.png"))
    st.table({
        "Check": ["Printed frame", "Arm safety factor, full throttle", "Body safety factor, full throttle",
                  "Arm bend, full throttle", "Drag at 20 m/s, no propellers"],
        "Target": ["lighter", "4", "4", "under 2 mm", "lower"],
        "Revision 1": ["221 g", "4.69", "0.88 (fails)", "1.03 mm", "3.63 N"],
        "Revision 2": ["184 g", "4.5", "5.5 to 6.6", "1.25 mm", "3.35 N"]})
    st.write("The final frame isn't built for hard crashes. An arm should break at about 215 N and the "
             "center plates somewhere between 145 and 235 N.")

with tab_story:
    st.image(str(ROOT / "images" / "progression.png"))
    st.write("Revision 1 plugged the arms into sockets, which pulled the printed layers apart in "
             "simulation. Revision 2 bolts the arms between two flat plates, so the load runs along "
             "the layers. I then chose to let a hard crash break the frame to save weight.")
    st.subheader("Who did what")
    st.write("I picked the parts, chose to print the whole frame, and set the weight and crash-strength "
             "trade-off. The CAD model, simulations and this app were made with Claude, an AI tool, "
             "working from my requirements.")
    for pdf, label in (("Chassis_Calculations.pdf", "Download the calculations"),
                       ("Parts_Guide.pdf", "Download the parts guide")):
        st.download_button(label, (ROOT / pdf).read_bytes(), pdf, "application/pdf")
