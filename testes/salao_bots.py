# Salão de 40 mesas com sala de espera, com vários jogadores simulados. Ligue antes o banco_simulado.js.
import asyncio,json,time,urllib.request
from playwright.async_api import async_playwright
H="{const d=dropItem;window.dropItem=(g,r)=>{window.GG=g;return d(g,r)}};0"
dump=lambda:json.loads(urllib.request.urlopen('http://localhost:8080/dump').read()) or {}
def mesas():
    m=dump().get('mesas') or {};return {int(k):v for k,v in (m.items() if isinstance(m,dict) else enumerate(m)) if v}
espera=lambda:list((dump().get('espera') or {}).keys())
PRONTO="""(()=>{const b=document.getElementById('c0');if(document.getElementById('prazo')&&b?.textContent.startsWith('Pronto'))b.click()})()""" # os 60 segundos de escolha antes da partida
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');erros=[]
        def ok(n,v,x=''):
            print('ok' if v else 'FALHOU',n,x if not v else '');v or erros.append(n)
        async def nova(uid,col=None,reserva=0,busca=''):
            ctx=await b.new_context(viewport={'width':1000,'height':600});await ctx.add_init_script(f"window.TESTE_ONLINE={{port:5055,uid:'{uid}',reserva:{reserva}}};{('localStorage.setItem(\"peteleco-colecao\",'+json.dumps(json.dumps(col))+')') if col else ''}")
            pg=await ctx.new_page();pg.uid=uid;pg.on('pageerror',lambda e:(erros.append(str(e)),print(uid,'ERRO',e)));await pg.goto('http://localhost:8080/'+busca,wait_until='domcontentloaded');await pg.evaluate(H);return pg
        async def escolhe(pg,k,v): # seletor de setas: anda até o item
            for _ in range(20):
                if await pg.get_attribute(f'[data-sel="{k}"]','data-v')==v:return
                await pg.click(f'[data-sel="{k}"] [data-d="1"]')
            raise Exception(f'não achei {k} {v}')
        async def entra(pg):
            await pg.click('text=Jogar online');await pg.click('text=Ir para o salão');await pg.click('text=Ir para as mesas');await pg.wait_for_selector('#recado')
        async def ate(f,t=30):
            t0=time.time()
            while time.time()-t0<t:
                if await f():return True
                await asyncio.sleep(.15)
            return False
        rec=lambda pg:pg.evaluate("document.getElementById('recado')?.textContent||document.querySelector('#card')?.innerText||''")
        diz=lambda pg,t,s=15:ate(lambda:tem(pg,t),s)
        async def tem(pg,t):return t in await rec(pg)
        async def mesa(pg,n,bt):
            await pg.click(f'[data-n="{n}"]');await pg.click(f'#acoes >> text={bt}')
        async def jogando(*l):
            async def f():
                for pg in l:await pg.evaluate(PRONTO)
                return all([await pg.evaluate("document.getElementById('over').hidden&&!!window.GG?.mesa&&!GG.fim") for pg in l])
            r=await ate(f);
            if not r:print('   ',[(pg.uid,(await rec(pg))[:90]) for pg in l])
            return r
        sala=lambda pg:pg.evaluate("JSON.parse(localStorage.getItem('peteleco-sala')||'[\"\"]')[0]")
        juntos=lambda A,B:_j(A,B)
        async def _j(A,B):return await jogando(A,B) and await sala(A)==await sala(B)!=''
        fim=lambda pg:pg.evaluate("!document.getElementById('over').hidden&&/^(Você venceu|Você perdeu|Empate)/.test(document.querySelector('#card h2')?.textContent||'')")
        async def acaba(A,B,placar):
            la=await A.evaluate("GG.net.me")
            for pg in (A,B):
                await pg.wait_for_selector('#ok:visible',timeout=20000);await pg.evaluate("s=>{GG.score=s;GG.round=Math.max(25,GG.round);GG.aims=GG.aims.map(()=>null)}",placar if la==0 else placar[::-1])
            for pg in (A,B):await pg.evaluate("document.getElementById('ok').click()")
            async def f():return await fim(A) and await fim(B)
            return await ate(f)
        tudo={'v':1,'tem':['jar-campo','sal-bola'],'vit':{},'vale':0};outro={'v':1,'tem':['gar-campo','qua-bola'],'vit':{},'vale':0}
        A,B,C,D=await nova('a',tudo),await nova('b',outro),await nova('c'),await nova('d')
        for pg,c,q in ((A,'jar','sal'),(B,'gar','qua')):
            await entra(pg);await pg.click('#meu');await escolhe(pg,'campo',c);await escolhe(pg,'bola',q);await pg.click('text=Pronto')
        # amigos: reservar a mesa 12
        await mesa(A,12,'Reservar');ok('mesa 12 guardada',await diz(A,'Mesa 12, guardada por'),await rec(A));ok('banco marca reservada',mesas()[12].get('res')==True)
        await entra(C);await C.click('#acoes >> text=Esperar minha vez');ok('C espera, sem roubar a mesa reservada',await diz(C,'Você é o próximo'),await rec(C));await C.wait_for_timeout(3000);ok('mesa 12 continua do amigo',not mesas()[12].get('cheia'))
        ok('B vê a reserva',await B.evaluate("document.querySelector('[data-n=\"12\"]').className")=='res');k=await A.inner_text('.chv')
        async def tenta(pg,n,c):await mesa(pg,n,'Tenho o código');await pg.fill('#cod',c);await pg.click('#c0')
        await tenta(B,12,'AAAA' if k!='AAAA' else 'BBBB');ok('código errado não entra',await diz(B,'não confere') and not mesas()[12].get('cheia'),await rec(B))
        r=await B.evaluate("(async()=>{const c=(await firebase.database().ref('mesas/12').once('value')).val().c;const o=[];for(const f of [()=>firebase.database().ref('chaves/'+c).once('value'),()=>firebase.database().ref().update({['salas/'+c+'/u1']:'b',['salas/'+c+'/time/1']:'{}','mesas/12/cheia':true})])try{await f();o.push('passou')}catch{o.push('negado')}return o.join()})()");ok('banco não mostra o código nem deixa entrar sem ele',r=='negado,negado',r)
        await tenta(B,12,k);ok('amigos na mesma mesa',await juntos(A,B));ok('código apagado depois de usado',not dump().get('chaves'),dump().get('chaves'))
        nm=await A.evaluate("[GG.nomes[1],JSON.parse(localStorage.getItem('peteleco-times')).nome]");nb=await B.evaluate("[GG.nomes[0],JSON.parse(localStorage.getItem('peteleco-times')).nome,document.querySelectorAll('.quem small')[0].textContent]");ok('cada um vê o nome do outro',nm[0]==nb[1] and nb[0]==nm[1]==nb[2],[nm,nb])
        await A.wait_for_timeout(600);print('  ',await A.inner_text('#tip'))
        rb=[await pg.evaluate("[GG.room,GG.bola,GG.net.me,GG.skin.join()]") for pg in (A,B)];ok('campo de um e bola do outro',(rb[0][0],rb[0][1]) in(('jar','qua'),('gar','sal')) and rb[0][:2]==rb[1][:2] and rb[0][3]==rb[1][3],rb);antes=rb[0][:2]
        await A.wait_for_timeout(900);await C.wait_for_timeout(300);ok('placar aparece no salão',await C.evaluate("document.querySelector('[data-n=\"12\"] em')?.textContent")=='0x0')
        ok('A vence B',await acaba(A,B,[2,1]));print('   A:',await A.inner_text('#card p'));print('   B:',await B.inner_text('#card p'))
        await B.click('#c0');ok('B vai para a espera, atrás de C',await ate(lambda:_f(lambda:len(espera())==2),8),espera());await A.click('#c0')
        ok('A continua na mesa 12 com C',await juntos(A,C) and mesas()[12].get('cheia')==True and mesas()[12]['v']==1,mesas());ok('B é o próximo',await diz(B,'Você é o próximo'),await rec(B))
        await B.click('#acoes >> text=Treinar');await B.wait_for_timeout(500);ok('B treina',await B.evaluate("GG.solo===true"))
        ok('C vence A',await acaba(C,A,[1,0]));await A.click('#c0');await C.wait_for_timeout(400);await C.click('#c0');ok('C fica na 12 e B entra, saindo do treino',await juntos(C,B) and list(mesas())==[12],mesas());print('   B vê:',await B.inner_text('#tip'))
        await A.click('#acoes >> text=Sair da espera');await A.wait_for_timeout(500);ok('espera vazia',espera()==[],espera())
        r1=await C.evaluate("[GG.room,GG.bola||'']");ok('B vence C',await acaba(B,C,[2,0]));await C.click('#c0');await B.click('#c0');ok('ninguém na espera: revanche',await juntos(B,C) and await B.evaluate('GG.net.j')==1);r2=await C.evaluate("[GG.room,GG.bola||'']");ok('na revanche troca quem escolhe',r1!=r2 and ('gar' in (r1[0],r2[0])) and ('qua' in (r1[1],r2[1])),[r1,r2])
        # sem empate no salão: da rodada 25 em diante o gol de ouro continua, igual nos dois aparelhos
        for pg in (B,C):await pg.wait_for_selector('#ok:visible',timeout=20000);await pg.evaluate("GG.score=[1,1];GG.round=25")
        for n in (26,27,28):
            for pg in (B,C):await pg.evaluate("GG.aims=GG.aims.map(()=>null);document.getElementById('ok').click()")
            async def segue():return all([await pg.evaluate("n=>GG.round===n&&GG.phase==='plan'",n) for pg in (B,C)])
            ok(f'gol de ouro continua na rodada {n}',await ate(segue),[await pg.evaluate("[GG.round,GG.phase]") for pg in (B,C)])
        e=[await pg.evaluate("[document.getElementById('round').textContent,JSON.stringify(GG.b),goalHalf(GG.round)]") for pg in (B,C)];ok('mesma mesa nos dois, com o gol no tamanho máximo',e[0]==e[1] and e[0][0]=='Gol de ouro' and e[0][2]==248,e)
        ok('gol de ouro: fica B',await acaba(B,C,[2,1]) and 'Você fica na mesa 12' in await B.inner_text('#card'),await B.inner_text('#card'))
        # chega gente durante a espera pela revanche
        await B.click('#c0');await diz(B,'revanche',5);await A.click('#acoes >> text=Esperar minha vez');ok('chegou A enquanto B esperava a revanche',await juntos(B,A));ok('C vai para a espera sozinho',await diz(C,'Você é o próximo',20),await rec(C))
        # D senta em mesa aberta; quem espera vai para lá
        await entra(D);await mesa(D,3,'Sentar');ok('C, que esperava, senta com D na 3',await juntos(C,D) and mesas()[3].get('cheia')==True)
        # sair no meio
        await D.click('#gear');await D.click('text=Sair da mesa');ok('D saiu: C vence',await ate(lambda:fim(C),10));print('  ',await C.inner_text('#card p'));ok('D na tela inicial',await D.locator('h1').count()==1)
        await C.click('#c0');ok('C segue na mesa 3, aberta',await diz(C,'Você está na mesa 3'),await rec(C));ok('mesa 3 livre para alguém',mesas()[3].get('cheia') is None and mesas()[3]['v']==1,mesas())
        # trocar de mesa e levantar
        await mesa(C,5,'Sentar');ok('C mudou para a 5',await diz(C,'Você está na mesa 5') and sorted(mesas())==[5,12],sorted(mesas()));await C.click('#acoes >> text=Levantar');await C.wait_for_timeout(600);ok('levantou',sorted(mesas())==[12],sorted(mesas()))
        # fechar e voltar a tempo
        await A.goto('http://localhost:8080/',wait_until='domcontentloaded');await A.evaluate(H);await A.wait_for_timeout(800);await A.click('text=Voltar à sala');ok('A fechou e voltou',await juntos(A,B))
        await A.evaluate("firebase.database().goOffline()");ok('A sumiu 30 segundos: B vence',await ate(lambda:fim(B),45));await A.evaluate("firebase.database().goOnline()");ok('A fica sabendo',await diz(A,'Você perdeu a vez',10),await rec(A))
        await B.click('#c0');ok('B segue na 12',await diz(B,'Você está na mesa 12'),await rec(B))
        # A some e só volta depois que a mesa já seguiu
        await A.click('text=Voltar ao salão');await A.wait_for_selector('[data-n]');await mesa(A,12,'Jogar');ok('A joga de novo com B',await juntos(A,B))
        await A.evaluate("firebase.database().goOffline()");await ate(lambda:fim(B),45);await B.click('#c0');await diz(B,'Você está na mesa 12');await A.evaluate("firebase.database().goOnline()");ok('A volta tarde e perde a vez',await diz(A,'Você perdeu a vez',10),await rec(A))
        # queda esperando
        await B.evaluate("firebase.database().goOffline()");await B.wait_for_timeout(4000);ok('B caiu sentado e voltou sozinho à 12',await diz(B,'Você está na mesa 12',8) and sorted(mesas())==[12],[await rec(B),mesas()])
        await B.context.close();await asyncio.sleep(1);ok('fechou: mesa livre',mesas()=={},mesas())
        for pg in (A,C,D):await pg.context.close()
        await asyncio.sleep(1);ok('salão vazio, sem salas esquecidas',not dump().get('mesas') and not dump().get('espera'),dump())
        # convite por link: leva direto para a mesa
        Y=await nova('y');await entra(Y);await mesa(Y,30,'Reservar');await diz(Y,'guardada por');k=await Y.inner_text('.chv')
        Z=await nova('z',None,0,f'?mesa=30&k={k}');ok('link leva direto para a mesa do amigo',await juntos(Y,Z));await Y.click('#gear');await Y.click('text=Sair da mesa');await Z.context.close();await Y.context.close();await asyncio.sleep(1)
        Z=await nova('z2',None,0,f'?mesa=31&k={k}');ok('convite vencido avisa',await diz(Z,'não está mais reservada'),await rec(Z));await Z.context.close()
        # reserva: sobrevive a uma queda rápida e acaba no tempo certo (aqui, 12 segundos)
        R,E=await nova('r',None,12000),await nova('e',None,12000);await entra(R);await entra(E);await mesa(R,20,'Reservar');await diz(R,'guardada por')
        await R.evaluate("firebase.database().goOffline()");ok('queda rápida: volta à mesa 20 com a reserva',await ate(lambda:_f(lambda:mesas().get(20,{}).get('res')==True and mesas()[20]['u']=='r'),8),mesas());ok('continua guardada',await diz(R,'guardada por',6),await rec(R))
        await E.click('#acoes >> text=Esperar minha vez');await E.wait_for_timeout(2500);ok('durante a reserva, a espera não entra',not mesas()[20].get('cheia'));t0=time.time()
        print('   contagem:',await E.evaluate("document.querySelector('[data-n=\"20\"] i')?.textContent"));ok('acabou a reserva: quem espera senta',await jogando(R,E) and await sala(R)==await sala(E),mesas());print('   em',round(time.time()-t0),'s')
        for pg in (R,E):await pg.context.close()
        await asyncio.sleep(1)
        S=await nova('s',None,4000);await entra(S);await mesa(S,21,'Reservar');ok('sozinho: avisa que o tempo acabou',await diz(S,'O tempo da reserva acabou',12) and await S.evaluate("document.querySelector('[data-n=\"21\"]').className")=='esp eu',await rec(S));await S.context.close();await asyncio.sleep(1)
        # Voltar, no alto à esquerda: existe com uma mesa escolhida e libera o lugar de quem sai
        V,X=await nova('v'),await nova('x');await entra(V);await entra(X);await V.click('[data-n="9"]');ok('Voltar à vista com a mesa escolhida',await V.is_visible('#sai'));await V.click('#acoes >> text=Sentar');await diz(V,'Você está na mesa 9');await V.click('#sai');ok('Voltar sentado: mesa livre',await ate(lambda:_f(lambda:9 not in mesas()),6) and await V.is_visible('text=Ir para o salão'),mesas())
        await X.click('#acoes >> text=Esperar minha vez');await diz(X,'Você é o próximo');await X.click('[data-n="4"]');await X.click('#sai');ok('Voltar da espera: lugar livre',await ate(lambda:_f(lambda:espera()==[]),6),espera())
        for pg in (V,X):await pg.context.close()
        await asyncio.sleep(1)
        # dois clicando na mesma mesa vazia, e dois na mesma pessoa
        L=[await nova(f'm{i}') for i in range(8)];[await entra(pg) for pg in L]
        for pg in L[:2]:await pg.click('[data-n="1"]')
        await asyncio.gather(*[pg.evaluate("document.querySelector('#acoes button').click()") for pg in L[:2]]);await asyncio.sleep(1.5);t=[await rec(pg) for pg in L[:2]];ok('dois na mesma mesa vazia: só um senta',sum('Você está na mesa 1.' in x for x in t)==1 and sum('chegou antes' in x for x in t)==1,t)
        for pg in L[:2]:
            if 'Você está' in await rec(pg):await pg.click('#acoes >> text=Levantar')
        await asyncio.sleep(1)
        # os 8 na espera ao mesmo tempo
        await asyncio.gather(*[pg.evaluate("document.querySelector('#acoes button').click()") for pg in L]);ok('8 na espera viram 4 mesas',await ate(lambda:_f(lambda:len([1 for q in mesas().values() if q.get('cheia') and q['u'][0]=='m'])==4),25),mesas());ok('todos jogando',await jogando(*L))
        async def vai(i):
            for v in range(3):
                for t in range(260):
                    await L[i].evaluate(PRONTO)
                    if await L[i].evaluate("!!window.GG?.mesa&&!GG.fim&&!document.getElementById('ok').hidden&&document.getElementById('over').hidden"):
                        await L[i].evaluate("s=>{GG.score=s;GG.round=Math.max(25,GG.round);GG.aims=GG.aims.map(()=>null);document.getElementById('ok').click()}",[2,v%2]);break
                    await asyncio.sleep(.15)
                for t in range(200):
                    if await fim(L[i]):await asyncio.sleep((i*7%5)*.4);await L[i].evaluate("document.getElementById('c0').click()");break
                    await asyncio.sleep(.15)
        await asyncio.gather(*[vai(i) for i in range(8)]);await asyncio.sleep(28);par={}
        for pg in L:par.setdefault(await sala(pg),[]).append(pg.uid)
        print('   depois de 3 partidas:',par,sorted(mesas()));ok('ninguém ficou perdido',await jogando(*L) and all(len(v)==2 for v in par.values()),[par,[(await rec(pg))[:60] for pg in L]])
        print('PROBLEMAS:',erros or 'nenhum');await b.close()
async def _f(f):return f()
asyncio.run(main())
