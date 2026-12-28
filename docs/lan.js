/* House FC pela mesma rede Wi-Fi, sem internet: as mesmas funções de online.js, para o jogo usar um ou outro.
   Só existe no app: quem cria a sala guarda tudo no próprio celular e o outro se liga nele (Lan.java e Fio.java).
   sala é o que os dois veem; jog guarda as miras, e quem criou só entrega a dele depois que os dois confirmam. */
const Lan=(()=>{
  const P=App.lan,V=document.querySelector('script[src*="regras.js"]').src.split('v=')[1]||'0'; // versões diferentes da física não jogam juntas
  const LETRAS='ABCDEFGHJKLMNPQRSTUVWXYZ',N=24**4,GUARDA='peteleco-lan';
  const copia=o=>JSON.parse(JSON.stringify(o)),novoId=()=>Array.from({length:12},()=>LETRAS[Math.floor(Math.random()*24)]).join('');
  const erro=t=>Error(t);
  let uid='';try{uid=localStorage.getItem(GUARDA+'-eu')||'';if(!uid)localStorage.setItem(GUARDA+'-eu',uid=novoId())}catch{uid=uid||novoId()}
  let eu=0,code='',sala=null,jog={},avisa=null,ip='',id='',ponta=0,visto=0,volta=0,tentando=false,n=0,espera=new Map(),prontas=false;

  /* O código é o fim do endereço do celular na rede, embaralhado. Assim ele serve mesmo sem a lista automática. */
  const codifica=a=>{const [,,c,d]=a.split('.').map(Number);let x=((c*256+d)*77711+90001)%N,t='';for(let i=0;i<4;i++){t=LETRAS[x%24]+t;x=Math.floor(x/24)}return t};
  function decodifica(t,meu){const [a,b]=meu.split('.');for(let x=0;x<65536;x++){const q=`${a}.${b}.${x>>8}.${x&255}`;if(codifica(q)===t)return q}return ''}
  const guarda=()=>{try{code?localStorage.setItem(GUARDA,JSON.stringify(eu?{eu,code,ip,id}:{eu,code,sala,jog})):localStorage.removeItem(GUARDA)}catch{}};
  const fala=(para,o)=>P.mandar({para,t:JSON.stringify(o)}).catch(()=>{});
  const muda=()=>{const f=avisa,s=sala&&copia(sala);if(f)setTimeout(()=>avisa===f&&f(s),0)};

  /* ----- quem criou a sala ----- */
  const cartaz=()=>`${sala.id} ${sala.u1?1:0}`;
  function visiveis(todas){const k=Object.keys(jog),o={};for(const r of todas?k:k.slice(-2)){const p=sala.pronto?.[r]||{};o[r]=p[0]&&p[1]?jog[r]:{1:jog[r][1]}}return o}
  function publica(todas){guarda();if(ponta)fala(ponta,{s:sala,j:visiveis(todas)});muda()}
  function aplica(t,q){ // t: lado de quem pede. As mesmas regras do banco online
    const p=(sala.pronto=sala.pronto||{}),k=q.k;
    if(q.op==='joga'){if(!/^\d+_\d+$/.test(k)||p[k]?.[0]&&p[k]?.[1])throw erro('tarde');(jog[k]=jog[k]||{})[t]=q.p;(p[k]=p[k]||{})[t]=String(q.m).slice(0,40)}
    else if(q.op==='desfaz'){if(p[k]?.[1-t])throw erro('tarde');if(p[k])delete p[k][t];if(jog[k])delete jog[k][t]}
    else if(q.op==='poder')(sala.poder=sala.poder||{})[t]=String(q.t).slice(0,300);
    else if(q.op==='rev'){const r=sala.rev=sala.rev||{};(r[q.j]=r[q.j]||{})[t]=true}
    else throw erro('pedido');
  }
  function atende(de,q){
    const diz=o=>fala(de,{n:q.n,...o});
    if(q.op==='entra'){
      if(!sala||q.id&&q.id!==sala.id)return diz({erro:'sala'});
      if(q.v!==V)return diz({erro:'versao'});
      if(sala.u1&&sala.u1!==q.uid)return diz({erro:'cheia'});
      if(!sala.u1){
        if(typeof q.uid!=='string'||!q.uid||typeof q.time!=='string'||q.time.length>=200)return diz({erro:'sala'});
        try{if(!Array.isArray(JSON.parse(q.time).team))throw 0}catch{return diz({erro:'sala'})}
        sala.u1=q.uid;sala.time[1]=q.time;P.abrir({cartaz:cartaz()}).catch(()=>{})}
      if(ponta&&ponta!==de)P.desligar({para:ponta}).catch(()=>{});
      ponta=de;visto=Date.now();sala.on={0:true,1:true};diz({ok:1,id:sala.id});return publica(true);
    }
    if(!sala||de!==ponta)return diz({erro:'sala'});
    if(q.op==='sai'){sala=null;limpa(true);return muda()}
    try{aplica(1,q);diz({ok:1});publica()}catch(e){diz({erro:e.message})}
  }

  /* ----- quem entrou ----- */
  function pede(q,ms){return new Promise((ok,no)=>{q.n=++n;espera.set(q.n,{q,ok,no});if(ms)setTimeout(()=>{if(espera.delete(q.n))no(erro('rede'))},ms);if(ponta&&(prontas||q.op==='entra'))fala(ponta,q)})}
  async function liga(time){ // abre a conexão e se apresenta; depois repete o que ficou sem resposta
    prontas=false;ponta=(await P.chamar({ip})).de;visto=Date.now();
    try{const r=await pede({op:'entra',uid,v:V,time,id:time?'':id},5000);id=r.id}catch(e){const p=ponta;ponta=0;if(p)P.desligar({para:p}).catch(()=>{});throw e}
    prontas=true;for(const {q} of espera.values())fala(ponta,q);
  }
  async function religa(){
    if(tentando||!code||!eu)return;tentando=true;
    for(let i=0;code&&eu&&!ponta;i++){
      try{await liga();break}catch(e){if(['sala','cheia','versao'].includes(e.message)){sala=null;limpa(true);muda();break}}
      if(i%3===2)try{const q=(await P.procurar({ms:1000})).l.find(s=>s.cartaz.split(' ')[0]===id);if(q)ip=q.ip}catch{} // a rede pode ter trocado o endereço
      await new Promise(r=>setTimeout(r,1500));
    }
    tentando=false;
  }
  function perdeu(){ponta=0;prontas=false;if(!code)return;if(eu){if(sala)sala.on={1:true};muda();religa()}else if(sala){sala.on={0:true};muda()}}

  function chega({de,t}){
    let q;try{q=JSON.parse(t)}catch{return}if(!q||typeof q!=='object')return;
    if(de===ponta)visto=Date.now();if(q.pulso)return;
    if(!eu)return atende(de,q);
    if(de!==ponta)return;
    if(q.n){const w=espera.get(q.n);if(w){espera.delete(q.n);q.erro?w.no(erro(q.erro)):w.ok(q)}return}
    if('s' in q){sala=q.s;Object.assign(jog,q.j);if(!sala)limpa(true);muda()}
  }
  if(P){P.addListener('linha',chega);P.addListener('caiu',({de})=>{if(de===ponta)perdeu()})}
  function pulso(){ // conexão que morreu sem avisar: celular longe do Wi-Fi ou app fechado
    clearInterval(volta);let antes=Date.now();
    volta=setInterval(()=>{const a=Date.now();if(a-antes>6000)visto=a;antes=a;if(!ponta)return;fala(ponta,{pulso:1});if(a-visto>9000){const p=ponta;P.desligar({para:p}).catch(()=>{});perdeu()}},2500);
  }
  function limpa(fecha){clearInterval(volta);const p=ponta;code='';ponta=0;prontas=false;for(const w of espera.values())w.no(erro('sala'));espera.clear();guarda();if(p)P.desligar({para:p}).catch(()=>{});if(fecha&&!eu)P.fechar().catch(()=>{})}

  async function create(time,tempo){
    const meus=(await P.enderecos()).l;if(!meus.length)throw erro('semwifi');
    if(code)leave();eu=0;jog={};sala={v:1,id:novoId(),u0:uid,semente:Math.floor(Math.random()*1e9),tempo,time:{0:JSON.stringify(time)},on:{0:true}};
    try{await P.abrir({cartaz:cartaz()})}catch{sala=null;throw erro('rede')}
    code=codifica(meus[0]);guarda();pulso();return code;
  }
  async function join(c,time,onde){ // onde: endereço, quando a sala veio da lista
    if(code===c&&sala)return eu;
    let g=null;try{g=JSON.parse(localStorage.getItem(GUARDA))}catch{}
    if(g&&g.code===c&&!onde){ // volta para a sala de antes, mesmo depois de fechar o app
      if(!g.eu){eu=0;sala=g.sala;jog=g.jog||{};sala.on={0:true};try{await P.abrir({cartaz:cartaz()})}catch{throw erro('rede')}code=c;pulso();return 0}
      eu=1;ip=g.ip;id=g.id;jog={};sala=null;
      try{await liga()}catch(e){if(e.message==='sala')throw e;const q=(await P.procurar({ms:1500})).l.find(s=>s.cartaz.split(' ')[0]===id);if(!q)throw erro('rede');ip=q.ip;await liga()}
    }else{
      if(!time)throw erro('sala');
      const meus=(await P.enderecos()).l;if(!meus.length)throw erro('semwifi');
      const alvos=onde?[onde]:[...new Set(meus.map(m=>decodifica(c,m)).filter(Boolean))];if(!alvos.length)throw erro('sala');
      if(code)leave();eu=1;id='';jog={};sala=null;let e1=erro('sala');
      for(const a of alvos){if(meus.includes(a))continue;ip=a;try{await liga(JSON.stringify(time));e1=null;break}catch(e){e1=['cheia','versao'].includes(e.message)?e:erro('sala')}}
      if(e1)throw e1;
    }
    code=c;for(let i=0;!sala&&i<50;i++)await new Promise(r=>setTimeout(r,50)); // a sala chega logo depois do "pode entrar"
    if(!sala){limpa();throw erro('rede')}guarda();pulso();return 1;
  }
  function leave(){avisa=null;if(!code)return;if(ponta)fala(ponta,eu?{op:'sai',n:++n}:{s:null});sala=null;limpa(true)}
  const faz=q=>{if(eu)return code?pede(q):Promise.reject(erro('sala'));try{if(!sala)throw erro('sala');aplica(0,q);publica();return Promise.resolve()}catch(e){return Promise.reject(e)}};
  return {on:!!P,create,join,leave,
    watch(me,f){avisa=f;muda()},unwatch(){avisa=null},room:async()=>sala&&copia(sala),
    send:(k,t,p,m)=>faz({op:'joga',k,p,m}),undo:k=>faz({op:'desfaz',k}),showPower:(t,x)=>faz({op:'poder',t:x}),rematch:j=>faz({op:'rev',j}),
    plan:async(k,t)=>{const q=jog[k]?.[t];if(!q)throw erro('jogada');return copia(q)},
    salas:async()=>(await P.procurar({ms:1200})).l.filter(s=>/^[A-Z]{12} 0$/.test(s.cartaz)&&s.cartaz.slice(0,12)!==sala?.id).map(s=>({ip:s.ip,c:codifica(s.ip)}))};
})();
