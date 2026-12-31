/* Bugigol: física e regras, sem nada de tela.
   Só usa + - * / e raiz quadrada na simulação, para dar o mesmo resultado em qualquer aparelho. */
const W=1200,H=720,DT=1/120,MAXV=1350,MAXT=6,BR=17,CR=46,AIM=240;
const CORNERS=[[0,0],[W,0],[0,H],[W,H]];
// r raio, m massa, v velocidade máxima, e quique, wl quique na borda, a meio lado (só o Gelo), h altura
const TYPES={
  sal:{nome:'Saleiro',dica:'Pesado e lento. Segura o gol e empurra todo mundo.',r:34,m:2.1,v:.78,e:.88,wl:.7,a:0,h:58},
  man:{nome:'Manteiga',dica:'Leve e escorregadia. Chega primeiro, mas é fácil de empurrar.',r:27,m:.65,v:1.18,e:.88,wl:.75,a:0,h:19},
  tpa:{nome:'Tampa',dica:'Borda de silicone: quica muito. Boa para tabelas.',r:31,m:1,v:1,e:1.1,wl:1,a:0,h:21},
  gel:{nome:'Gelo',dica:'Cubo de gelo. Gira, rebate torto e bagunça a defesa.',r:33,m:1.1,v:.96,e:.9,wl:.75,a:27,h:44}};
const KINDS=Object.keys(TYPES);
// posições desenhadas num campo de 1000 por 600 e esticadas para o tamanho atual
const FORMS={
  equ:{nome:'Equilibrada',p:[[75,300],[250,150],[250,450],[390,300]],l:['Gol','Meio','Meio','Ataque']},
  ret:{nome:'Retranca',p:[[75,300],[200,185],[200,415],[395,300]],l:['Gol','Zaga','Zaga','Ataque']},
  ata:{nome:'Ofensiva',p:[[75,300],[230,300],[365,165],[365,435]],l:['Gol','Meio','Ataque','Ataque']}};
const POW={
  mel:{nome:'Grude',faz:'Mancha que gruda quem passar, até a bola.',como:'toque no campo para derramar'},
  ven:{nome:'Vento',faz:'Sopra um corredor de vento que empurra quem estiver na frente. A bola voa mais.',como:'ponha no campo e puxe para trás'},
  fer:{nome:'Crescer',faz:'Um boneco seu cresce e fica mais pesado.',como:'toque num boneco seu'},
  ima:{nome:'Magnético',faz:'Um boneco seu puxa a bola que estiver por perto.',como:'toque num boneco seu'}};
for(const f of Object.values(FORMS))f.p=f.p.map(([x,y])=>[x*W/1000,y*H/600]);
const PK=Object.keys(POW),MEL=74,IMA=300,VEN=75,TV=1.6,TI=2.5;

