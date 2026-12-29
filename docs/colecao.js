/* Bugigol: a coleção. Diz o que cada desafio do campeonato libera e guarda no aparelho. Não sabe nada de tela.
   Prêmio: cômodo + tipo ("ban-campo"). Tipos: campo, bola e time (os dois times do cômodo, com bonecos e técnicos).
   A Cozinha é livre desde o começo. Só muda a aparência: ninguém fica mais forte por ter um prêmio. */
const Colecao=(()=>{
  const LIVRE=true; // fase de testes: tudo liberado e desafios escondidos. As vitórias continuam sendo guardadas. false volta ao normal
  const CHAVE='peteleco-colecao',TIPOS=['campo','bola','time'],SALAS=['ban','esc','qua','sal','lav','gar','jar'],VEZES=3;
  // m: a partida vencida contra o cômodo; o nosso lado é sempre o 0
  const FEITO={
    ban:{txt:'vença usando 2 poderes ou mais',ok:m=>(m.plays||[]).filter(q=>q.use&&q.use[0]).length>=2},
    esc:{txt:'vença por 2 gols de diferença ou mais',ok:m=>m.score[0]-m.score[1]>=2},
    qua:{txt:'vença sem levar gol',ok:m=>m.score[1]===0},
    sal:{txt:'vença com a formação Ofensiva',ok:m=>m.form[0]==='ata'},
    lav:{txt:'vença com 2 Manteigas no time',ok:m=>m.team[0].filter(k=>k==='man').length===2},
    gar:{txt:'vença marcando 3 gols',ok:m=>m.score[0]>=3},
    jar:{txt:'vença com a formação Retranca',ok:m=>m.form[0]==='ret'}};
  let C=null;
  const novo=()=>({v:1,tem:[],vit:{},vale:0});
  function abre(copa){ // na primeira vez, conta o que já foi ganho no campeonato
    try{const o=JSON.parse(localStorage.getItem(CHAVE));if(o&&o.v===1&&Array.isArray(o.tem)&&o.vit){C={...novo(),...o,tem:o.tem.filter(p=>certo(p))};return}}catch{}
    C=novo();C.vale=Math.max(0,copa?.tacas|0);
    for(const [a,b,x,y] of [...(copa?.liga||[]),...(copa?.mata||[])].flat())if(a===copa.eu||b===copa.eu){const [m,n,r]=a===copa.eu?[x,y,b]:[y,x,a];if(m>n)conta(r.slice(0,3))}
    guarda();
  }
  const certo=p=>{const [s,t]=String(p).split('-');return SALAS.includes(s)&&TIPOS.includes(t)};
  const guarda=()=>{try{localStorage.setItem(CHAVE,JSON.stringify(C))}catch{}};
  const ganhou=(s,t)=>s==='coz'||C.tem.includes(s+'-'+t),tem=(s,t)=>LIVRE||ganhou(s,t);
  const libera=(s,t)=>{if(!SALAS.includes(s)||ganhou(s,t))return [];C.tem.push(s+'-'+t);return [s+'-'+t]};
  const conta=s=>{if(!SALAS.includes(s))return [];C.vit[s]=(C.vit[s]||0)+1;return [...libera(s,'campo'),...(C.vit[s]>=VEZES?libera(s,'time'):[])]};
  function venceu(s,m){const o=conta(s);if(FEITO[s]?.ok(m))o.push(...libera(s,'bola'));guarda();return LIVRE?[]:o} // devolve o que acabou de ser liberado
  const resta=()=>SALAS.length*TIPOS.length-C.tem.length;
  function taca(){if(C.vale<resta())C.vale++;guarda()} // campeão escolhe um prêmio
  function troca(s,t){if(C.vale<1||!SALAS.includes(s)||ganhou(s,t))return false;C.vale--;libera(s,t);C.vale=Math.min(C.vale,resta());guarda();return true}
  const desafio=(s,t)=>t==='campo'?'vença um jogo contra este cômodo':t==='bola'?FEITO[s].txt:`vença ${VEZES} jogos contra este cômodo`;
  return {LIVRE,TIPOS,SALAS,VEZES,abre,tem,venceu,taca,troca,desafio,total:SALAS.length*TIPOS.length,
    get quantos(){return C.tem.length},get vales(){return LIVRE?0:C.vale},vitorias:s=>Math.min(VEZES,C.vit[s]||0)};
})();
