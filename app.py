"""Engine Tycoon: AME 310 game.   Run with:  streamlit run app.py"""
import streamlit as st
from engines import ENGINES, compute, picture
from extras import formulas, how_to_play, lab, warnings
from flow import engine_view

st.set_page_config(page_title="Engine Tycoon", page_icon="🚀", layout="wide")
s = st.session_state
for name, value in dict(page="missions", coins=0, owned={"turbojet"}, engine="turbojet", vals={}, done=set()).items():
    if name not in s:
        s[name] = value

st.html("""<style>
.stApp{background:#141b34} [data-testid="stHeader"]{display:none}
[data-testid="stMainBlockContainer"]{padding:12px 24px;max-width:1300px}
[class*="st-key-card"]{background:#fff;border-radius:18px;padding:12px 18px;box-shadow:0 6px 0 #0005}
.stButton button{border-radius:14px;font-weight:800;border:0;background:#38bdf8;color:#0f172a;box-shadow:0 4px 0 #0006}
.stButton button:disabled{background:#64748b;color:#e2e8f0}
.hud{color:#fff;font:800 24px sans-serif}.coin{color:#fde047}
.goal{background:#fde047;color:#1f2937;border-radius:14px;padding:8px 16px;font:700 18px sans-serif}
.bounce{display:inline-block;font-size:30px;animation:j .6s ease-in-out infinite alternate}@keyframes j{to{transform:translateY(-9px)}}
.parts{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;text-align:center;font:600 14px sans-serif;color:#cbd5e1}
.parts div{background:#243056;border-radius:12px;padding:8px}.parts b{display:block;color:#fff;font-size:19px}
.big{text-align:center;color:#fff;font:600 16px sans-serif}.big b{font-size:34px;color:#4ade80;margin:0 6px}
img.engine{width:100%;max-height:230px}
@import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;700&family=Lilita+One&display=swap');
.stApp{background:radial-gradient(circle at top,#3b2a7a,#171a45 70%)}
.stApp p,.stApp label,.stApp button,.stApp b,.big,.goal,.parts{font-family:Fredoka,sans-serif!important}
.hud,.big b,.stApp h3{font-family:'Lilita One',sans-serif!important;font-weight:400}
.stButton button{background:linear-gradient(#ffe066,#ffb703);min-height:44px}
[class*="st-key-card"]{background:#fff8ec;border:3px solid #8b7cf6}
.st-key-win{position:fixed;inset:0;z-index:999;background:#0a0823c7;backdrop-filter:blur(4px);justify-content:center;align-items:center;text-align:center}
.st-key-win button{background:linear-gradient(#86efac,#22c55e);padding:14px 40px}
.st-key-win [data-testid="stElementContainer"]{width:auto!important;min-width:320px}
.stButton button:disabled,.stButton button:disabled p{background:#8b7cf6!important;color:#fff!important}
[data-testid="stCheckbox"] p{color:#fff!important}
[data-testid="stAlert"],[data-testid="stExpander"]{background:#fff8ec;border-radius:12px}
</style>""")

# title, instruction, slider to move, reward
MISSIONS = [
    ("Big Breath", "Raise the air flow to at least {:.1f} kg/s", "m", 100),
    ("Squeeze!", "Get compressor exit pressure to at least {:.0f} kPa", "pr", 150),
    ("Turn Up the Heat", "Heat the combustor to at least {:.0f} K", "t3", 150),
    ("Power Up", "Reach an output of at least {:.2f}", "m", 200),
    ("Cool Exit", "Keep the engine running with turbine exit at or below {:.0f} K", "pr", 150),
    ("Sky High", "Test your engine at {:.0f} km altitude or higher", "alt", 150),
]

def stock(key):
    e = ENGINES[key]
    return dict(pr=float(e["pr"][1]), t3=float(e["t3"][1]), m=float(e["m"][1]), alt=0.0, speed=0.0, vin=150.0)

def goal(key, i, now):
    """Return (target, is it met) for mission i."""
    e, base = ENGINES[key], compute(key, stock(key))
    m_goal = (e["m"][1] + e["m"][2]) / 2
    t_goal = e["t3"][1] + .6 * (e["t3"][2] - e["t3"][1])
    v = s.vals[key]
    return [(m_goal, v["m"] >= m_goal),
            (base["P2"] * 1.3, now["P2"] >= base["P2"] * 1.3),
            (t_goal, v["t3"] >= t_goal),
            (base["out"] * 1.4, now["out"] >= base["out"] * 1.4),
            (base["T4"] - 80, now["T4"] <= base["T4"] - 80),
            (9, v["alt"] >= 9)][i]

def current(key):
    return next((i for i in range(len(MISSIONS)) if (key, i) not in s.done), None)

def go(page):
    s.page = page

