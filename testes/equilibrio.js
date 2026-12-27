// Simula partidas do computador contra ele mesmo e mostra as taxas de vitória.
// Uso: node testes/equilibrio.js 200        (200 partidas, nível médio)
//      node testes/equilibrio.js 40 2,0     (difícil contra fácil)
const fs=require('fs'),vm=require('vm');vm.runInThisContext(fs.readFileSync(__dirname+'/../public/regras.js','utf8')+';globalThis.X={kickoff,simulate,botPlan,randomTeam,rest,dropItem,KINDS,PK,FORMS,still,W,H}');
const {kickoff,simulate,botPlan,randomTeam,rest,dropItem,KINDS,PK,FORMS,W,H}=X;
const N=+process.argv[2],lv=(process.argv[3]||'1,1').split(',').map(Number);
const win={},use={},res=[0,0,0],F={};let rounds=0,goals=0,bad=0,over=0,det=0,first=true,ms=0,calls=0;
for(let n=0;n<N;n++){
  const team=[randomTeam(),randomTeam()],form=[0,0].map(()=>Object.keys(FORMS)[Math.floor(Math.random()*3)]);
  const g={b:kickoff(team,form),round:1,items:[],inv:[[],[]]},sc=[0,0],used=[{},{}];
  for(;;){dropItem(g);const T=Date.now(),A=botPlan(g,0,lv[0],1e9),B=botPlan(g,1,lv[1],1e9);ms+=Date.now()-T;calls+=2;
    const aims=A.a.map((v,i)=>v||B.a[i]),s=simulate(g,aims,[A.use,B.use]);
    if(n<3&&JSON.stringify(simulate(g,aims,[A.use,B.use]))!==JSON.stringify(s))det++;
    [A,B].forEach((m,t)=>{if(m.use)used[t][m.use.k]=1});
    if(!s.w.b.every(o=>isFinite(o.x+o.y+o.vx+o.c)&&(o.t<0||o.x>5&&o.x<W-5&&o.y>5&&o.y<H-5)))bad++;
    if(s.g<0&&s.w.t>=6)over++;
    g.items=s.w.items;g.inv=s.w.inv;rounds++;
    if(s.g>=0){sc[s.g]++;goals++;g.b=kickoff(team,form)}else g.b=rest(s.w.b);
    const L=sc[0]-sc[1];if(sc[0]>2||sc[1]>2||g.round>=20&&L||g.round>=25){const r=L>0?0:L<0?1:-1;res[r<0?2:r]++;
      for(const t of [0,1]){const v=r<0?.5:r===t?1:0;for(const k of KINDS){const q=team[t].filter(x=>x===k).length;(win[k]??=[[0,0],[0,0],[0,0]])[q][0]+=v;win[k][q][1]++}
        for(const k of PK)if(used[t][k]){(use[k]??=[0,0])[0]+=v;use[k][1]++}(F[form[t]]??=[0,0])[0]+=v;F[form[t]][1]++}
      break}g.round++}
}
const p=a=>(100*a[0]/a[1]).toFixed(0)+'%('+a[1]+')';
console.log('vitorias',res,'rodadas',(rounds/N).toFixed(1),'gols/rod',(goals/rounds).toFixed(2),'fora/NaN',bad,'nao parou',over,'indeterminismo',det,'ms/plano',(ms/calls).toFixed(0));
for(const k in win)console.log(k,'0/1/2 no time:',win[k].map(p).join(' '));console.log(Object.entries(use).map(([k,a])=>k+' '+p(a)).join('  '));console.log(Object.entries(F).map(([k,a])=>k+' '+p(a)).join('  '));
