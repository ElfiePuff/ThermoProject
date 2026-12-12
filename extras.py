"""How to play, Formulas and Engine Lab pages."""
import streamlit as st
import config as C
from engines import ENGINES, compute

@st.dialog("How to play", width="large")
def how_to_play():
    st.markdown("""1. **Missions:** find the bouncing ⭐ and press PLAY.
2. **Play:** move the slider marked ❗ until you reach the goal. Watch the engine react.
3. **Collect** your coins when the Mission Complete screen appears.
4. **Shop:** buy and equip new engines. Each has new missions.
5. **Lab:** build two engines, A and B, and see which wins. **Formulas** shows the math.""")

def formulas():
    st.html('<div class="hud">📐 Formulas</div>')
    with st.container(key="card_formulas"):
        st.markdown(f"c_p = {C.CP_KJ} kJ/(kg·K), γ = {C.GAMMA}, R = {C.R_AIR_KJ} kJ/(kg·K). Temperatures in K.")
        def part(title, *lines):
            st.subheader(title)
            for line in lines:
                st.latex(line)
        part("Air and intake", r"T_0=288.15-6.5h,\quad P_0=101.325\,(T_0/288.15)^{5.256}",
             r"T_1=T_0+\frac{V_0^2}{2c_p},\quad P_1=\pi_d P_0\,(T_1/T_0)^{\gamma/(\gamma-1)}")
        part("Compressor", r"P_2=PR\cdot P_1,\quad T_2=T_1\left[1+\frac{PR^{(\gamma-1)/\gamma}-1}{\eta_c}\right],\quad w_c=c_p(T_2-T_1)")
        part("Combustor", r"P_3=\pi_b P_2,\quad f=\frac{c_p(T_3-T_2)}{\eta_b LHV-c_pT_3},\quad \dot m_f=f\dot m")
        part("Turbine", r"T_4=T_3-\frac{w_c}{\eta_m(1+f)c_p},\quad P_4=P_3\left[1-\frac{T_3-T_4}{\eta_t T_3}\right]^{\gamma/(\gamma-1)}")
        part("Turbojet nozzle", r"V_e=\sqrt{2c_p\,\eta_n T_4\left[1-(P_e/P_4)^{(\gamma-1)/\gamma}\right]}",
             r"F=\dot m(1+f)V_e-\dot mV_0+(P_e-P_0)A_e,\quad \eta_{th}=\frac{\Delta KE}{\dot m_f LHV}")
        part("Leftover power (all other engines)", r"W=\dot m c_p\eta_t T_4\left[1-(P_0/P_4)^{2/7}\right],\quad T_5=T_4-\frac{W}{\dot mc_p}")
        part("Shaft engines", r"P_{shaft}=0.98W,\quad \eta=\frac{P_{shaft}}{\dot m_f LHV}")
        part("Turboprop", r"F=\frac{0.8W}{\max(V_0,80)}")
        part("Turbofan (bypass B = 6)", r"V_f=\sqrt{V_0^2+\frac{2(0.75)(0.85)W}{B\dot m}},\quad V_c=\sqrt{V_0^2+\frac{2(0.25)(0.95)W}{\dot m}}",
             r"F=\dot m(V_c-V_0)+B\dot m(V_f-V_0)")
        part("Recuperator (microturbine)", r"\dot m_{f,new}=\dot m_f\left[1-0.85\,\frac{T_5-T_2}{T_3-T_2}\right]")

def lab():
    st.html('<div class="hud">🧪 Engine Lab: who wins?</div><div class="big">Change A or B. Results update instantly.</div>')
    owned = [k for k in ENGINES if k in st.session_state.owned]
    results = {}
    for side, column in zip("AB", st.columns(2)):
        with column.container(key=f"card_lab{side}"):
            k = st.selectbox(f"Engine {side}", owned, format_func=lambda x: ENGINES[x]["name"], key=f"lab{side}")
            e, v = ENGINES[k], dict(alt=0.0, speed=0.0)
            for name, label in (("m", "Air flow (kg/s)"), ("pr", "Pressure ratio"), ("t3", "Flame temperature (K)")):
                low, start, high = map(float, e[name])
                v[name] = st.slider(label, low, high, start, key=f"lab{side}_{k}_{name}")
            try:
                results[side] = compute(k, v)
            except ValueError:
                st.error("Stalled: add heat or lower the pressure ratio.")
    if len(results) < 2:
        return
    a, b = results["A"], results["B"]
    with st.container(key="card_labchart"):
        rows = [("Efficiency (%)", "eff", max), ("Fuel burned (kg/s)", "fuel", min)]
        if a["unit"] == b["unit"]:
            rows.insert(0, (f"Output ({a['unit']})", "out", max))
        for title, key, best in rows:
            top = best(a[key], b[key])
            st.html(f"<b>{title}</b>" + "".join(
                f'<div style="display:flex;gap:8px">{n}<div style="flex:1"><div style="width:{100*r[key]/max(a[key],b[key],1e-9):.0f}%;'
                f'background:{c};height:20px;border-radius:8px"></div></div>{r[key]:.3g} {"🏆" if r[key]==top else ""}</div>'
                for n, r, c in (("A", a, "#f59e0b"), ("B", b, "#8b5cf6"))))
        st.markdown("**Temperature through the engine (K)**")
        names = ["1 Intake", "2 Compressor", "3 Combustor", "4 Turbine", "5 Exhaust"]
        st.line_chart({"Stage": names, "A": [a[f"T{i}"] for i in range(1, 6)], "B": [b[f"T{i}"] for i in range(1, 6)]},
                      x="Stage", y=["A", "B"], color=["#f59e0b", "#8b5cf6"], height=250)