def claim(i):
    if (s.engine, i) not in s.done:
        s.done.add((s.engine, i))
        s.coins += MISSIONS[i][3]
        s.toast = f"+{MISSIONS[i][3]} coins!"
        s.page = "missions"
        s.vals[s.engine] = stock(s.engine)  # fresh sliders for the next mission
        for name in s.vals[s.engine]:
            s.pop(f"{s.engine}_{name}", None)

def reset():
    s.vals[s.engine] = stock(s.engine)
    for name in s.vals[s.engine]:
        s.pop(f"{s.engine}_{name}", None)

def buy(key):
    if key not in s.owned and s.coins >= ENGINES[key]["price"]:
        s.coins -= ENGINES[key]["price"]
        s.owned.add(key)
    if key in s.owned:
        s.engine = key

def top_bar():
    with st.container(horizontal=True, vertical_alignment="center"):
        st.html(f'<div class="hud"><span class="coin">🪙 {s.coins}</span> &nbsp; {ENGINES[s.engine]["name"]}</div>')
        for page, label in (("missions", "🎯 Missions"), ("play", "🕹️ Play"), ("lab", "🧪 Lab"), ("formulas", "📐 Formulas"), ("shop", "🛒 Shop")):
            st.button(label, key=f"nav_{page}", on_click=go, args=(page,), disabled=s.page == page)
        if st.button("❓ How to play", key="howto"):
            how_to_play()

def missions():
    st.html(f'<div class="hud">Missions: {ENGINES[s.engine]["name"]}</div>'
            '<div class="big">Earn coins, then buy new engines. Each engine has its own set of missions.</div>')
    now = current(s.engine)
    for i, (title, _, _, reward) in enumerate(MISSIONS):
        _, middle, _ = st.columns([1, 3, 1])
        with middle.container(key=f"card_m{i}", horizontal=True, vertical_alignment="center"):
            mark = '<span class="bounce">⭐</span>' if i == now else "✅" if (s.engine, i) in s.done else "🔒"
            st.html(f"<div style='font-size:20px'>{mark} &nbsp;<b>{i+1}. {title}</b> &nbsp; 🪙 {reward}</div>")
            if i == now:
                st.button("PLAY ▶", key="start", on_click=go, args=("play",))
    if now is None:
        st.success("All missions done for this engine. Buy another one in the Shop to earn more!")

@st.dialog("Show the math", width="large")
def math_window(r, v):
    e = ENGINES[s.engine]
    st.markdown(f"""Ideal gas, c_p = 1.005 kJ/(kg·K), γ = 1.4.

**Compressor:** T₂ = T₁ [1 + (PR^0.2857 − 1)/η_c], η_c = {e['ec']}  
T₁ = {r['T1']:.1f} K, PR = {v['pr']:.1f} → T₂ = {r['T2']:.1f} K, P₂ = {r['P2']:.0f} kPa

**Combustor:** heat raises the air to T₃ = {r['T3']:.0f} K. Fuel flow = {r['fuel']:.4f} kg/s

**Turbine:** drives the compressor, leaving T₄ = {r['T4']:.1f} K, P₄ = {r['P4']:.1f} kPa""")
    note = {"jet": "The nozzle turns the leftover pressure into thrust.",
            "fan": "Bypass ratio 6: 75% of leftover power drives the fan, 25% speeds up the core jet.",
            "prop": "Thrust = 0.8 × leftover power / max(flight speed, 80 m/s).",
            "shaft": "Shaft power = 0.98 × leftover power."}[e["kind"]]
    st.markdown(f"**{e['name']}:** {note}" + (" Leftover power = ṁ c_p η_t T₄ [1 − (P₀/P₄)^0.2857]."
                if e["kind"] != "jet" else "") + (" An 85% recuperator reuses exhaust heat to save fuel." if e["recup"] else ""))