function mk(k,t,x,y){const T=TYPES[k];return {k,t,x,y,vx:0,vy:0,r:T.r,m:T.m,e:T.e,wl:T.wl,a:T.a,c:1,s:0,w:0}}
function kickoff(team,form){
  const b=[];
  for(const t of [0,1])FORMS[form[t]].p.forEach(([x,y],i)=>b.push(mk(team[t][i],t,t?W-x:x,y)));
  b.push({k:'',t:-1,x:W/2,y:H/2,vx:0,vy:0,r:BR,m:.12,e:0,wl:.75,a:0,c:1,s:0,w:0});return b;
}
const copy=b=>b.map(o=>({...o}));
const still=b=>b.every(o=>o.vx===0&&o.vy===0&&o.w===0);
function rest(b){ // fim da rodada: tudo parado e no tamanho normal
  return b.map(o=>o.t<0?{...o,vx:0,vy:0,w:0}:{...o,vx:0,vy:0,w:0,r:TYPES[o.k].r,m:TYPES[o.k].m,a:TYPES[o.k].a});
}
const spin=o=>o.a?6/(4*o.a*o.a*o.m):0; // facilidade de girar: só o Gelo gira
function push(p,q,nx,ny,d,X,Y,e,fixed){ // choque no ponto X,Y; n aponta de p para q; q pode ser fixo
  const ip=1/p.m,iq=fixed?0:1/q.m,M=ip+iq;
  p.x-=nx*d*ip/M;p.y-=ny*d*ip/M;if(!fixed){q.x+=nx*d*iq/M;q.y+=ny*d*iq/M}
  const ax=X-p.x,ay=Y-p.y,bx=X-q.x,by=Y-q.y,sp=spin(p),sq=fixed?0:spin(q);
  const v=(q.vx-q.w*by-p.vx+p.w*ay)*nx+(q.vy+q.w*bx-p.vy-p.w*ax)*ny;if(v>=0)return;
  const ca=ax*ny-ay*nx,cb=bx*ny-by*nx,j=-(1+e)*v/(M+ca*ca*sp+cb*cb*sq);
  p.vx-=j*ip*nx;p.vy-=j*ip*ny;p.w-=j*ca*sp;
  if(!fixed){q.vx+=j*iq*nx;q.vy+=j*iq*ny;q.w+=j*cb*sq}
}
function touch(p,q,e,fixed){
  const dx=q.x-p.x,dy=q.y-p.y,d2=dx*dx+dy*dy,far=(p.a?p.a*1.415:p.r)+(q.a?q.a*1.415:q.r);
  if(d2>=far*far||d2===0)return;
  if(p.a||q.a){ // quadrado contra círculo; dois Gelos: o segundo conta como círculo
    const A=p.a?p:q,B=p.a?q:p,R=B.a?B.a*1.1:B.r,sg=p.a?1:-1,ex=B.x-A.x,ey=B.y-A.y;
    const lx=ex*A.c+ey*A.s,ly=ey*A.c-ex*A.s,cx=Math.max(-A.a,Math.min(A.a,lx)),cy=Math.max(-A.a,Math.min(A.a,ly));
    let nx=lx-cx,ny=ly-cy,d=Math.sqrt(nx*nx+ny*ny),dep;
    if(d>=R)return;
    if(d>0){nx/=d;ny/=d;dep=R-d}
    else if(Math.abs(lx)>Math.abs(ly)){nx=lx<0?-1:1;ny=0;dep=R+A.a-Math.abs(lx)}
    else{ny=ly<0?-1:1;nx=0;dep=R+A.a-Math.abs(ly)}
    const gx=nx*A.c-ny*A.s,gy=ny*A.c+nx*A.s,X=A.x+cx*A.c-cy*A.s,Y=A.y+cy*A.c+cx*A.s;
    return push(p,q,gx*sg,gy*sg,dep,X,Y,e,fixed);
  }
  const d=Math.sqrt(d2),nx=dx/d,ny=dy/d;push(p,q,nx,ny,p.r+q.r-d,p.x+nx*p.r,p.y+ny*p.r,e,fixed);
}
function wall(o,nx,ny,dist){ // borda reta; dist = distância do centro até ela
  let X=o.x+nx*o.r,Y=o.y+ny*o.r,dep=o.r-dist;
  if(o.a){dep=-1e9;for(const i of [-1,1])for(const j of [-1,1]){
    const x=(i*o.c-j*o.s)*o.a,y=(j*o.c+i*o.s)*o.a,d=x*nx+y*ny-dist;if(d>dep){dep=d;X=o.x+x;Y=o.y+y}}}
  if(dep>0)push(o,{x:X,y:Y,vx:0,vy:0,w:0},nx,ny,dep,X,Y,o.wl,true);
}
const fix=(x,y,r)=>({x,y,r,a:0,vx:0,vy:0,w:0});
const CUSH=CORNERS.map(([x,y])=>fix(x,y,CR));

