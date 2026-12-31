# Campeonatos inteiros simulados, nos dois tamanhos e em todas as dificuldades. Uso: python3 testes/campeonato.py [pasta para fotos]
import asyncio,json,sys
from pathlib import Path
from playwright.async_api import async_playwright
U=(Path(__file__).resolve().parent.parent/'docs/index.html').as_uri();FOTO=sys.argv[1] if len(sys.argv)>1 else ''
SIMULA="""([n,dif,forca,cor])=>{ // joga até o fim, com placares sorteados para nós
  const er=[],ok=(v,t)=>v||er.push(t);newCup('coz0',n,dif,cor);const RR=cor?15:7,CL=cor?8:4;const G0=G;let feitos=0,niveis='';
  ok(K.ids.length===n&&new Set(K.ids).size===n,'times');if(n===16&&!cor)for(const g of [0,8])ok(new Set(K.ids.slice(g,g+8).map(i=>i.slice(0,3))).size===8,'um time por cômodo no grupo');
  while(!K.fim&&feitos<30){
    const f=fase(),adv=foe(),j=jogos();ok(adv&&adv!==K.eu,'adversário');ok(new Set(j.flat()).size===j.length*2&&!j.flat().includes(undefined),'jogos da vez');
    niveis+=nivel();try{cup();cupCard()}catch(e){ok(false,'apresentar '+adv+': '+e.message)}G=cupMatch();const v=Math.random()<forca;G.score=f?(v?[2,1]:[1,2]):(v?[2,0]:Math.random()<.4?[1,1]:[0,1]);feitos++;cupEnd();G=null;cup();
  }
  ok(K.fim==='fora'||K.fim==='perdeu'||(K.mata.at(-1).length===2&&K.mata.at(-1).flat().includes(K.eu)),'joga a final ou o terceiro lugar');if(K.mata.at(-1).length===2){const L=lugares();ok(new Set(L).size===3,'três no pódio');ok((K.fim==='ganhou')===(L[0]===K.eu)&&(K.fim==='segundo')===(L[1]===K.eu)&&(K.fim==='terceiro')===(L[2]===K.eu),'lugar certo '+K.fim)}const t=[0,1].slice(0,cor?1:n/8).map(g=>tabela(g).map(q=>q.id));ok(K.liga.length===RR&&K.liga.every(r=>r.length===n/2),'rodadas');t.forEach((l,g)=>tabela(g).forEach(q=>ok(q.j===RR,'jogos por time')));
  const cl=t.flatMap(l=>l.slice(0,CL));ok(K.mata.length===(n===16?3:2)&&K.mata[0].length===(n===16?4:2),'mata');ok(JSON.stringify([...new Set(K.mata[0].flatMap(m=>m.slice(0,2)))].sort())===JSON.stringify([...cl].sort()),'classificados certos');
  if(n===16&&!cor)for(const [a,b] of K.mata[0])ok((K.ids.indexOf(a)>7)!==(K.ids.indexOf(b)>7),'quartas entre grupos');
  ok(K.mata.at(-1).length===2,'final e terceiro lugar');ok((K.fim==='fora')===!cl.includes(K.eu),'fora só se não classificou');cup('tabela');cup();G=G0;
  return {er,jogos:feitos,fim:K.fim,niveis};
}"""
TEXTO=(Path(__file__).resolve().parent.parent/'docs/index.html').read_text();FIM=TEXTO.rindex('</script>');I=TEXTO.rindex('})();',0,FIM) if '})();' in TEXTO[FIM-400:FIM] else TEXTO.rindex('}',0,FIM)
TEXTO=TEXTO[:I]+';window.DENTRO=(t,x)=>eval(t)(x);'+TEXTO[I:] # porta para os testes: o código da página é fechado
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');erros=[]
        async def nova(w=1000,h=600,guarda=None,tema='light'):
            c=await b.new_context(viewport={'width':w,'height':h},color_scheme=tema)
            if guarda:await c.add_init_script(f"if(!localStorage.getItem('peteleco-copa'))localStorage.setItem('peteleco-copa',{json.dumps(json.dumps(guarda))})")
            g=await c.new_page();await g.route('**/index.html',lambda r:r.fulfill(body=TEXTO,content_type='text/html'));g.on('pageerror',lambda e:(erros.append(str(e)),print('ERRO',e)));await g.goto(U,wait_until='domcontentloaded');await g.wait_for_timeout(300);return g
        g=await nova()
        for n,cor in ((8,False),(16,False),(16,True)):
            for dif in (0,1,2,3):
                r=[await g.evaluate('a=>DENTRO(a[0],a[1])',[SIMULA,[n,dif,f,cor]]) for f in (.2,.5,.8,1)*(8 if dif==3 else 3)];er=[e for q in r for e in q['er']];erros+=er
                nv={q['niveis'] for q in r if q['jogos']==(18 if cor else 10 if n==16 else 9)};certo={('0'*5+'1'*10 if cor else '0001111')+'2'*(3 if n==16 else 2)} if dif==3 else {str(dif)*(18 if cor else 10 if n==16 else 9)}
                if nv-certo:erros.append(f'dificuldade {nv}')
                print(n,'todos contra todos,' if cor else 'times, dificuldade',dif,'| campeonatos',len(r),'| fins',{k:sum(q['fim']==k for q in r) for k in('fora','perdeu','quarto','terceiro','segundo','ganhou')},'| níveis',sorted(nv),'| problemas',er or 'nenhum')
        # campeonato começado na versão antiga continua de onde estava
        ids=['coz0','ban0','esc1','qua0','sal1','lav0','gar1','jar0'];g=await nova(guarda={'v':2,'eu':'coz0','ids':ids,'liga':[],'mata':[],'fim':'','tacas':2,'f':{i:1 for i in ids},'campo':'coz'})
        await g.click('text=Jogar offline');await g.click('#card >> text=Campeonato');await g.wait_for_timeout(200);t=await g.inner_text('#card');print('antigo:',t.split('\n')[0],await g.evaluate("DENTRO('()=>nivel()')"));'rodada 1 de 7' in t or erros.append('campeonato antigo')
        if FOTO:
            for w,h,tema in ((1000,600,'dark'),(891,412,'light'),(640,360,'light'),(390,844,'light')):
                g=await nova(w,h,tema=tema);dentro=lambda t:g.evaluate('t=>DENTRO(t)',t);foto=lambda n:g.screenshot(path=f'{FOTO}/{w}-{n}.png')
                await g.click('text=Jogar offline');await g.click('#card >> text=Campeonato');await g.wait_for_timeout(200);await g.click('#tam [data-v="16"]');await g.click('#dif [data-v="2"]');await foto('a');await g.click('text=Começar');await g.wait_for_timeout(200);await foto('b')
                await dentro("()=>{for(let i=0;i<7;i++){G=cupMatch();G.score=[2,0];cupEnd()}G=null;cup('tabela')}");await foto('c');await dentro('()=>cup()');await foto('d');await dentro("()=>{for(let i=0;i<2;i++){G=cupMatch();G.score=[2,0];cupEnd()}G=null;cup()}");await foto('e')
        print('PROBLEMAS:',erros or 'nenhum');await b.close()
asyncio.run(main())