def play():
    key, e = s.engine, ENGINES[s.engine]
    v = s.vals.setdefault(key, stock(key))
    v.setdefault("vin", 150.0)
    with st.container(horizontal=True, vertical_alignment="center"):
        st.button("▶ Start", key="run", on_click=lambda: s.update(paused=False), disabled=not s.get("paused"))
        st.button("⏸ Pause", key="pause", on_click=lambda: s.update(paused=True), disabled=bool(s.get("paused")))
        st.button("↺ Reset", key="reset", on_click=reset)
        free = st.toggle("Free play (no missions)", value=s.get("free", False))
        s.free = free
    goal_box = st.container()
    left, right = st.columns([1, 2.2])
    i = None if free else current(key)
    with left.container(key="card_controls"):
        sliders = [("m", "💨 Air flow at sea level (kg/s)", e["m"][0], e["m"][2], .1),
                   ("pr", "🗜️ Pressure ratio", e["pr"][0], e["pr"][2], .5),
                   ("t3", "🔥 Flame temperature (K)", e["t3"][0], e["t3"][2], 10),
                   ("vin", "🌬️ Intake air speed (m/s)", 50, 250, 5), ("alt", "⛰️ Altitude (km)", 0, 11, .5)]
        if e["kind"] in ("jet", "fan", "prop"):
            sliders.append(("speed", "✈️ Flight speed (m/s)", 0, 260, 5))
        for name, label, low, high, step in sliders:
            if i is not None and MISSIONS[i][2] == name:
                st.html('<span class="bounce">❗</span> <b>Move this one</b>')
            k = f"{key}_{name}"
            if k not in s:
                s[k] = float(v[name])
            v[name] = st.slider(label, float(low), float(high), step=float(step), key=k)
    with right:
        try:
            r = compute(key, v)
        except ValueError:
            r = None
        if r is None:
            st.error("Engine stalled! The turbine can't drive the compressor. Add heat or lower the pressure ratio.")
            return
        engine_view(e, {"speed": 0.0, **v}, r, bool(s.get("paused")), compute(key, stock(key)))
        parts = [("1 Intake", r["T1"], r["P1"]), ("2 Compressor", r["T2"], r["P2"]), ("3 Combustor", r["T3"], r["P3"]),
                 ("4 Turbine", r["T4"], r["P4"]), ("5 Exhaust", r["T5"], r["P0"])]
        st.html('<div class="parts">' + "".join(f"<div>{n}<b>{t:.0f} K</b>{p:.0f} kPa</div>" for n, t, p in parts) + "</div>"
                f'<div class="big"><b>{r["out"]:.2f}</b>{r["unit"]} &nbsp;<b>{r["eff"]:.1f}%</b>efficiency '
                f'&nbsp;<b>{r["fuel"]:.3f}</b>kg/s fuel</div>')
        for text in warnings(e, r):
            st.warning(text)
        b = r["bal"]
        st.html(f'<div class="big">Air in {r["m"]:.2f} kg/s · balance error: energy {abs(b["residual_pct"]):.1e}% · mass {abs(b["mass_residual"]):.1e} kg/s</div>')
        with st.expander("📈 Live plots: effect of pressure ratio"):
            xs = [e["pr"][0] + (e["pr"][2] - e["pr"][0]) * n / 20 for n in range(21)]
            ys = [compute(key, {**v, "pr": x}) for x in xs]
            for title, name in ((f"Output ({r['unit']})", "out"), ("Efficiency (%)", "eff")):
                st.line_chart({"Pressure ratio": xs, title: [y[name] for y in ys]}, x="Pressure ratio", y=title, height=200)
        if st.button("📐 Show the math", key="math"):
            math_window(r, v)
    with goal_box:
        if free:
            return
        if i is None:
            st.html('<div class="goal">🏆 All missions complete. Visit the Shop!</div>')
            return
        title, text, _, reward = MISSIONS[i]
        target, met = goal(key, i, r) if r else (0, False)
        with st.container(horizontal=True, vertical_alignment="center"):
            if r:
                st.html(f'<div class="goal">🎯 {title}: {text.format(target)}</div>')
    if met:
        with st.container(key="win"):
            st.html(f'<div class="big" style="font-size:22px">⭐⭐⭐<br><b style="font-size:54px">MISSION COMPLETE!</b><br>Congrats! You finished {title}.<br>Target met · efficiency {r["eff"]:.1f}% · fuel {r["fuel"]:.3f} kg/s · {len(warnings(e, r))} warning(s)</div>')
            st.button(f"🪙 COLLECT {reward} COINS", key="claim", on_click=claim, args=(i,))

def shop():
    st.html('<div class="hud">🛒 Engine Shop</div>')
    columns = st.columns(4)
    for n, (key, e) in enumerate(ENGINES.items()):
        with columns[n % 4].container(key=f"card_s{n}"):
            st.html(f'<div style="background:#141b34;border-radius:12px"><img style="width:100%" src="{picture(key)}"></div>'
                    f'<div style="text-align:center;font:800 17px sans-serif">{e["name"]}</div>')
            label = ("✔ Equipped" if key == s.engine else "Equip" if key in s.owned
                     else f"🪙 {e['price']}" if s.coins >= e["price"] else f"🔒 🪙 {e['price']}")
            st.button(label, key=f"buy_{key}", width="stretch", on_click=buy, args=(key,),
                      disabled=key == s.engine or (key not in s.owned and s.coins < e["price"]))

if "toast" in s:
    st.toast(s.pop("toast"), icon="💰")
    st.balloons()
top_bar()
{"missions": missions, "play": play, "shop": shop, "lab": lab, "formulas": formulas}[s.page]()
