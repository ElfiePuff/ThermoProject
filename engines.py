"""Engines sold in the shop: settings, math and artwork."""
import base64
from math import sqrt
from cycle import run_engine_cycle

def E(name, price, color, kind, pr, t3, m, ec=.85, et=.88, recup=0.0):
    return dict(name=name, price=price, color=color, kind=kind, pr=pr, t3=t3, m=m, ec=ec, et=et, recup=recup)

# pr, t3, m are (lowest, starting, highest)
ENGINES = {
    "turbojet": E("Turbojet", 0, "#38bdf8", "jet", (4, 10, 30), (1100, 1400, 1800), (5, 20, 80)),
    "micro": E("Microturbine", 150, "#a3e635", "shaft", (2, 4, 6), (900, 1150, 1300), (.2, 1, 3), .80, .85, .85),
    "radial": E("Radial Gas Turbine", 250, "#f472b6", "shaft", (2, 5, 9), (900, 1200, 1400), (.5, 4, 12), .79, .84),
    "turboprop": E("Turboprop", 350, "#fbbf24", "prop", (4, 12, 22), (1100, 1350, 1600), (3, 10, 30)),
    "turboshaft": E("Turboshaft", 450, "#fb923c", "shaft", (4, 14, 22), (1100, 1450, 1700), (2, 6, 20)),
    "turbofan": E("Turbofan", 650, "#818cf8", "fan", (10, 28, 45), (1300, 1600, 1900), (20, 60, 150), .88, .90),
    "aero": E("Aero-derivative", 850, "#2dd4bf", "shaft", (15, 28, 42), (1300, 1600, 1800), (30, 90, 160), .88, .90),
    "heavy": E("Heavy-Duty Industrial", 1100, "#f87171", "shaft", (8, 17, 25), (1300, 1650, 1850), (100, 400, 700), .88, .90),
}

def compute(key, v):
    e = ENGINES[key]
    T0 = 288.15 - 6.5 * v["alt"]
    P0 = 101.325 * (T0 / 288.15) ** 5.256
    V = v.get("speed", 0.0)
    m = v["m"] * (P0 / T0) / (101.325 / 288.15)  # thinner air means less mass
    r = run_engine_cycle(T0=T0, P0=P0, V0=V, pr=v["pr"], T3=v["t3"], eta_c=e["ec"], eta_t=e["et"],
                         eta_n=.95, mdot=m, fully_expanded=False)
    st = [(x["T"], x["P"]) for x in r["stations"]]
    T4, P4 = st[4]
    fuel = r["m_fuel"]
    spare = m * 1.005 * e["et"] * T4 * max(0, 1 - (P0 / P4) ** (2 / 7))  # kW left after compressor
    if e["kind"] == "jet":
        out, unit, eff, exit_T = r["F_kN"], "kN thrust", r["eta_th"] * 100, st[5][0]
    elif e["kind"] == "fan":
        bypass = 6
        vf = sqrt(V**2 + 2 * .75 * .85 * spare * 1000 / (bypass * m))
        vc = sqrt(V**2 + 2 * .25 * .95 * spare * 1000 / m)
        out, unit = (m * (vc - V) + bypass * m * (vf - V)) / 1000, "kN thrust"
        eff = .5 * m * (vc**2 - V**2 + bypass * (vf**2 - V**2)) / (fuel * 43e6) * 100
        exit_T = T4 - spare / (m * 1.005)
    else:
        exit_T = T4 - spare / (m * 1.005)
        if e["recup"]:  # exhaust preheats the air, so less fuel is burned
            saved = e["recup"] * max(0, exit_T - st[2][0]) / (v["t3"] - st[2][0])
            fuel *= 1 - saved
        eff = spare * .98 / (fuel * 43000) * 100
        if e["kind"] == "prop":
            out, unit = .8 * spare / max(V, 80), "kN thrust"
        else:
            out, unit = spare * .98 / 1000, "MW power"
    ve = out * 1000 / m + V if e["kind"] == "jet" else vc if e["kind"] == "fan" else 100.0
    speeds = [v.get("vin", 150.0), 100.0, 90.0, 200.0, ve]              # m/s at stations 1 to 5
    dens = [P / (.287 * T) for T, P in (st[1], st[2], st[3], st[4], (exit_T, P0))]   # kg/m3
    areas = [m / (rho * u) for rho, u in zip(dens, speeds)]            # continuity: A = m / (rho V)
    return dict(m=m, A=areas, V=speeds, bal=r["balance"], T1=st[1][0], P1=st[1][1], T2=st[2][0], P2=st[2][1], T3=st[3][0], P3=st[3][1],
                T4=T4, P4=P4, T5=exit_T, P0=P0, fuel=fuel, out=out, unit=unit, eff=eff)

def picture(key):
    e = ENGINES[key]
    c, kind = e["color"], e["kind"]
    blades = "".join(f'<path class="s" d="M{x} {62+i*5}V{178-i*5}"/>' for i, x in enumerate(range(150, 270, 20)))
    turbine = "".join(f'<path class="s" d="M{x} {80-i*8}V{160+i*8}"/>' for i, x in enumerate(range(400, 460, 20)))
    extra = {
        "fan": f'<ellipse cx="115" cy="120" rx="24" ry="105" fill="none" stroke="{c}" stroke-width="10"/>'
               '<path class="s" d="M115 20V220"/>',
        "prop": '<path class="s" d="M85 5V235" style="stroke-width:14"/><path d="M85 100L55 120L85 140Z" fill="#fff"/>',
        "shaft": '<rect x="500" y="108" width="80" height="24" fill="#cbd5e1"/><circle cx="580" cy="120" r="26" fill="#64748b"/>',
    }.get(kind, "")
    if e["recup"]:
        extra += f'<rect x="240" y="4" width="170" height="34" rx="8" fill="{c}"/><text x="325" y="27" text-anchor="middle">recuperator</text>'
    if key == "radial":
        blades = f'<circle cx="205" cy="120" r="55" fill="none" class="s"/><path class="s" d="M150 120H260M205 65V175M166 81L244 159M244 81L166 159"/>'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 240"><style>.s{{stroke:#e2e8f0;stroke-width:8;'
           'animation:b .35s linear infinite alternate}@keyframes b{to{opacity:.25}}.a{stroke-dasharray:14 22;'
           'animation:f .8s linear infinite}@keyframes f{to{stroke-dashoffset:-36}}text{font:18px sans-serif}</style>'
           f'<path d="M110 45Q300 25 470 65L520 85V155L470 175Q300 215 110 195Z" fill="#334155" stroke="{c}" stroke-width="6"/>'
           '<ellipse cx="325" cy="120" rx="55" ry="55" fill="#f97316" class="s"/><ellipse cx="325" cy="120" rx="28" ry="30" fill="#fde047"/>'
           f'{blades}{turbine}{extra}<path class="a" d="M0 95H100M0 145H100M525 105H600M525 135H600" stroke="{c}" stroke-width="5"/></svg>')
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()
