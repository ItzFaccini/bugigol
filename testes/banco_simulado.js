const F=require('firebase-server'),fs=require('fs');const S=F.default||F;
const s=new S(5055,'localhost',{});
try{s.setRules(JSON.parse(fs.readFileSync(__dirname+'/../database.rules.json')))}catch(e){console.log('REGRAS',e.message)}
const http=require('http'),path=require('path');
http.createServer((q,r)=>{if(q.url==='/dump')return s.getValue().then(v=>r.end(JSON.stringify(v)));const f=path.join(__dirname+'/../public',q.url.split('?')[0]==='/'?'index.html':q.url.split('?')[0]);
 fs.readFile(f,(e,d)=>{if(e){r.statusCode=404;return r.end()}r.setHeader('content-type',f.endsWith('js')?'text/javascript':'text/html; charset=utf-8');r.end(d)})}).listen(8080);