/* Mundo de uma rodada. use[t] = poder escolhido: {k,slot,x,y | x,y,dx,dy | i}; dx,dy = direção do vento, de tamanho 1 */
function newWorld(g,aims,use){
  const w={b:copy(g.b),half:goalHalf(g.round),fx:[],items:g.items.map(o=>({...o})),inv:g.inv.map(v=>[...v]),t:0,n:0,min:0};
  [0,1].forEach(t=>{const u=use&&use[t];if(!u)return;w.fx.push(u);w.inv[t].splice(u.slot,1);
    if(u.k==='fer'){const o=w.b[u.i];o.r*=1.4;o.a*=1.4;o.m*=2.4}
    if(u.k==='ven')w.min=Math.max(w.min,TV);if(u.k==='ima')w.min=Math.max(w.min,TI)});
  aims.forEach((a,i)=>{if(a){const o=w.b[i],v=MAXV*TYPES[o.k].v/AIM;o.vx=a[0]*v;o.vy=a[1]*v}});
  return w;
}
function step(w){ // devolve o time que marcou, ou -1
  const b=w.b,ball=b[8],g0=H/2-w.half,g1=H/2+w.half;w.t+=DT;const odd=w.n++%2; // alterna a ordem dos times a cada passo, para nenhum ter vantagem
  for(const f of w.fx){
    if(f.k==='ven'&&w.t<TV)for(const o of b){const u=o.x-f.x,v=o.y-f.y;if(u*f.dx+v*f.dy<0||Math.abs(u*f.dy-v*f.dx)>VEN)continue;const a=620/(.5+o.m)*DT;o.vx+=f.dx*a;o.vy+=f.dy*a}
    if(f.k==='ima'&&w.t<TI){const o=b[f.i],dx=o.x-ball.x,dy=o.y-ball.y,d=Math.sqrt(dx*dx+dy*dy);
      if(d<IMA&&d>o.r+BR+4){const a=(300+1300*(1-d/IMA))*DT/d;ball.vx+=dx*a;ball.vy+=dy*a}}
    if(f.k==='mel')for(const o of b){const dx=o.x-f.x,dy=o.y-f.y;if(dx*dx+dy*dy<MEL*MEL){const n=1-7*DT;o.vx*=n;o.vy*=n;o.w*=n}}
  }
  for(const o of b){
    o.x+=o.vx*DT;o.y+=o.vy*DT;
    const s=Math.sqrt(o.vx*o.vx+o.vy*o.vy);
    if(s>0){const n=Math.max(0,s-(s*1.15+70)*DT);o.vx*=n/s;o.vy*=n/s}
    if(o.w){const c=o.c-o.s*o.w*DT,z=o.s+o.c*o.w*DT,n=Math.sqrt(c*c+z*z);o.c=c/n;o.s=z/n;
      const a=Math.abs(o.w),q=Math.max(0,a-(a*1.6+1.2)*DT);o.w*=q/a}
  }
  for(let u=0;u<8;u++){const i=odd?(u+4)%8:u;
    for(let z=u+1;z<8;z++){const j=odd?(z+4)%8:z;touch(b[i],b[j],Math.max(b[i].e,b[j].e))}
    touch(b[i],ball,.56)} // bola leve: quique .56
  for(let u=0;u<9;u++){const o=b[u===8?8:odd?(u+4)%8:u];
    const isBall=o.t<0,mouth=isBall&&o.y>g0&&o.y<g1;
    if(!mouth||o.x>o.r&&o.x<W-o.r)for(const q of CUSH)touch(o,q,1.05,true);
    if(isBall)for(const x of [0,W]){touch(o,fix(x,g0,5),.7,true);touch(o,fix(x,g1,5),.7,true)}
    if(mouth){if(o.x<-o.r)return 1;if(o.x>W+o.r)return 0}
    else{wall(o,-1,0,o.x);wall(o,1,0,W-o.x)}
    wall(o,0,-1,o.y);wall(o,0,1,H-o.y);
    if(!isBall)for(let n=w.items.length;n--;){const q=w.items[n],dx=o.x-q.x,dy=o.y-q.y,R=o.r+20;
      if(dx*dx+dy*dy<R*R&&w.inv[o.t].length<2){w.inv[o.t].push(q.k);w.items.splice(n,1)}}
  }
  return -1;
}
const ended=w=>w.t>=MAXT||w.t>=w.min&&still(w.b);
function simulate(g,aims,use){const w=newWorld(g,aims,use);let r=-1;while(r<0&&!ended(w))r=step(w);return {w,g:r}}
const goalHalf=r=>108+(r>20?(Math.min(r,25)-20)*28:0); // cresce até a rodada 25 e para
function clampAim(dx,dy){const d=Math.sqrt(dx*dx+dy*dy);return d>AIM?[dx/d*AIM,dy/d*AIM]:[dx,dy]}
function dropItem(g,rnd=Math.random){ // um poder a cada 3 rodadas, sempre na linha do meio, à mesma distância dos dois times
  if(g.round%3||g.items.length>1)return;
  let best=H/2,top=-1;for(let n=0;n<12;n++){const y=80+rnd()*(H-160);let d=1e9;for(const o of [...g.b,...g.items]){const a=o.x-W/2,b=o.y-y;d=Math.min(d,Math.sqrt(a*a+b*b))}if(d>top){top=d;best=y}if(d>95)break}
  g.items.push({k:PK[Math.floor(rnd()*4)],x:W/2,y:best});
}
function seeded(a){return ()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return ((t^t>>>14)>>>0)/4294967296}} // sorteio igual nos dois aparelhos
function mark(g){ // resumo da posição: se os dois aparelhos não baterem, a partida para em vez de seguir errada
  let h=7;const t=JSON.stringify([g.b.map(o=>[o.x,o.y,o.c]),g.score,g.items,g.inv]);for(let i=0;i<t.length;i++)h=Math.imul(h,31)+t.charCodeAt(i)|0;return g.round+':'+(h>>>0).toString(36);
}
const inside=(x,y)=>({x:Math.max(30,Math.min(W-30,x)),y:Math.max(30,Math.min(H-30,y))});
const okTeam=t=>KINDS.every(k=>t.filter(x=>x===k).length<3);
function randomTeam(){for(;;){const t=[0,0,0,0].map(()=>KINDS[Math.floor(Math.random()*4)]);if(okTeam(t))return t}}

