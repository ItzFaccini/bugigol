/* Bugigol online: salas e troca de jogadas pelo Firebase. Não sabe nada de tela nem de física.
   salas/CÓDIGO    quem está na sala, times, semente do sorteio e quem já confirmou cada rodada
   jogadas/CÓDIGO  as miras; o banco só mostra a do adversário depois que os dois confirmam
   mesas/CÓDIGO    a fila das mesas abertas: quem espera (u), desde quando (em) e se já sentou alguém (cheia) */
const Online=(()=>{
  const CFG={apiKey:'AIzaSyARob3xHE_TFcfqd-GMsLsV_lquNfOwYF4',authDomain:'peteleco-fc-d6dce.firebaseapp.com',databaseURL:'https://peteleco-fc-d6dce-default-rtdb.europe-west1.firebasedatabase.app',projectId:'peteleco-fc-d6dce',appId:'1:42145417422:web:d51fa7b63efa4d3f1aa89f'};
  const LETRAS='ABCDEFGHJKLMNPQRSTUVWXYZ'; // sem I e O, que confundem com 1 e 0
  let db=null,uid='',code='',stop=[],vez=0,vivo=false,atraso=0;
  const load=src=>new Promise((ok,no)=>{const s=document.createElement('script');s.src=src;s.onload=ok;s.onerror=()=>no(Error('rede'));document.head.append(s)});
  /* Chave das mesas abertas: false esconde a fila. As regras do banco foram publicadas em 29 de dezembro de 2026 */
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
  const solta=()=>{const n=vez;setTimeout(()=>{if(n===vez&&!code&&db)db.goOffline()},1500)};
  const novo=(c,time,tempo,mais)=>({[`salas/${c}`]:{v:1,u0:uid,criada:firebase.database.ServerValue.TIMESTAMP,semente:Math.floor(Math.random()*1e9),tempo,time:{0:JSON.stringify(time)},...mais},[`jogadas/${c}`]:null});
  async function create(time,tempo,mesa){
    await connect();
    for(let n=0;n<8;n++){
      const c=Array.from({length:4},()=>LETRAS[Math.floor(Math.random()*LETRAS.length)]).join('');
      try{
        await limit(db.ref().update({...novo(c,time,tempo,mesa&&{mesa:true}),...(mesa?{[`mesas/${c}`]:{u:uid,em:firebase.database.ServerValue.TIMESTAMP}}:{})}));
        code=c;return c;
      }catch(e){if(!denied(e))throw e} // código em uso: sorteia outro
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
    unwatch();const r=db.ref(`salas/${code}`),on=r.child(`on/${me}`),net=db.ref('.info/connected');
    const a=r.on('value',s=>f(s.val()),()=>{}),b=net.on('value',s=>{if(s.val()){on.onDisconnect().remove();on.set(true).catch(()=>{})}});
    stop=[()=>r.off('value',a),()=>net.off('value',b)];
  }
  const unwatch=()=>{stop.forEach(f=>f());stop=[]};
  const send=(key,t,plan,mark)=>db.ref().update({[`salas/${code}/pronto/${key}/${t}`]:mark,[`jogadas/${code}/${key}/${t}`]:JSON.stringify(plan)});
  const undo=(key,t)=>db.ref().update({[`salas/${code}/pronto/${key}/${t}`]:null,[`jogadas/${code}/${key}/${t}`]:null}); // o banco recusa se o outro já confirmou
  const showPower=(t,txt)=>db.ref(`salas/${code}/poder/${t}`).set(txt);
  const plan=async(key,t)=>JSON.parse(await read(`jogadas/${code}/${key}/${t}`));
  const rematch=(j,t)=>db.ref(`salas/${code}/rev/${j}/${t}`).set(true);
  function leave(){const c=code,m=mesa;unwatch();code='';mesa=false;if(!db)return;solta();if(c)return db.ref().update({[`salas/${c}`]:null,[`jogadas/${c}`]:null,...(m?{[`mesas/${c}`]:null}:{})}).catch(()=>{})}
  /* Mesas abertas: quem espera abre uma mesa e entra na lista; quem chega senta na mais antiga. Sentar é atômico: o banco só aceita um */
  let mesa=false;
  async function fila(){ // {livres: esperando, da mais antiga para a mais nova, sem a minha; cheias: quantas partidas agora; minha: desde quando espero}
    await connect();return conta(await read('mesas'));
  }
  function conta(v){
    const agora=Date.now()+atraso,l=Object.entries(v||{}).map(([c,q])=>({c,...q}));
    return {livres:l.filter(q=>!q.cheia&&q.u!==uid&&agora-q.em<72e5).sort((a,b)=>a.em-b.em||(a.c<b.c?-1:1)),cheias:l.filter(q=>q.cheia&&agora-q.em<36e5).length,minha:l.find(q=>q.c===code)};
  }
  async function espera(time){ // abre a própria mesa; se a conexão cair antes de alguém chegar, ela some sozinha
    const c=await create(time,true,true);mesa=true;for(const p of ['salas/','mesas/'])db.ref(p+c).onDisconnect().remove();return c;
  }
  async function senta(c,time){ // devolve false se outra pessoa chegou antes
    const m=code;try{await limit(db.ref().update({[`salas/${c}/u1`]:uid,[`salas/${c}/time/1`]:JSON.stringify(time),[`mesas/${c}/cheia`]:true,...(m?{[`salas/${m}`]:null,[`jogadas/${m}`]:null,[`mesas/${m}`]:null}:{})}))}
    catch(e){if(denied(e))return false;throw e}
    unwatch();if(m)for(const p of ['salas/','mesas/'])db.ref(p+m).onDisconnect().cancel();code=c;mesa=true;return true;
  }
  const comeca=me=>{ // chegou alguém: cair agora não apaga mais a sala
    const s=db.ref(`salas/${code}`);s.onDisconnect().cancel();db.ref(`mesas/${code}`).onDisconnect().cancel();s.child(`on/${me}`).onDisconnect().remove();s.child(`on/${me}`).set(true).catch(()=>{})};
  function olhaFila(f){const r=db.ref('mesas'),a=r.on('value',s=>f(conta(s.val())),()=>{});return ()=>r.off('value',a)}
  function larga(me){ // o outro sumiu: deixa o aviso na sala e segue
    const c=code;unwatch();code='';mesa=false;solta();return db.ref().update({[`salas/${c}/wo/${me}`]:true,[`mesas/${c}`]:null}).catch(()=>{})}
  return {get aberto(){return ABERTO||!!window.TESTE_ONLINE},MESAS:40,fila,espera,senta,comeca,olhaFila,larga,get vivo(){return vivo},get code(){return code},voltaMesa:()=>mesa=true,create:(a,b)=>create(a,b),join,watch,unwatch,send,undo,showPower,plan,rematch,leave,room:c=>read(`salas/${c}`)};
})();
