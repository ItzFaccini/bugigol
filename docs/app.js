/* Bugigol no app Android: conversa com a parte nativa (app/android/.../Casa.java). No navegador, App.on é falso e nada muda. */
const App=(()=>{
  const cap=window.Capacitor,on=!!cap?.isNativePlatform?.(),N=on?cap.Plugins:{},site='https://jogabugigol.github.io/';
  const b64=b=>new Promise((y,n)=>{const r=new FileReader();r.onload=()=>y(r.result.slice(r.result.indexOf(',')+1));r.onerror=n;r.readAsDataURL(b)});
  async function envia(blob){ // o vídeo passa em pedaços, para não pesar na memória
    const T=3*256*1024;for(let i=0;i<blob.size;i+=T)await N.Casa.parte({dados:await b64(blob.slice(i,i+T)),novo:i===0});
  }
  const corte={l:0,r:0}; // espaço da câmera do celular, em cada lado da tela
  if(on){const usa=q=>{if(!q)return;corte.l=q.l||0;corte.r=q.r||0;const s=document.documentElement.style;s.setProperty('--cl',corte.l+'px');s.setProperty('--cr',corte.r+'px');dispatchEvent(new Event('resize'))};N.Casa.addListener('corte',usa);N.Casa.corte().then(usa).catch(()=>{})}
  const loja='https://play.google.com/store/apps/details?id=com.bugigol.jogo',insta='https://www.instagram.com/jogabugigol/';
  const link=f=>{if(on&&N.App){N.App.addListener('appUrlOpen',q=>f(q.url));N.App.getLaunchUrl?.().then(q=>q?.url&&f(q.url)).catch(()=>{})}}; // convite aberto direto no app
  return {on,site,loja,insta,corte,link,perfil:async()=>{try{return on?(await N.Casa.perfil())?.nome||'':''}catch{return ''}}, // nome do Play Games; vazio se não houver
    lan:on&&N.Lan||null,
    salvar:async(blob,nome)=>{await envia(blob);return N.Casa.salvarVideo({nome})},
    mandar:async(blob,nome)=>{await envia(blob);return N.Casa.compartilharVideo({nome})},
    texto:texto=>N.Casa.compartilharTexto({texto}),
    voltar:f=>{if(on)N.App.addListener('backButton',()=>{if(!f())N.App.minimizeApp()})}};
})();