/* Computador: imagina jogadas, simula e fica com a melhor. Nunca vê a mira de quem joga contra ele. */
/* Níveis do computador. n: jogadas que imagina; noise: erro ao escolher entre elas; pow: vontade de usar poder; opp: respostas do adversário que considera;
   erro: tremida na mira (em radianos) ; solto: chance de um boneco sair para um lado qualquer, em vez de ir na jogada; fino: retoques na melhor jogada; preve: jogadas do adversário que testa para adivinhar a mais perigosa */
const LEVEL=[{n:5,noise:350,pow:.2,opp:1,erro:.3,solto:.3,fino:0,preve:0},{n:40,noise:60,pow:.4,opp:1,erro:.1,solto:0,fino:0,preve:0},{n:170,noise:0,pow:.5,opp:2,erro:0,solto:0,fino:70,preve:14}];
function idea(g,t,pow){
  const R=()=>Math.random()*2-1,d=t?-1:1,ball=g.b[8],a=Array(9).fill(null),o0=t*4;
  for(let i=o0+1;i<o0+4;i++){
    if(Math.random()<.25)continue;
    const o=g.b[i],it=g.items.length&&Math.random()<.22?g.items[0]:null,f=(.7+Math.random()*1.3)/TYPES[o.k].v;
    a[i]=it?clampAim((it.x-o.x)*1.1,(it.y-o.y)*1.1):clampAim((ball.x-d*35+R()*35-o.x)*f,(ball.y+R()*45-o.y)*f);
  }
  const k=g.b[o0];a[o0]=clampAim(((t?W-70:70)-k.x)*.6,(H/2+(ball.y-H/2)*.35-k.y)*.6);
  let use=null;const inv=g.inv[t];
  if(inv.length&&Math.random()<pow){
    const slot=Math.floor(Math.random()*inv.length),q=inv[slot],i=o0+Math.floor(Math.random()*4);use={k:q,slot};
    if(q==='mel'){const e=g.b[(1-t)*4+1+Math.floor(Math.random()*3)],own=Math.random()<.5;use.x=own?(t?W-200:200):Math.max(150,Math.min(W-150,e.x+(ball.x-e.x)*.3));use.y=own?H/2+(ball.y-H/2)*.4:e.y+(ball.y-e.y)*.3}
    else if(q==='ven'){const z=Math.random();const a=z<.75?d:R(),q=z<.75?R()*.7:R(),n=Math.sqrt(a*a+q*q)||1;use.dx=a/n;use.dy=q/n;Object.assign(use,inside(ball.x-use.dx*110+R()*50,ball.y-use.dy*110+R()*50))}
    else use.i=i;
  }
  return {a,use};
}
function botPlan(g,t,level,budget=900){
  const L=LEVEL[level],o0=t*4,d=t?-1:1,t0=Date.now(),foes=Array.from({length:L.opp},(_,i)=>i?idea(g,1-t,0).a:Array(9).fill(null)),R=()=>Math.random()*2-1;
  const conta=(s,t,d)=>(s.g===t?900:s.g===1-t?-2000:0)+d*s.w.b[8].x-Math.abs(s.w.b[8].y-H/2)*.4+(s.w.inv[t].length-g.inv[t].length)*110;
  if(L.preve){ // adivinha a jogada mais perigosa do outro, sem ver a mira dele
    let q=-1e9;for(let n=0;n<L.preve;n++){const m=idea(g,1-t,0),v=conta(simulate(g,m.a,[null,null]),1-t,-d);if(v>q){q=v;foes[1]=m.a}}
  }
  const nota=m=>{let v=R()*L.noise;for(const f of foes)v+=conta(simulate(g,m.a.map((x,i)=>x||f[i]),t?[null,m.use]:[m.use,null]),t,d)/foes.length;return v};
  let best=null,top=-1e9;
  for(let n=0;n<L.n&&(n<8||Date.now()-t0<budget*.7);n++){const m=idea(g,t,L.pow),v=nota(m);if(v>top){top=v;best=m}}
  for(let n=0;n<L.fino&&Date.now()-t0<budget;n++){ // retoca a mira de um ou dois bonecos e fica com o que melhorar
    const m={a:best.a.slice(),use:best.use},z=n<L.fino/2?70:25;
    for(let k=0;k<=n%2;k++){const i=o0+Math.floor(Math.random()*4),v=m.a[i]||[0,0];m.a[i]=clampAim(v[0]+R()*z,v[1]+R()*z)}
    const v=nota(m);if(v>top){top=v;best=m}
  }
  if(L.solto)best={use:best.use,a:best.a.map((v,i)=>{ // ninguém fica parado: quem não tem jogada anda para um lado qualquer
    if(i<o0||i>=o0+4||i>o0&&v&&Math.random()>=L.solto||i===o0&&v&&Math.hypot(...v)>30)return v;
    const a=Math.random()*6.283,f=AIM*(i===o0?.2:.3+Math.random()*.4);return [Math.cos(a)*f,Math.sin(a)*f]})};
  if(L.erro)best={use:best.use,a:best.a.map(v=>{
    if(!v)return null;const a=R()*L.erro,f=1-Math.random()*L.erro,c=Math.cos(a)*f,s=Math.sin(a)*f;return [v[0]*c-v[1]*s,v[0]*s+v[1]*c]})};
  return best;
}
