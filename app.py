import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Heritage Quest", page_icon="🕹️", layout="centered")
st.title("🕹️ Heritage Quest – Kelantan Edition")
st.caption("Walk the map, answer the clues, earn stamps and a high score!")

HTML = """
<style>
body{margin:0;background:#0d3b32;font-family:'Courier New',monospace;text-align:center}
canvas{width:100%;max-width:720px;image-rendering:pixelated;border:4px solid #d9a93a;box-sizing:border-box;background:#efe3c2;touch-action:none}
#pad{display:grid;grid-template-columns:repeat(3,56px);gap:4px;justify-content:center;margin:8px 0}
#pad button{height:48px;font-size:22px;background:#d9a93a;color:#0d3b32;border:0;border-bottom:4px solid #b88a1d;font-weight:bold}
</style>

<canvas id="c" width="480" height="340"></canvas>

<div id="pad">
<i></i><button data-k="up">▲</button><i></i>
<button data-k="left">◀</button>
<button data-k="down">▼</button>
<button data-k="right">▶</button>
</div>

<script>
const cv=document.getElementById('c'),g=cv.getContext('2d'),W=480,H=340;
const G='#0d3b32',GD='#d9a93a',BR='#4a2f1b',CR='#f7edd6',RD='#8f2d1a';

const L=[
{n:'Muzium Negeri',i:'🏛️',x:140,y:120,q:'The state museum was opened as a museum in which year?',a:['1990','1960','2005']},
{n:'Pasar Siti Khadijah',i:'🧺',x:500,y:200,q:'The central market is famous for which traders?',a:['Women traders','Fishermen','Goldsmiths']},
{n:'Street Art KB',i:'🎨',x:300,y:290,q:'Which street is the mural hotspot?',a:["Jalan Dato' Pati",'Jalan Tun Razak','Jalan Bayam']},
{n:'Kampung Kraftangan',i:'🧵',x:690,y:360,q:'What is the iconic Kelantan moon kite called?',a:['Wau bulan','Layang-layang','Gasing']},
{n:'Nasi Ulam Kampung',i:'🍚',x:150,y:440,q:'What does "ulam" mean?',a:['Fresh herbs & raw veg','Fried fish','Sweet cake']},
{n:'Masjid Kampung Laut',i:'🕌',x:330,y:505,q:'Why was the timber mosque moved once?',a:['To protect from floods','For a new road','To be near market']}
].map(l=>({...l,x:l.x*.52+10,y:l.y*.52+48}));

let fx,st,sc,lives,nxt,p,clouds,k={},q,inv,msg,mt;

function mkfx(){
const C=[GD,RD,'#ff6b5a','#9fc0b4','#fff'],r=Math.random;
fx={
b:[...Array(14)].map(()=>({x:r()*W,y:H+r()*250,v:.6+r(),c:C[Math.floor(r()*4)],ph:r()*6})),
f:[...Array(60)].map(()=>({x:r()*W,y:r()*H,v:1+r()*1.5,c:C[Math.floor(r()*5)],ph:r()*6}))
}
}

// WINNER RANKING SYSTEM
function getWinnerTitle(score){
if(score>=0 && score<=300){
return 'HERITAGE EXPLORER!';
}
else if(score>=400 && score<=500){
return 'CULTURAL SEEKER!!';
}
else if(score===600){
return 'KELANTAN HERITAGE CHAMPION!!!';
}
return 'HERITAGE EXPLORER!';
}

// FINISH GAME: SHOW ACHIEVEMENT REGARDLESS OF HOW THE PLAYER FINISHES
function finishGame(){
st='result';
fx=null;
}

function reset(){
fx=null;
st='title';
sc=0;
lives=3;
nxt=0;
inv=0;
msg='';
p={x:30,y:60};

clouds=[0,1,2].map(i=>({
x:120+i*130,
y:90+i*70,
vx:(i%2?1:-1)*(.8+i*.3),
vy:(i%2?-1:1)*.7
}));
}

reset();

function beep(f,d=.1){
try{
const a=new(window.AudioContext||window.webkitAudioContext)(),
o=a.createOscillator(),v=a.createGain();
o.type='square';
o.frequency.value=f;
v.gain.value=.05;
o.connect(v);
v.connect(a.destination);
o.start();
o.stop(a.currentTime+d)
}catch(e){}
}

function hurt(){
lives--;
inv=90;
p={x:30,y:60};
beep(120,.3);
if(lives<=0)finishGame();
}

function ask(l){
const o=l.a.map((t,i)=>({t,c:i==0}));
o.sort(()=>Math.random()-.5);
q={l,o};
st='quiz';
}

function answer(i){
if(st!='quiz'||!q.o[i])return;
const ok=q.o[i].c;

if(ok){
sc+=100;
beep(880,.2);
msg='✔ Correct! +100'
}else{
lives--;
beep(150,.3);
msg='✘ Answer: '+q.l.a[0]
}

mt=120;
nxt++;

if(lives<=0){
finishGame();
}else if(nxt>=L.length){
finishGame();
}else{
st='play';
}
}

function update(){
if(st!='play')return;

let dx=(k.right?1:0)-(k.left?1:0),
dy=(k.down?1:0)-(k.up?1:0);

p.x=Math.max(8,Math.min(W-8,p.x+dx*2.2));
p.y=Math.max(40,Math.min(H-8,p.y+dy*2.2));

if(inv>0)inv--;

clouds.forEach(c=>{
c.x+=c.vx;
c.y+=c.vy;

if(c.x<14||c.x>W-14)c.vx*=-1;
if(c.y<50||c.y>H-14)c.vy*=-1;

if(!inv&&Math.hypot(c.x-p.x,c.y-p.y)<18)hurt()
});

const l=L[nxt];
if(l&&Math.hypot(l.x-p.x,l.y-p.y)<20)ask(l);

if(mt>0)mt--;
}

function T(s,x,y,sz=12,c=CR,a='center'){
g.font='bold '+sz+'px "Courier New"';
g.fillStyle=c;
g.textAlign=a;
g.fillText(s,x,y)
}

function wrap(s,x,y,w,sz){
let ln='';
s.split(' ').forEach(wd=>{
if((ln+wd).length*sz*.6>w){
T(ln,x,y,sz);
y+=sz+4;
ln=''
}
ln+=wd+' '
});
T(ln,x,y,sz)
}

function draw(){
g.fillStyle='#efe3c2';
g.fillRect(0,0,W,H);

g.fillStyle='#e3d5ae';
for(let x=0;x<W;x+=16)
for(let y=32;y<H;y+=16)
g.fillRect(x,y,2,2);

g.fillStyle='#fff9ea';
g.fillRect(0,100,W,8);
g.fillRect(0,215,W,6);
g.fillRect(112,32,8,H);
g.fillRect(320,32,6,H);

g.fillStyle='#9fc0b4';
g.fillRect(W-26,32,26,H);

g.strokeStyle=RD;
g.setLineDash([6,6]);
g.beginPath();
L.forEach((l,i)=>i?g.lineTo(l.x,l.y):g.moveTo(l.x,l.y));
g.stroke();
g.setLineDash([]);

L.forEach((l,i)=>{
const d=i<nxt,n=i==nxt;
g.fillStyle=d?GD:n?RD:G;
const r=n&&Math.floor(Date.now()/300)%2?3:0;
g.fillRect(l.x-15-r,l.y-15-r,30+2*r,30+2*r);
g.strokeStyle='#fff';
g.lineWidth=2;
g.strokeRect(l.x-15-r,l.y-15-r,30+2*r,30+2*r);
g.font='18px serif';
g.textAlign='center';
g.fillStyle='#000';
g.fillText(d?'✓':l.i,l.x,l.y+7);
T(i+1+'',l.x-19,l.y-17,10,BR)
});

clouds.forEach(c=>{
g.font='24px serif';
g.textAlign='center';
g.fillText('🌧️',c.x,c.y+8)
});

if(!inv||Math.floor(Date.now()/80)%2){
g.fillStyle=GD;
g.fillRect(p.x-7,p.y-11,14,5);
g.fillStyle='#e8b98a';
g.fillRect(p.x-6,p.y-6,12,7);
g.fillStyle=G;
g.fillRect(p.x-7,p.y+1,14,9);
g.fillStyle=BR;
g.fillRect(p.x-6,p.y+10,5,4);
g.fillRect(p.x+1,p.y+10,5,4)
}

g.fillStyle=BR;
g.fillRect(0,0,W,30);
g.fillStyle=GD;
g.fillRect(0,30,W,2);

T('SCORE '+String(sc).padStart(4,'0'),8,20,13,GD,'left');
T('LIVES '+'♥'.repeat(Math.max(lives,0)),W/2,20,13,'#ff6b5a');
T('STAMPS '+Math.floor(nxt/2)+'/3',W-8,20,13,GD,'right');

if(st=='play'){
const l=L[nxt];
T('NEXT: '+l.n,W/2,H-6,11,BR);
if(mt>0)T(msg,W/2,60,14,RD)
}

if(st=='title'||st=='over'||st=='result'||st=='quiz'){
g.fillStyle='rgba(13,59,50,.93)';
g.fillRect(20,50,W-40,H-80);
g.strokeStyle=GD;
g.lineWidth=3;
g.strokeRect(20,50,W-40,H-80)
}

if(st=='title'){
T('HERITAGE QUEST',W/2,100,26,GD);
T('KELANTAN EDITION',W/2,122,12);
T('Visit all 6 stops in order.',W/2,160,12);
T('Answer clues, dodge the rain 🌧️',W/2,180,12);
T('2 places = 1 stamp',W/2,200,12);
T('Arrows/WASD or D-pad to move',W/2,222,11,GD);
if(Math.floor(Date.now()/500)%2)
T('▶ PRESS ENTER / TAP TO START',W/2,262,13,'#fff')
}

if(st=='quiz'){
T(q.l.i+' '+q.l.n,W/2,78,15,GD);
wrap(q.l.q,W/2,104,380,13);

q.o.forEach((o,i)=>{
g.fillStyle=G;
g.fillRect(50,150+i*40,W-100,32);
g.strokeStyle=GD;
g.lineWidth=2;
g.strokeRect(50,150+i*40,W-100,32);
T((i+1)+'. '+o.t,W/2,171+i*40,13)
})
}

// GAME OVER RESULT WITH ACHIEVEMENT
if(st=='result'){
if(!fx)mkfx();

fx.f.forEach(c=>{
c.y+=c.v;
c.x+=Math.sin(c.ph+=.05);
if(c.y>H)c.y=32;
g.fillStyle=c.c;
g.fillRect(c.x,c.y,5,5)
});

fx.b.forEach(b=>{
b.y-=b.v;
b.x+=Math.sin(b.ph+=.03)*.5;
if(b.y<-40)b.y=H+20;
g.fillStyle=b.c;
g.fillRect(b.x-8,b.y-10,16,20);
g.fillRect(b.x-5,b.y-13,10,3);
g.fillRect(b.x-5,b.y+10,10,3);
g.fillStyle='#fff';
g.fillRect(b.x-5,b.y-7,3,5);
g.fillStyle=CR;
g.fillRect(b.x,b.y+13,1,16)
});

const winner=getWinnerTitle(sc);

T('🎉 GAME COMPLETED! 🎉',W/2,85,19,GD);
T('Your Heritage Hunt results',W/2,115,12);

T('FINAL SCORE',W/2,150,13,CR);
T(String(sc)+' / 600',W/2,180,30,'#fff');

T('YOUR ACHIEVEMENT:',W/2,215,11,GD);

T(winner,W/2,242,winner.length>25?10:13,'#fff');

T('Stops completed: '+nxt+'/6',W/2,270,11,CR);
T('Tap / ENTER to play again',W/2,300,11,GD);
}
}

function loop(){
update();
draw();
requestAnimationFrame(loop)
}
loop();

function go(){
if(st=='title'){
st='play';
}else if(st=='result'||st=='over'){
reset();
st='play';
}
}

const km={
ArrowUp:'up',w:'up',
ArrowDown:'down',s:'down',
ArrowLeft:'left',a:'left',
ArrowRight:'right',d:'right'
};

onkeydown=e=>{
if(km[e.key]){
k[km[e.key]]=1;
e.preventDefault()
}
if(e.key=='Enter')go();
if('123'.includes(e.key))answer(+e.key-1)
};

onkeyup=e=>{
if(km[e.key])k[km[e.key]]=0
};

document.querySelectorAll('#pad button').forEach(b=>{
const s=v=>e=>{
e.preventDefault();
k[b.dataset.k]=v
};
b.onpointerdown=s(1);
b.onpointerup=b.onpointerleave=s(0);
b.onclick=go
});

cv.onpointerdown=e=>{
const r=cv.getBoundingClientRect(),
y=(e.clientY-r.top)*H/r.height;

if(st=='quiz'){
const i=Math.floor((y-150)/40);
if(i>=0&&i<3)answer(i)
}else go()
};
</script>
"""

components.html(HTML, height=620)

st.markdown("**Tip:** 2 locations = 1 stamp, just like the Heritage Hunt map!")
