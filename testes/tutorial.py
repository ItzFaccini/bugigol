# Tutorial com miras boas e ruins: em cada passo, quantas tentativas até dar certo. Uso: python3 testes/tutorial.py [pasta para fotos]
import asyncio,sys
from pathlib import Path
from playwright.async_api import async_playwright
D=Path(__file__).resolve().parent.parent/'docs';FOTO=sys.argv[1] if len(sys.argv)>1 else ''
T=(D/'index.html').read_text().replace("function options(){","window.EV=s=>eval(s);\nfunction options(){",1)
SIMULA="""()=>{const o=[];for(let n=1;n<LESSON.length;n++){const L=LESSON[n];let pior=0,soma=0,N=0,sem=0;
 {tutorial();lesson.start(n);if(!L.ok(...(()=>{const s=simulate(G,G.aims,[null,null]);return [s.w,s.g]})())===false&&!L.etiqueta)sem=1}
 for(let k=0;k<60;k++){tutorial();lesson.start(n);G.miss=0;let t=0,ok=false;
  while(!ok&&t<6){t++;const m=G.miss;if(L.vento)G.use[0]={k:'ven',slot:0,...inside(Math.random()*W,Math.random()*H),dx:1,dy:0};else{const i=L.only[0],a=Math.random()*6.283,f=30+Math.random()*210;G.aims[i]=[Math.cos(a)*f,Math.sin(a)*f]}
   lesson.go();const w=newWorld(G,G.aims,G.use);w.half=150;let g=-1;while(g<0&&!ended(w))g=step(w);ok=L.ok(w,g);anim=null;const mm=(m||0)+1;lesson.start(n);G.miss=mm}
  pior=Math.max(pior,ok?t:99);soma+=t;N++}
 o.push([n,'média',+(soma/N).toFixed(2),'pior',pior,sem?'ATENÇÃO: dá certo sem fazer nada':''].join(' '))}return o}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');er=[]
        async def nova(w=891,h=412):
            c=await b.new_context(viewport={'width':w,'height':h});g=await c.new_page();await g.route('**/index.html',lambda r:r.fulfill(body=T,content_type='text/html'));g.on('pageerror',lambda e:(er.append(str(e)),print('ERRO',e)));await g.goto((D/'index.html').as_uri(),wait_until='domcontentloaded');await g.wait_for_timeout(400);return g
        g=await nova();r=await g.evaluate(f"EV({SIMULA!r})()");print('\n'.join(r));er+=[x for x in r if '99' in x or 'ATEN' in x]
        if FOTO:
            for w,h in ((891,412),(640,360),(390,800)):
                g=await nova(w,h);J=lambda x:g.evaluate('x=>void EV(x)',x)
                await J('tutorial()')
                for n in range(1,6):
                    await J(f'lesson.start({n})');await g.wait_for_timeout(900);await g.screenshot(path=f'{FOTO}/{w}-t{n}.png')
                await J("lesson.start(2);G.aims[0]=[200,0];lesson.go()");await g.wait_for_timeout(2300);await g.screenshot(path=f'{FOTO}/{w}-t2b.png')
                await g.click('#pula');await g.wait_for_timeout(300);await g.screenshot(path=f'{FOTO}/{w}-tp.png')
                await J('estreia()');await g.wait_for_timeout(300);await g.screenshot(path=f'{FOTO}/{w}-t6.png');await g.click('#c0');await g.wait_for_timeout(700);await g.screenshot(path=f'{FOTO}/{w}-t7.png')
                await J("G.round=20;G.end={b:copy(G.b),items:[],inv:[[],[]]};G.phase='done';G.last=-1;after(-1)");await g.wait_for_timeout(300);await g.screenshot(path=f'{FOTO}/{w}-t8.png');await g.click('#c0');await g.wait_for_timeout(500);print(w,await g.inner_text('#round'),await g.evaluate("EV('G.phase')"))
        print('PROBLEMAS:',er or 'nenhum');await b.close()
asyncio.run(main())
