"""Animated engine: redraws to match the sliders."""
import streamlit.components.v2 as components

JS = """
export default function({data:d, parentElement:root}){
 const c=root.querySelector('canvas'),g=c.getContext('2d');
 const st=root.flow||(root.flow={p:[],t:0,raf:0}); cancelAnimationFrame(st.raf);
 const mouth=30+75*d.air, exit=28+22*d.air;
 const prof=[[80,mouth],[180,mouth*.95],[380,34],[440,58],[540,54],[620,62],[760,exit]];
 const half=x=>{for(let i=1;i<prof.length;i++){const[a,r]=prof[i-1],[b,s]=prof[i];if(x<=b)return r+(s-r)*(x-a)/(b-a)}return exit};
 const temp=x=>x<180?d.T[0]:x<380?d.T[0]+(d.T[1]-d.T[0])*(x-180)/200:x<460?d.T[1]+(d.T[2]-d.T[1])*(x-380)/80:x<540?d.T[2]:x<620?d.T[2]+(d.T[3]-d.T[2])*(x-540)/80:d.T[4];
 const hue=T=>`hsl(${Math.max(0,210-(T-250)*.16)},95%,62%)`;
 function draw(){
  if(!d.paused)st.t++; g.clearRect(0,0,900,260);
  g.beginPath(); for(const[x,r]of prof)g.lineTo(x,130-r-8); for(const[x,r]of [...prof].reverse())g.lineTo(x,130+r+8); g.closePath();
  g.fillStyle='#232a5c';g.fill();g.lineWidth=7;g.strokeStyle=d.color;g.stroke();
  const flame=25+40*d.heat+4*Math.sin(st.t/3);
  const f=g.createRadialGradient(460,130,3,460,130,flame);f.addColorStop(0,'#fff7ae');f.addColorStop(.5,'#ff8a1f');f.addColorStop(1,'transparent');
  g.fillStyle=f;g.fillRect(380,60,160,140);
  g.fillStyle='#c7d2fe';g.fillRect(180,126,440,8);
  for(const[from,to,speed]of[[195,375,.08+.3*d.squeeze],[555,615,.08+.3*d.heat]])
   for(let x=from;x<=to;x+=26){const h=half(x)*Math.abs(Math.cos(st.t*speed+x));g.fillRect(x-3,130-h,6,2*h)}
  if(d.kind=='fan'||d.kind=='prop'){const h=(d.kind=='fan'?118:125)*Math.abs(Math.cos(st.t*.2));g.fillRect(64,130-h,12,2*h)}
  if(d.kind=='shaft'){g.fillRect(760,124,80,12);g.fillRect(836,100+28*Math.abs(Math.sin(st.t*.2)),22,60-56*Math.abs(Math.sin(st.t*.2)))}
  if(d.recup){g.strokeStyle='#fb923c';g.strokeRect(390,8,200,28);g.fillStyle='#fff';g.fillText('RECUPERATOR',450,26)}
  const want=Math.round((40+220*d.air)*d.dens);
  while(st.p.length<want)st.p.push({x:Math.random()*900,y:Math.random()*2-1,out:Math.random()<.45});
  st.p.length=want;
  for(const q of st.p){
   const bypass=d.kind=='fan'&&q.out;
   let v=1.2+4*d.speed+2*d.air; if(q.x>180&&q.x<620)v*=.7; if(q.x>620&&!bypass)v*=1+2.2*d.jet;
   if(!d.paused)q.x+=v; if(q.x>900){q.x=0;q.y=Math.random()*2-1}
   const y=130+q.y*(bypass?0:half(Math.max(80,q.x))*.9)+(bypass?Math.sign(q.y)*(half(Math.max(80,q.x))+14+12*Math.abs(q.y)):0);
   g.fillStyle=hue(bypass?d.T[0]:temp(q.x)); g.fillRect(q.x,y,4+v,3);
  }
  if(!d.paused)st.raf=requestAnimationFrame(draw);
 }
 draw(); return()=>cancelAnimationFrame(st.raf);
}"""

_view = components.component("engine_flow", html='<canvas width="900" height="260"></canvas>',
                             css="canvas{width:100%;background:#0e1233;border-radius:18px}", js=JS)

def engine_view(e, v, r, paused=False):
    share = lambda x, r_: max(0, min(1, (x - r_[0]) / (r_[2] - r_[0])))
    _view(key="flow", data=dict(
        paused=paused, dens=r["m"] / v["m"],
        air=share(v["m"], e["m"]), squeeze=share(v["pr"], e["pr"]), heat=share(v["t3"], e["t3"]),
        speed=v["speed"] / 260, jet=.15 if e["kind"] == "shaft" else share(v["t3"], e["t3"]),
        T=[r[k] for k in ("T1", "T2", "T3", "T4", "T5")], color=e["color"], kind=e["kind"], recup=bool(e["recup"])))
