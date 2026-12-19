"""Animated engine. Sizes and speeds come from continuity, A = m / (rho V), using the live results."""
import streamlit.components.v2 as components

JS = """
export default function({data:d, parentElement:root}){
 const c=root.querySelector('canvas'),g=c.getContext('2d');
 const st=root.flow||(root.flow={p:[],t:0,raf:0,acc:0}); cancelAnimationFrame(st.raf);
 const base=[62,40,32,40,34], h=d.A.map((a,i)=>Math.max(10,Math.min(112,base[i]*Math.sqrt(a/d.A0[i]))));
 const prof=[[80,h[0]*1.2],[180,h[0]],[380,h[1]],[460,h[2]],[540,h[2]],[620,h[3]],[760,h[4]]];
 const half=x=>{for(let i=1;i<prof.length;i++){const[a,r]=prof[i-1],[b,s]=prof[i];if(x<=b)return r+(s-r)*(Math.max(x,a)-a)/(b-a)}return h[4]};
 const temp=x=>x<180?d.T[0]:x<380?d.T[0]+(d.T[1]-d.T[0])*(x-180)/200:x<460?d.T[1]+(d.T[2]-d.T[1])*(x-380)/80:x<540?d.T[2]:x<620?d.T[2]+(d.T[3]-d.T[2])*(x-540)/80:d.T[4];
 const VX=[0,180,380,460,620,760,900], VV=[d.V[0],d.V[0],d.V[1],d.V[2],d.V[3],d.V[4],d.V[4]];
 const vel=x=>{for(let i=1;i<VX.length;i++)if(x<=VX[i])return VV[i-1]+(VV[i]-VV[i-1])*(x-VX[i-1])/(VX[i]-VX[i-1]);return VV[6]};
 const hue=T=>`hsl(${Math.max(0,210-(T-250)*.16)},95%,62%)`;
 if(!st.p.length)for(let i=0;i<160;i++)st.p.push({x:Math.random()*900,f:Math.random()*2-1,out:Math.random()<.4});
 function draw(){
  const run=!d.paused; if(run)st.t++; g.clearRect(0,0,900,260);
  g.beginPath(); for(const[x,r]of prof)g.lineTo(x,130-r-8); for(const[x,r]of [...prof].reverse())g.lineTo(x,130+r+8); g.closePath();
  g.fillStyle='#232a5c';g.fill();g.lineWidth=7;g.strokeStyle=d.color;g.stroke();
  const flame=22+45*d.heat+4*Math.sin(st.t/3), f=g.createRadialGradient(460,130,3,460,130,flame);
  f.addColorStop(0,'#fff7ae');f.addColorStop(.5,'#ff8a1f');f.addColorStop(1,'transparent');g.fillStyle=f;g.fillRect(380,50,160,160);
  g.fillStyle='#c7d2fe';g.fillRect(180,126,440,8);
  for(const[a,b,w]of[[195,375,.05+.3*d.squeeze],[555,615,.05+.3*d.squeeze]])
   for(let x=a;x<=b;x+=26){const hh=half(x)*Math.abs(Math.cos(st.t*w+x));g.fillRect(x-3,130-hh,6,2*hh)}
  if(d.kind=='fan'||d.kind=='prop'){const hh=(d.kind=='fan'?118:125)*Math.abs(Math.cos(st.t*.2));g.fillRect(64,130-hh,12,2*hh)}
  if(d.kind=='shaft'){g.fillRect(760,124,80,12);g.fillRect(836,100+28*Math.abs(Math.sin(st.t*.2)),22,60-56*Math.abs(Math.sin(st.t*.2)))}
  if(d.recup){g.strokeStyle='#fb923c';g.strokeRect(390,8,200,28);g.fillStyle='#fff';g.fillText('RECUPERATOR',450,26)}
  if(run){st.acc+=Math.min(3,.3*d.rel);while(st.acc>=1){st.acc--;st.p.push({x:0,f:Math.random()*2-1,out:Math.random()<.4})}}
  for(const q of st.p){
   const by=d.kind=='fan'&&q.out, sp=vel(q.x)*.025*(by?.7:1);
   if(run){q.x+=sp; q.f=Math.max(-1,Math.min(1,q.f+(Math.random()-.5)*.06*Math.sqrt(temp(q.x)/300)))}
   const hh=half(Math.max(80,q.x)), y=by?130+Math.sign(q.f)*(hh+14+12*Math.abs(q.f)):130+q.f*hh*.9;
   g.fillStyle=hue(by?d.T[0]:temp(q.x)); g.fillRect(q.x,y,3+sp*.6,3);
  }
  st.p=st.p.filter(q=>q.x<900);
  g.fillStyle='#fff';g.font='bold 13px sans-serif';
  g.fillText(`in ${d.V[0].toFixed(0)} m/s · ${d.A[0].toFixed(2)} m²`,10,22);g.fillText(`out ${d.V[4].toFixed(0)} m/s · ${d.A[4].toFixed(2)} m²`,700,22);
  if(run)st.raf=requestAnimationFrame(draw);
 }
 draw(); return()=>cancelAnimationFrame(st.raf);
}"""

_view = components.component("engine_flow", html='<canvas width="900" height="260"></canvas>',
                             css="canvas{width:100%;background:#0e1233;border-radius:18px}", js=JS)

def engine_view(e, v, r, paused, r0):
    share = lambda x, r_: max(0, min(1, (x - r_[0]) / (r_[2] - r_[0])))
    _view(key="flow", data=dict(
        paused=paused, rel=r["m"] / r0["m"], A=r["A"], A0=r0["A"], V=r["V"], squeeze=share(v["pr"], e["pr"]),
        heat=share(v["t3"], e["t3"]), T=[r[k] for k in ("T1", "T2", "T3", "T4", "T5")],
        color=e["color"], kind=e["kind"], recup=bool(e["recup"])))
