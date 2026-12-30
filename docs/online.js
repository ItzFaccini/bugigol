/* Bugigol online: salas e troca de jogadas pelo Firebase. Não sabe nada de tela nem de física.
   salas/CÓDIGO    quem está na sala, times, semente do sorteio e quem já confirmou cada rodada
   jogadas/CÓDIGO  as miras; o banco só mostra a do adversário depois que os dois confirmam
   mesas/NÚMERO    o salão, de 1 a 40: quem abriu (u), a sala da partida (c), desde quando (em), sinal de vida (b), time (s),
                   vitórias seguidas (v), reservada para amigo (res), já tem dois (cheia) e o placar (j)
   chaves/CÓDIGO    o código do amigo (k) de uma mesa reservada e desde quando (em); ninguém consegue ler, só o banco confere
   espera/PESSOA   a sala de espera, até 20: desde quando (em), sinal de vida (b), time (s) e se acabou de perder (p) */
const Online=(()=>{
  const CFG={apiKey:'AIzaSyARob3xHE_TFcfqd-GMsLsV_lquNfOwYF4',authDomain:'peteleco-fc-d6dce.firebaseapp.com',databaseURL:'https://peteleco-fc-d6dce-default-rtdb.europe-west1.firebasedatabase.app',projectId:'peteleco-fc-d6dce',appId:'1:42145417422:web:d51fa7b63efa4d3f1aa89f'};
  const LETRAS='ABCDEFGHJKLMNPQRSTUVWXYZ'; // sem I e O, que confundem com 1 e 0
  let db=null,uid='',code='',lado=0,stop=[],vez=0,vivo=false,atraso=0,vendo=false;
  const load=src=>new Promise((ok,no)=>{const s=document.createElement('script');s.src=src;s.onload=ok;s.onerror=()=>no(Error('rede'));document.head.append(s)});
  /* Chave do salão: false esconde as 40 mesas. Só ligue com o database.rules.json atual publicado no Firebase */
  const ABERTO=true;
  const limit=(p,ms=12000)=>Promise.race([p,new Promise((_,no)=>setTimeout(()=>no(Error('rede')),ms))]);
  async function connect(){
    vez++;if(db)return db.goOnline();
    if(!window.firebase?.database)for(const f of ['app','auth','database'])await limit(load(`vendor/firebase-${f}-compat.js`));
    if(!firebase.apps.length)firebase.initializeApp(CFG);
    const t=window.TESTE_ONLINE; // usado só pelos testes, com um banco simulado
    if(t){const d=firebase.database();d.useEmulator('localhost',t.port,{mockUserToken:{user_id:t.uid}});uid=t.uid;db=d}
    else{uid=(await limit(firebase.auth().signInAnonymously())).user.uid;db=firebase.database()}
    db.ref('.info/connected').on('value',s=>vivo=!!s.val());db.ref('.info/serverTimeOffset').on('value',s=>atraso=s.val()||0);
  }
  const read=async p=>(await limit(db.ref(p).once('value'))).val();
  const denied=e=>/permission/i.test(e.code+' '+e.message);
  // sem sala, solta a conexão: no plano grátis cabem 100 ao mesmo tempo
  const solta=()=>{const n=vez;setTimeout(()=>{if(n===vez&&!code&&!vendo&&!esperando&&db)db.goOffline()},1500)};
  const novo=(c,time,tempo,mais)=>({[`salas/${c}`]:{v:1,u0:uid,criada:firebase.database.ServerValue.TIMESTAMP,semente:Math.floor(Math.random()*1e9),tempo,time:{0:JSON.stringify(time)},...mais},[`jogadas/${c}`]:null});
  const sorteia=()=>Array.from({length:4},()=>LETRAS[Math.floor(Math.random()*LETRAS.length)]).join('');
  async function create(time,tempo){
    await connect();
    for(let n=0;n<8;n++){
      const c=sorteia();
      try{await limit(db.ref().update(novo(c,time,tempo)));code=c;return c}
      catch(e){if(!denied(e))throw e} // código em uso: sorteia outro
    }
    throw Error('rede');
  }
  async function join(c,time){ // devolve 0 ou 1, o lado de quem entrou
    await connect();const d=await read(`salas/${c}`);
    if(!d)throw Error('sala');
    if(d.u0===uid||d.u1===uid){code=c;return d.u0===uid?0:1}
    if(d.u1||!time)throw Error(d.u1?'cheia':'sala');
    try{await limit(db.ref(`salas/${c}`).update({u1:uid,'time/1':JSON.stringify(time)}))}catch(e){throw denied(e)?Error('cheia'):e}
    code=c;return 1;
  }
  function watch(me,f){ // avisa a cada mudança na sala e marca presença
    unwatch();lado=me;const r=db.ref(`salas/${code}`),on=r.child(`on/${me}`),net=db.ref('.info/connected');
    const a=r.on('value',s=>f(s.val()),()=>{}),b=net.on('value',s=>{if(s.val()){on.onDisconnect().remove();on.set(true).catch(()=>{})}});
    stop=[()=>r.off('value',a),()=>net.off('value',b)];
  }
  const unwatch=()=>{stop.forEach(f=>f());stop=[]};
  const send=(key,t,plan,mark)=>db.ref().update({[`salas/${code}/pronto/${key}/${t}`]:mark,[`jogadas/${code}/${key}/${t}`]:JSON.stringify(plan)});
  const undo=(key,t)=>db.ref().update({[`salas/${code}/pronto/${key}/${t}`]:null,[`jogadas/${code}/${key}/${t}`]:null}); // o banco recusa se o outro já confirmou
  const showPower=(t,txt)=>db.ref(`salas/${code}/poder/${t}`).set(txt);
  const plan=async(key,t)=>JSON.parse(await read(`jogadas/${code}/${key}/${t}`));
  const rematch=(j,t)=>db.ref(`salas/${code}/rev/${j}/${t}`).set(true);
  function leave(so){ // sai da sala; no salão, so diz que o adversário já foi embora e a mesa acaba comigo
    const c=code,n=mesa,fim=so||!cheia,up={},ch=chave;unwatch();code='';mesa=0;chave='';cheia=false;if(!db)return;solta();
    if(esperando){esperando=false;up[`espera/${uid}`]=null}
    if(c&&n&&!fim){up[`salas/${c}/saiu/${lado}`]=true;up[`salas/${c}/on/${lado}`]=null}
    else if(c){up[`salas/${c}`]=up[`jogadas/${c}`]=null;if(n)up[`mesas/${n}`]=null;if(ch)up[`chaves/${c}`]=null}
    if(Object.keys(up).length)return db.ref().update(up).catch(()=>{});
  }
  /* Salão: 40 mesas numeradas e uma sala de espera. A mesa guarda o código da sala da partida; quem ganha abre uma sala nova na mesma mesa.
     Sentar é atômico: se dois tentarem, o banco só aceita um. A reserva vale 3 minutos (RESERVA); depois a mesa fica aberta a todos.
     Mesa ou pessoa sem sinal de vida há 3 minutos deixa de contar */
  let chave='',mesa=0,cheia=false,esperando=false,cru=[null,null];const VIVA=180000,CALMA=15000,RESERVA=window.TESTE_ONLINE?.reserva||180000,TS=()=>firebase.database.ServerValue.TIMESTAMP;
  function lista(){
    const agora=Date.now()+atraso,ok=q=>q&&agora-q.b<VIVA,mesas={};
    for(const [n,q] of Object.entries(cru[0]||{}))if(ok(q)){const resta=q.res&&!q.cheia?Math.min(RESERVA,RESERVA-agora+q.em):0;mesas[n]={...q,n:+n,minha:!!code&&q.c===code,res:resta>0,resta}}
    const espera=Object.entries(cru[1]||{}).filter(([,q])=>ok(q)).map(([u,q])=>({...q,eu:u===uid,u,calma:!!q.p&&agora-q.em<CALMA})).sort((a,b)=>a.em-b.em||(a.u<b.u?-1:1));
    return {mesas,espera,outros:espera.filter(q=>!q.eu).length,
      sozinhas:Object.values(mesas).filter(q=>!q.cheia&&!q.res&&q.u!==uid).sort((a,b)=>a.em-b.em||a.n-b.n)};
  }
  async function olhaSalao(f){
    await connect();vendo=true;cru=await Promise.all([read('mesas'),read('espera')]);
    const l=['mesas','espera'].map((p,i)=>{const r=db.ref(p),a=r.on('value',s=>{cru[i]=s.val();f()},()=>{});return ()=>r.off('value',a)});return ()=>{l.forEach(f=>f());vendo=false;solta()};
  }
  const larguei=()=>({[`espera/${uid}`]:null,...(code?{[`salas/${code}`]:null,[`jogadas/${code}`]:null,...(chave?{[`chaves/${code}`]:null}:{})}:{}),...(mesa?{[`mesas/${mesa}`]:null}:{})}); // o que eu ocupava
  const semQueda=()=>{db.ref(`espera/${uid}`).onDisconnect().cancel();if(code){db.ref(`salas/${code}`).onDisconnect().cancel();if(chave)db.ref(`chaves/${code}`).onDisconnect().cancel()}if(mesa)db.ref(`mesas/${mesa}`).onDisconnect().cancel()};
  async function abre(n,time,o){ // senta sozinho na mesa n; se a conexão cair antes de alguém chegar, ela fica livre. o.res é o código do amigo
    await connect();const c=sorteia();
    try{await limit(db.ref().update({...larguei(),...novo(c,time,true,{mesa:true}),[`mesas/${n}`]:{u:uid,c,em:TS(),b:TS(),s:time.skin||'',v:time.v||0,...(o?.res?{res:true}:{})},...(o?.res?{[`chaves/${c}`]:{k:o.res,em:TS()}}:{})}))}
    catch(e){if(denied(e))return false;throw e}
    semQueda();esperando=cheia=false;code=c;mesa=n;chave=o?.res||'';if(chave)db.ref(`chaves/${c}`).onDisconnect().remove();db.ref(`salas/${c}`).onDisconnect().remove();db.ref(`mesas/${n}`).onDisconnect().remove();return true;
  }
  async function senta(n,c,time,k){ // joga com quem está sozinho na mesa n; devolve false se outra pessoa chegou antes ou se o código k não confere
    try{await limit(db.ref().update({...larguei(),[`salas/${c}/u1`]:uid,...(k?{[`salas/${c}/k`]:k}:{}),[`salas/${c}/time/1`]:JSON.stringify(time),[`mesas/${n}/cheia`]:true}))}
    catch(e){if(denied(e))return false;throw e}
    semQueda();esperando=false;code=c;mesa=n;chave='';cheia=true;return true;
  }
  async function aguarda(time,perdi){ // entra na sala de espera, no fim da fila
    await connect();const e=db.ref(`espera/${uid}`);
    await limit(db.ref().update({...larguei(),[`espera/${uid}`]:{em:TS(),b:TS(),s:time.skin||'',...(perdi?{p:true}:{})}}));
    semQueda();code='';mesa=0;chave='';cheia=false;esperando=true;e.onDisconnect().remove();
  }
  function comeca(){ // chegou alguém: cair agora não libera mais a mesa
    cheia=true;semQueda();solte();const o=db.ref(`salas/${code}/on/0`);o.onDisconnect().remove();o.set(true).catch(()=>{})}
  function solte(){if(chave&&code){db.ref(`chaves/${code}`).remove().catch(()=>{});chave=''}} // a reserva acabou ou o amigo chegou
  const bate=()=>{const p=mesa?`mesas/${mesa}/b`:esperando?`espera/${uid}/b`:'';if(p&&vivo)db.ref(p).set(TS()).catch(()=>{})};
  const placar=j=>{if(mesa)db.ref(`mesas/${mesa}/j`).set(j).catch(()=>{})};
  const larga=()=>{unwatch();return db.ref(`salas/${code}/wo/${lado}`).set(true).catch(()=>{})}; // o outro sumiu; a mesa continua minha
  const esquece=()=>{unwatch();code='';mesa=0;chave='';cheia=false;solta()};
  async function voltaMesa(){cheia=true;if(mesa)return;const m=Object.entries(await read('mesas')||{}).find(([,q])=>q?.c===code);if(m)mesa=+m[0]}
  return {get aberto(){return ABERTO||!!window.TESTE_ONLINE},MESAS:40,LUGARES:20,RESERVA,lista,olhaSalao,abre,senta,aguarda,comeca,bate,placar,larga,solte,sorteia,esquece,voltaMesa,get mesa(){return mesa},get vivo(){return vivo},get code(){return code},create,join,watch,unwatch,send,undo,showPower,plan,rematch,leave,room:c=>read(`salas/${c}`)};
})();
