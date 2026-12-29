// Desafios e prêmios. Uso: node testes/colecao.js
const fs=require('fs'),vm=require('vm');let ruim=0;const ok=(n,a,b)=>{const x=JSON.stringify(a)===JSON.stringify(b);if(!x)ruim++;console.log(x?'ok':'FALHOU',n,x?'':JSON.stringify(a)+' esperado '+JSON.stringify(b))};
const nova=(mem={},copa=null,livre=false)=>{const c={localStorage:{getItem:k=>mem[k]??null,setItem:(k,v)=>mem[k]=v}};vm.createContext(c);vm.runInContext(fs.readFileSync(__dirname+'/../docs/colecao.js','utf8').replace('LIVRE=true','LIVRE='+livre)+';this.C=Colecao',c);c.C.abre(copa);return c.C};
const P=(m={})=>({score:[3,2],form:['equ','equ'],team:[['sal','tpa','gel','man'],[]],round:18,plays:[],...m});
let mem={},C=nova(mem);
ok('cozinha livre',[C.tem('coz','campo'),C.tem('ban','campo'),C.quantos,C.total],[true,false,0,21]);
ok('primeira vitória libera o campo',C.venceu('esc',P()),['esc-campo']);
ok('segunda, por 2 gols, libera a bola',C.venceu('esc',P({score:[3,1]})),['esc-bola']);
ok('terceira libera os times',C.venceu('esc',P()),['esc-time']);
ok('nada se repete',C.venceu('esc',P({score:[3,0]})),[]);
ok('guardou',[nova(mem).quantos,nova(mem).vitorias('esc')],[3,3]);
for(const [s,m] of [['ban',{plays:[{use:[{k:'mel'},null]},{use:[null,{k:'ven'}]},{use:[{k:'ima'},null]}]}],['qua',{score:[1,0]}],['sal',{form:['ata','equ']}],['lav',{team:[['man','man','sal','gel'],[]]}],['gar',{score:[3,1]}],['jar',{form:['ret','equ']}]]){
  ok(s+': sem o feito não ganha a bola',C.venceu(s,P({score:[2,1]})),[s+'-campo']);ok(s+': com o feito ganha a bola',C.venceu(s,P({score:[2,1],...m})),[s+'-bola'])}
ok('sem taça não troca',C.troca('ban','time'),false);C.taca();ok('taça vale um prêmio',[C.vales,C.troca('ban','time'),C.tem('ban','time'),C.vales],[1,true,true,0]);
C.taca();ok('não troca o que já tem',[C.troca('ban','time'),C.vales],[false,1]);ok('não troca a cozinha nem lixo',[C.troca('coz','campo'),C.troca('xxx','bola')],[false,false]);
for(let i=0;i<9;i++)C.taca();ok('taças não passam do que falta',C.vales,21-C.quantos);for(const s of C.SALAS)for(const t of C.TIPOS)C.troca(s,t);ok('coleção completa',[C.quantos,C.vales],[21,0]);
const D=nova({}, {tacas:1,eu:'coz0',liga:[[['coz0','ban1',3,1]],[['jar0','coz0',2,2]],[['qua1','coz0',0,3]],[['sal0','esc1',3,0]]],mata:[]});
ok('quem já jogava leva o que ganhou',[D.quantos,D.vales,D.tem('ban','campo'),D.tem('qua','campo'),D.tem('jar','campo'),D.tem('sal','campo')],[2,1,true,true,false,false]);
ok('memória estragada não quebra',nova({'peteleco-colecao':'{{'}).quantos,0);
{const m={},L=nova(m,null,true);ok('fase de testes: tudo liberado, sem anunciar prêmio',[L.tem('jar','time'),L.tem('ban','bola'),L.venceu('esc',P()),L.vales],[true,true,[],0]);ok('fase de testes: a vitória fica guardada para depois',nova(m).tem('esc','campo'),true)}
console.log(ruim?ruim+' problema(s)':'tudo certo');process.exit(ruim?1:0);
