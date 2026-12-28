/* Peteleco FC: monta um vídeo MP4 no próprio aparelho, sem mandar nada para a internet.
   make({w,h,fps,frames,paint,sound,tick,stop}): paint(i) desenha o quadro i e devolve o canvas;
   sound(segundos) devolve o áudio pronto; tick(0 a 1) avisa o andamento; stop() diz se é para desistir. */
const Video=(()=>{
  const ok=()=>'VideoEncoder' in window&&'VideoFrame' in window;
  const lib=()=>window.Mp4Muxer?Promise.resolve():new Promise((y,n)=>{const s=document.createElement('script');s.src='vendor/mp4-muxer.js';s.onload=y;s.onerror=()=>{s.remove();n(new Error('muxer'))};document.head.append(s)});
  const ch=new MessageChannel(),wait=[];ch.port1.onmessage=()=>wait.shift()?.();
  const breathe=()=>new Promise(r=>{wait.push(r);ch.port2.postMessage(0)}); // solta a tela sem parar se a aba ficar escondida
  async function pick(E,list){for(const [name,cfg] of list)try{if((await E.isConfigSupported(cfg)).supported)return [name,cfg]}catch{}return null}
  async function make({w,h,fps,frames,paint,sound,tick,stop}){
    await lib();const len=frames/fps,base={width:w,height:h,bitrate:w>720?6e6:4e6,framerate:fps};
    const v=await pick(VideoEncoder,[...['avc1.640028','avc1.4d0028','avc1.420028','avc1.4d001f','avc1.42001f','avc1.42e01f'].map(codec=>['avc',{...base,codec,avc:{format:'avc'}}]),['vp9',{...base,codec:'vp09.00.40.08'}]]);
    if(!v)throw new Error('codec');
    let au=null;if('AudioEncoder' in window&&sound){const a={sampleRate:48000,numberOfChannels:1,bitrate:96000};au=await pick(AudioEncoder,[['aac',{...a,codec:'mp4a.40.2'}],['opus',{...a,codec:'opus'}]])}
    const target=new Mp4Muxer.ArrayBufferTarget(),mux=new Mp4Muxer.Muxer({target,fastStart:'in-memory',firstTimestampBehavior:'offset',video:{codec:v[0],width:w,height:h,frameRate:fps},...(au?{audio:{codec:au[0],sampleRate:48000,numberOfChannels:1}}:{})});
    let bad=null;const err=e=>bad=bad||e,ve=new VideoEncoder({output:(k,m)=>mux.addVideoChunk(k,m),error:err});let ae=null;
    try{
      ve.configure(v[1]);
      for(let i=0;i<frames;i++){
        if(stop())return null;
        const f=new VideoFrame(paint(i),{timestamp:Math.round(i*1e6/fps),duration:Math.round(1e6/fps)});ve.encode(f,{keyFrame:i%(fps*2)===0});f.close();
        do await breathe();while(ve.encodeQueueSize>6&&!bad&&!stop());
        if(bad)throw bad;tick((i+1)/frames);
      }
      if(au){
        const d=(await sound(len)).getChannelData(0);ae=new AudioEncoder({output:(k,m)=>mux.addAudioChunk(k,m),error:err});ae.configure(au[1]);
        for(let i=0;i<d.length;i+=4800){const q=d.slice(i,i+4800),x=new AudioData({format:'f32-planar',sampleRate:48000,numberOfFrames:q.length,numberOfChannels:1,timestamp:Math.round(i*1e6/48000),data:q});ae.encode(x);x.close()}
        await ae.flush();
      }
      await ve.flush();if(bad)throw bad;if(stop())return null;
      mux.finalize();return new Blob([target.buffer],{type:'video/mp4'});
    }finally{for(const e of [ve,ae])if(e&&e.state!=='closed')e.close()}
  }
  return {ok,make};
})();
