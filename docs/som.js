/* Peteleco FC: som. Tudo é gerado na hora, sem arquivos.
   Um material só para todos: copo de vidro numa mesa de madeira.
   slide(v) arrasta, knock(f) bate, toast() brinda no gol. */
const Som=(()=>{
  let a=null,out,drag,low,high,off=false;
  function make(ctx){ // monta a mesa de som; ctx pode ser de teste, sem alto-falante
    const n=ctx.sampleRate*3,buf=ctx.createBuffer(1,n,ctx.sampleRate),d=buf.getChannelData(0);
    let b=0,grip=1,next=0; // o copo prende e solta na madeira: ruído em pequenos trancos
    for(let i=0;i<n;i++){
      if(i>=next){grip=.35+Math.random()*.65;next=i+ctx.sampleRate*(.004+Math.random()*.014)}
      b=b*.93+(Math.random()*2-1)*.07;d[i]=b*3.2*grip+(Math.random()*2-1)*.12*grip;
    }
    for(let i=0,m=ctx.sampleRate*.05|0;i<m;i++){const f=i/m;d[i]=d[i]*f+d[n-m+i]*(1-f)} // emenda sem estalo
    const o=ctx.createGain(),lim=ctx.createDynamicsCompressor();o.gain.value=.9;o.connect(lim);lim.connect(ctx.destination);
    const s=ctx.createBufferSource(),g=ctx.createGain(),l=ctx.createBiquadFilter(),h=ctx.createBiquadFilter(),hg=ctx.createGain();
    s.buffer=buf;s.loop=true;s.loopEnd=(n-ctx.sampleRate*.05)/ctx.sampleRate;
    l.type='bandpass';l.frequency.value=420;l.Q.value=.7;h.type='bandpass';h.frequency.value=2100;h.Q.value=9;hg.gain.value=.5;g.gain.value=0;
    s.connect(l);l.connect(g);s.connect(h);h.connect(hg);hg.connect(g);g.connect(o);s.start();
    return {out:o,drag:g,low:l,high:h};
  }
  function wake(){ // o navegador só libera som depois de um toque
    if(!a){const C=window.AudioContext||window.webkitAudioContext;if(!C)return;try{a=new C();({out,drag,low,high}=make(a));out.gain.value=off?0:.9}catch{a=null;return}}
    if(a.state==='suspended'&&!document.hidden)a.resume().catch(()=>{});
  }
  const DRAG=.75; // volume do arrastar
  function pull(n,t,v){v=Math.min(1,v);n.drag.gain.setTargetAtTime(v<.01?0:DRAG*(.12+v*.6),t,v<.01?.05:.03);n.low.frequency.setTargetAtTime(300+v*420,t,.05);n.high.frequency.setTargetAtTime(1700+v*900,t,.05)}
  function slide(v){if(a)pull({drag,low,high},a.currentTime,v)} // v de 0 (parado) a 1
  function ding(ctx,dest,t,f,vol,len){ // vidro: poucas notas desafinadas entre si, que somem rápido
    for(const [m,g,l] of [[1,1,1],[2.71,.45,.55],[5.15,.2,.3]]){const o=ctx.createOscillator(),e=ctx.createGain();o.frequency.value=f*m;e.gain.setValueAtTime(0,t);e.gain.linearRampToValueAtTime(vol*g,t+.002);e.gain.exponentialRampToValueAtTime(.0001,t+len*l);o.connect(e);e.connect(dest);o.start(t);o.stop(t+len*l+.02)}
  }
  function hit(ctx,dest,t,f){ // batida: madeira grave por baixo, vidro curto por cima
    const o=ctx.createOscillator(),e=ctx.createGain();o.frequency.setValueAtTime(210,t);o.frequency.exponentialRampToValueAtTime(95,t+.07);e.gain.setValueAtTime(.55*f,t);e.gain.exponentialRampToValueAtTime(.0001,t+.11);o.connect(e);e.connect(dest);o.start(t);o.stop(t+.13);
    ding(ctx,dest,t,980+Math.random()*240,.16*f,.12+.1*f);
  }
  let last=0;
  function knock(f){if(!a||off||a.state!=='running'||a.currentTime-last<.025)return;last=a.currentTime;hit(a,out,last,force(f))}
  const cling=(ctx,dest,t)=>[0,.13,.26].forEach((s,i)=>ding(ctx,dest,t+s,[1050,1320,1760][i],.2,.9)),force=f=>Math.min(1,Math.max(.12,f));
  function toast(){if(!a||off)return;cling(a,out,a.currentTime)}
  function track(ev,len){ // os mesmos sons, montados de uma vez para o vídeo; ev: [segundo, nome, valor]
    const x=new OfflineAudioContext(1,Math.ceil(len*48000),48000),n=make(x);
    for(const [t,k,v] of ev)k==='slide'?pull(n,t,v):k==='knock'?hit(x,n.out,t,force(v)):cling(x,n.out,t);
    return x.startRendering();
  }
  function mute(v){off=v;if(a)out.gain.setTargetAtTime(v?0:.9,a.currentTime,.02)}
  document.addEventListener('visibilitychange',()=>{if(a)document.hidden?a.suspend().catch(()=>{}):a.resume().catch(()=>{})});
  addEventListener('pointerdown',wake,true);addEventListener('keydown',wake,true);
  return {slide,knock,toast,mute,track,make,hit,ding};
})();
