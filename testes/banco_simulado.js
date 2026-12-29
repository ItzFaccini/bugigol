const F=require('firebase-server'),fs=require('fs');const S=F.default||F;
const s=new S(5055,'localhost',{});
try{s.setRules(JSON.parse(fs.readFileSync(__dirname+'/../database.rules.json')))}catch(e){console.log('REGRAS',e.message)}
const http=require('http'),path=require('path');
http.createServer((q,r)=>{if(q.url==='/dump')return s.getValue().then(v=>r.end(JSON.stringify(v)));const f=path.join(__dirname+'/../docs',q.url.split('?')[0]==='/'?'index.html':q.url.split('?')[0]);
 fs.readFile(f,(e,d)=>{if(e){r.statusCode=404;return r.end()}r.setHeader('content-type',f.endsWith('js')?'text/javascript':'text/html; charset=utf-8');r.end(d)})}).listen(8080);
// quedas de conexão (onDisconnect), que o firebase-server não faz sozinho
s.wss.on('connection',ws=>{let uid='';const fila=new Map();
  ws.on('message',m=>{let q;try{q=JSON.parse(m.toString())}catch{return}if(!q?.d)return;const {a,b,r}=q.d;
    if(a==='auth'||a==='gauth')try{const j=JSON.parse(Buffer.from(b.cred.split('.')[1],'base64').toString());uid=j.user_id||j.sub}catch{}
    if(a!=='o'&&a!=='oc')return;const p=b.p.replace(/^\/|\/$/g,'');if(a==='o')fila.set(p,b.d);else for(const k of [...fila.keys()])if(k===p||k.startsWith(p+'/'))fila.delete(k);
    const t=JSON.stringify({t:'d',d:{r,b:{s:'ok',d:{}}}});ws.send('1');ws.send(t)});
  ws.on('close',()=>{for(const [p,d] of fila){const x=s.targaryen.as({uid}).write('/'+p,d,Date.now());if(!x.allowed){console.log('queda recusada',p,uid);continue}s.targaryen=x.newDatabase;s.baseRef.child(p).set(d)}});
});
