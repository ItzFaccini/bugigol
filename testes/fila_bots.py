# Mesas com fila, com vários jogadores simulados. Ligue antes o banco_simulado.js.
import asyncio,json,sys,time,urllib.request
from playwright.async_api import async_playwright
H="{const d=dropItem;window.dropItem=(g,r)=>{window.GG=g;return d(g,r)}};0"
dump=lambda:json.loads(urllib.request.urlopen('http://localhost:8080/dump').read()) or {}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');erros=[]
        async def nova(uid):
            ctx=await b.new_context(viewport={'width':800,'height':500});await ctx.add_init_script(f"window.TESTE_ONLINE={{port:5055,uid:'{uid}'}}")
            pg=await ctx.new_page();pg.uid=uid;pg.on('pageerror',lambda e:(erros.append(str(e)),print(uid,'ERRO',e)));await pg.goto('http://localhost:8080/',wait_until='domcontentloaded');await pg.evaluate(H);return pg
        async def entra(pg):
            await pg.click('text=Jogar online');await pg.click('text=Entrar na fila');await pg.click('#c0');await pg.wait_for_timeout(500)
        tit=lambda pg:pg.evaluate("(()=>{const o=document.getElementById('over');return o.hidden?'':document.querySelector('#card h2')?.textContent||'casa'})()")
        msg=lambda pg:pg.evaluate("document.querySelector('#card p')?.textContent||''")
        sala=lambda pg:pg.evaluate("JSON.parse(localStorage.getItem('peteleco-sala')||'[\"\"]')[0]")
        async def ate(f,t=30):
            t0=time.time()
            while time.time()-t0<t:
                if await f():return True
                await asyncio.sleep(.15)
            return False
        async def jogando(*l):
            async def f():return all([await pg.evaluate("document.getElementById('over').hidden&&!!window.GG?.mesa&&!GG.fim") for pg in l])
            return await ate(f)
        async def acaba(A,B,placar): # leva a partida ao fim com este placar, do ponto de vista de A
            la=await A.evaluate("GG.net.me")
            for pg in (A,B):
                await pg.wait_for_selector('#ok:visible',timeout=20000);await pg.evaluate("s=>{GG.score=s;GG.round=25;GG.aims=GG.aims.map(()=>null)}",placar if la==0 else placar[::-1])
            for pg in (A,B):await pg.evaluate("document.getElementById('ok').click()")
            async def f():return all([(await tit(pg)) in('Você venceu!','Você perdeu','Empate!') for pg in(A,B)])
            return await ate(f)
        def ok(n,v,x=''):
            print('ok' if v else 'FALHOU',n,x if not v else '');v or erros.append(n)
        A,B,C,D=[await nova(u) for u in 'abcd']
        await entra(A);ok('sozinho espera',await tit(A)=='Você está na fila',await tit(A));print('  ',await msg(A))
        await A.click('#c0');await A.wait_for_timeout(700);ok('joga contra o computador enquanto espera',await A.evaluate("GG.solo===true"))
        await entra(B);ok('chegou adversário, os dois na mesma mesa',await jogando(A,B) and await sala(A)==await sala(B)!='',[await sala(A),await sala(B),await tit(A),await tit(B)])
        await A.wait_for_timeout(500);print('  ',await A.inner_text('#tip'));ok('mesa marcada como cheia',list(dump()['mesas'].values())[0].get('cheia')==True)
        ok('mesmo campo e times',await A.evaluate("GG.skin+GG.room")==await B.evaluate("GG.skin+GG.room"))
        await entra(C);ok('terceiro espera',await tit(C)=='Você está na fila');print('  ',await msg(C))
        ok('A ganha de B',await acaba(A,B,[2,0]));print('  A:',await msg(A));print('  B:',await msg(B))
        await A.click('#c0');ok('vencedor A joga com C, que esperava',await jogando(A,C) and await sala(A)==await sala(C),[await tit(A),await tit(C)])
        print('  C vê:',await C.inner_text('#tip'))
        async def f():return await tit(B)=='Você está na fila'
        ok('perdedor B volta para a fila',await ate(f,20),await tit(B));print('  ',await msg(B))
        ok('A ganha de C',await acaba(A,C,[2,1]));print('  A:',await msg(A))
        # C, que perdeu, aperta primeiro; mesmo assim B deve ficar para o vencedor
        await C.click('#c0');await C.wait_for_timeout(2500);await A.click('#c0');ok('mesmo com o perdedor mais rápido, B joga com o vencedor',await jogando(A,B) and await sala(A)==await sala(B),[await tit(A),await tit(B),await tit(C)])
        await C.click('text=Sair da fila');await C.wait_for_timeout(500);ok('C saiu e a lista ficou só com a mesa cheia',[q.get('cheia') for q in dump()['mesas'].values()]==[True],dump().get('mesas'))
        ok('B ganha de A',await acaba(B,A,[1,0]));await A.click('#c0');await B.click('#c0');ok('sem ninguém na fila, revanche na mesma sala',await jogando(A,B) and await A.evaluate("GG.net.j")==1==await B.evaluate("GG.net.j"),[await tit(A),await tit(B)])
        await A.wait_for_timeout(500);print('  A vê:',await A.inner_text('#tip'))
        # empate: fica quem tem mais vitórias (B)
        ok('empate',await acaba(A,B,[1,1]));print('  A:',await msg(A));print('  B:',await msg(B));ok('no empate fica B',('fica na mesa' in await msg(B)) and 'fim da fila' in await msg(A))
        await entra(D);ok('sem clicar, a contagem anda e B joga com D',await jogando(B,D) and await sala(B)==await sala(D),[await tit(A),await tit(B),await tit(D)])
        # D sai no meio
        await D.click('#gear');await D.click('text=Sair da mesa')
        ok('D saiu no meio: B vence',await ate(lambda:tem(B,'Você venceu!'),10),await tit(B));print('  ',await msg(B))
        await B.click('#c0');ok('B segue com A',await jogando(A,B),[await tit(A),await tit(B)])
        # A fecha o jogo e volta logo
        await A.goto('http://localhost:8080/',wait_until='domcontentloaded');await A.evaluate(H);await A.wait_for_timeout(1500);print('  B com A fora:',await B.inner_text('#msg'));await A.click('text=Voltar à sala');ok('A fechou e voltou a tempo',await jogando(A,B),[await tit(A),await tit(B)])
        # A perde a conexão por mais de 30 segundos
        await A.evaluate("firebase.database().goOffline()");t0=time.time();ok('A sumiu: B vence',await ate(lambda:tem(B,'Você venceu!'),45),await tit(B));print('   em',round(time.time()-t0),'s:',await msg(B))
        await A.evaluate("firebase.database().goOnline()");ok('A volta e fica sabendo',await ate(lambda:tem(A,'Você perdeu a vez'),10),await tit(A))
        await B.click('#c0');await B.wait_for_timeout(1500);ok('B fica esperando',await tit(B)=='Você está na fila',await tit(B))
        # queda enquanto espera: a mesa antiga some e o jogo volta sozinho para a fila
        m0=list(dump()['mesas']);await B.evaluate("firebase.database().goOffline()");await B.wait_for_timeout(3500);m1=list(dump().get('mesas') or {});ok('caiu esperando: troca de mesa sozinho',len(m1)==1 and m1!=m0,[m0,m1])
        # página fechada enquanto espera
        await B.context.close();await asyncio.sleep(1);ok('fechou esperando: nada sobra',not dump().get('mesas') ,dump().get('mesas'))
        # muita gente ao mesmo tempo
        L=[await nova(f'm{i}') for i in range(8)];await asyncio.gather(*[entra(pg) for pg in L]);await asyncio.sleep(12)
        par={};[par.setdefault(await sala(pg),[]).append(pg.uid) for pg in L];ok('8 chegando juntos formam 4 mesas',sorted(len(v) for v in par.values())==[2,2,2,2] and '' not in par,par)
        async def tudo(i):
            for v in range(3):
                for t in range(200):
                    if await L[i].evaluate("!!window.GG?.mesa&&!GG.fim&&!document.getElementById('ok').hidden&&document.getElementById('over').hidden"):
                        await L[i].evaluate("s=>{GG.score=s;GG.round=25;GG.aims=GG.aims.map(()=>null);document.getElementById('ok').click()}",[2,v%2] if True else 0);break
                    await asyncio.sleep(.15)
                for t in range(200):
                    if await tit(L[i]) in('Você venceu!','Você perdeu'):await asyncio.sleep((i*7%5)*.4);await L[i].evaluate("document.getElementById('c0').click()");break
                    await asyncio.sleep(.15)
        await asyncio.gather(*[tudo(i) for i in range(8)]);await asyncio.sleep(25)
        par={};[par.setdefault(await sala(pg),[]).append(pg.uid) for pg in L];print('   depois de 3 partidas cada:',par,[await tit(pg) for pg in L]);ok('ninguém ficou perdido',all(len(v)==2 for k,v in par.items()) and '' not in par,par)
        d=dump();ok('sem lixo na lista',len(d.get('mesas') or {})==4,d.get('mesas'))
        print('PROBLEMAS:',erros or 'nenhum');await b.close()
async def tem(pg,t):return await pg.evaluate("t=>!document.getElementById('over').hidden&&document.querySelector('#card h2')?.textContent===t",t)
asyncio.run(main())
