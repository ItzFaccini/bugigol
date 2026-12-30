"""Música original do Bugigol, em duas versões. Tudo é sintetizado aqui, sem gravação de terceiros.
python3 perseguicao.py correria ../docs/musica-menu.mp3 jogo   -> tela inicial
python3 perseguicao.py calma ../docs/musica-jogo.mp3 jogo      -> durante a partida
Com "jogo", o arquivo traz mais meio segundo do começo no fim, para a emenda (ver toca() em docs/som.js)."""
import numpy as np, subprocess, sys
CALMA=sys.argv[1]=='calma';SR=44100; BPM=104 if CALMA else 172; B=60/BPM; BAR=4*B; NB=24 if CALMA else 37
rng=np.random.default_rng(7)
N=int(NB*BAR*SR); T=SR*3
mix={k:np.zeros(N+T) for k in('xil','cla','fag','piz','aco','per','fx')}
S={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def m(n):
    a=n[1:-1].count('#')-n[1:-1].count('b'); return S[n[0]]+a+12*(int(n[-1])+1)
f=lambda n:440*2**(((m(n) if isinstance(n,str) else n)-69)/12)
def put(tr,x,t,v=1):
    i=int(t*SR)
    if i<N: mix[tr][i:i+len(x)]+=v*x[:N+T-i]
tt=lambda d:np.arange(int(d*SR))/SR
def soft(x,a=.002,r=.01):
    n=int(a*SR);k=int(r*SR);x=x.copy();x[:n]*=np.linspace(0,1,n);x[-k:]*=np.linspace(1,0,k);return x
def xil(n):
    t=tt(.55);q=f(n)
    x=np.sin(2*np.pi*q*t)*np.exp(-t*9)+.38*np.sin(2*np.pi*3*q*t)*np.exp(-t*22)+.12*np.sin(2*np.pi*6.1*q*t)*np.exp(-t*45)
    return soft(x+.25*rng.standard_normal(len(t))*np.exp(-t*400),.0008)
def sopro(n,d,h,at=.018,vib=0,glide=0):
    t=tt(d);q=f(n)*2**(glide*np.exp(-t*28)/12)*(1+vib*np.sin(2*np.pi*5.5*t)*np.clip(t*4-.5,0,1))
    p=2*np.pi*np.cumsum(q)/SR
    x=sum(a*np.sin(k*p) for k,a in h if f(n)*k<9000)
    e=np.minimum(t/at,1)*np.minimum((d-t)/.03,1)*(.75+.25*np.exp(-t*8))
    return x*np.clip(e,0,1)
CL=[(1,1),(2,.05),(3,.42),(4,.05),(5,.2),(7,.11),(9,.05)]
FG=[(1,.6),(2,.9),(3,.65),(4,.4),(5,.3),(6,.18),(7,.1),(8,.06)]
def corda(n,d=.6,br=.5):
    P=SR/f(n);L=int(P);x=rng.uniform(-1,1,L);x=np.convolve(np.r_[x,x[:8]],np.ones(5)/5,'same')[:L]
    o=np.empty(int(d*SR));buf=x-x.mean();k=.992
    out=[];
    while sum(map(len,out))<len(o): out.append(buf);buf=k*(br*buf+(1-br)*np.roll(buf,1))
    y=np.concatenate(out)[:len(o)]
    # corrige a afinação do período inteiro
    r=(L+.5*(1-br)*2*0+ (1-br))/P; y=np.interp(np.arange(0,len(y)-1,r),np.arange(len(y)),y)
    return soft(y*np.exp(-np.arange(len(y))/SR*5),.001,.03)
def ruido(d,k,hp):
    t=tt(d);x=rng.standard_normal(len(t));y=np.diff(x,prepend=0) if hp else x;return soft(y*np.exp(-t*k),.0008)
def bloco(q): t=tt(.12);return soft(np.sin(2*np.pi*q*t)*np.exp(-t*55)+.4*np.sin(2*np.pi*q*2.6*t)*np.exp(-t*80),.0006)
def bumbo(): t=tt(.3);return soft(np.sin(2*np.pi*(55*t+3.2*(1-np.exp(-t*30))))*np.exp(-t*13),.001)
def prato(): t=tt(1.6);x=np.diff(rng.standard_normal(len(t)),prepend=0);return soft(x*np.exp(-t*3.2),.001)
def apito(a,b,d):
    t=tt(d);q=f(a)*(f(b)/f(a))**((t/d)**1.3);p=2*np.pi*np.cumsum(q*(1+.012*np.sin(2*np.pi*7*t)))/SR
    return soft((np.sin(p)+.12*np.sin(2*p)),.02,.05)
def linha(bar,txt,tr,fn,v,passo=.5):
    """texto: notas separadas por espaço; '.' pausa; '-' alonga a anterior"""
    k=txt.split();i=0
    while i<len(k):
        if k[i] not in '.-':
            j=i+1
            while j<len(k) and k[j]=='-': j+=1
            put(tr,fn(k[i],(j-i)*passo*B),bar*BAR+i*passo*B,v*(1.12 if i*passo%2==0 else .95))
            i=j
        else: i+=1
X=lambda n,d:xil(n)
C=lambda n,d:sopro(n,min(d*.8,2),CL,vib=.004)
Cg=lambda n,d:sopro(n,d*.85,CL,vib=.006,glide=-1)
F=lambda n,d:sopro(n,d*.62,FG,at=.02,glide=-.6)
P=lambda n,d:corda(n)
AC={'C':('C3','G2',['E4','G4','C5']),'G7':('G2','D3',['F4','G4','B4']),'C7':('C3','G2',['E4','G4','Bb4']),'F':('F2','C3',['F4','A4','C5']),'Fm':('F2','C3',['F4','Ab4','C5']),
 'A7':('A2','E3',['E4','G4','C#5']),'D7':('D3','A2',['F#4','A4','C5']),'Cm':('C3','G2',['Eb4','G4','C5']),'Ab7':('Ab2','Eb3',['Eb4','Gb4','C5'])}
def oompah(bar,a,b=None,v=1,per=True):
    for h in(0,1):
        g=AC[(b or a) if h else a]; t=bar*BAR+h*2*B
        lo=g[0] if (b or h==0) else g[1]
        put('piz',corda(lo,.7),t,.95*v); put('fag',sopro(lo,.16,FG),t,.16*v)
        for n in g[2]: put('aco',corda(n,.35,.55),t+B,.3*v)
    if per:
        for q in range(4):
            if q%2==0: put('per',bumbo(),bar*BAR+q*B,.6*v)
            else: put('per',ruido(.12,38,1),bar*BAR+q*B,.17*v)
        for q in range(8): put('per',ruido(.05,110,1),bar*BAR+q*.5*B,.05*v*(1.3 if q%2 else 1))
def correria():
    # 0-7: pé ante pé
    an=['C3 . . . G2 . . .','C3 . . . G2 . Bb2 B2','C3 . . . G2 . . .','Ab2 . . . G2 . . .']
    me=['C4 . Eb4 . F#4 . G4 .','. . Ab4 G4 . F#4 . .','C4 . Eb4 . F#4 . A4 .','Ab4 - - G4 . . . .',
        'C4 . Eb4 . F#4 . G4 .','. . C5 B4 . Bb4 . .','A4 . Ab4 . G4 . F#4 .','G4 . G4 . . . . .']
    for i in range(8):
        linha(i,an[i%4],'piz',P,1.0); linha(i,me[i],'cla',C,.42)
        for q in(0,2): put('per',bloco(760 if q==0 else 610),(i*4+q+1)*B,.22)
        if i in(1,5): linha(i,'. . . . . . G5 C6','xil',X,.4)
        if i==3: linha(3,'. . . . . . . . . . Eb6 D6 Eb6 D6 C6 .','xil',X,.36,.25)
    linha(7,'. . . . . . . . G4 A4 B4 C5 D5 E5 F5 F#5','xil',X,.5,.25)
    put('per',ruido(2*B,2,1)*np.linspace(.1,1,int(2*B*SR)),7*BAR+2*B,.16)
    # 8-23: correria
    h=['C','C','G7','G7','G7','G7','C','C','C','C7','F','Fm','C','A7','D7 G7','C']
    r=['D#5 E5 G5 C6 . A5 G5 E5','D#5 E5 G5 C6 . C6 . .','C#5 D5 F5 B5 . A5 G5 F5','C#5 D5 F5 B5 . B5 . .',
       'G5 F#5 G5 A5 G5 F5 E5 D5','F5 E5 F5 G5 F5 D5 B4 G4','C5 E5 G5 E5 C6 . G5 .','C6 . . . G4 A4 B4 .',
       'D#5 E5 G5 C6 . A5 G5 E5','D#5 E5 G5 Bb5 . Bb5 C6 Bb5','G#5 A5 C6 F6 . C6 A5 F5','G5 Ab5 C6 F6 . C6 Ab5 F5',
       'E5 G5 C6 E6 D6 C6 A5 G5','C#5 E5 G5 A5 G5 E5 C#5 A4','D5 F#5 A5 C6 B5 A5 G5 F5','E5 . G5 . C6 . . .']
    cc={1:'. . . . . . E5 G5',3:'. . . . . . D5 F5',7:'. . E5 D#5 E5 - . .',10:'A4 - - - C5 - - -',11:'Ab4 - - - C5 - - -',12:'G4 - - - E5 - - -',13:'E5 - - - C#5 - - -',14:'C5 - - - B4 - - -',15:'C5 . . . C5 . . .'}
    for i in range(16):
        oompah(8+i,*h[i].split()); linha(8+i,r[i],'xil',X,.62)
        if i in cc: linha(8+i,cc[i],'cla',Cg,.26)
    put('per',prato(),8*BAR,.14)
    # 24-31: o gato tropeça (grave) e o ratinho responde (agudo)
    h2=['F','F','C','C','G7','G7','C','C7']
    g=['F2 . A2 . C3 . D3 C3','','E2 . G2 . C3 . D3 C3','','B2 . D3 . F3 . E3 D3','','C3 . B2 . Bb2 . A2 .','']
    q=['','. . F5 G5 A5 C6 F6 C6 A5 C6 A5 G5 F5 . F6 .','','. . E5 F5 G5 C6 E6 C6 G5 C6 G5 F5 E5 . E6 .',
       '','. . D5 E5 F5 G5 B5 G5 D6 B5 G5 F5 D5 . D6 .','','G5 . Bb5 . C6 . E6 . . . . . C6 . . .']
    for i in range(8):
        oompah(24+i,h2[i],v=.72)
        if g[i]: linha(24+i,' '.join(n[0:-1]+str(int(n[-1])+1) if n!='.' else n for n in g[i].split()),'fag',F,.36)
        if q[i]: linha(24+i,q[i],'xil',X,.55,.25)
    put('fx',apito('C5','C6',B*1.6),30*BAR+2*B,.16)
    # 32-35: escada acima, tombo e silêncio
    base=m('F4')
    for i in range(32):
        n=base+i//2+(0 if i%2==0 else 3); put('xil',xil(n),32*BAR+i*.25*B,.38+.008*i)
        if i%2==0: put('cla',sopro(n-12,.5*B*.7,CL),32*BAR+i*.25*B,.2+.006*i)
    for i in range(8):
        put('piz',corda(m('F2')+i,.4),32*BAR+i*B,.9); put('per',bumbo(),32*BAR+i*B,.5); put('per',ruido(.1,40,1),32*BAR+(i+.5)*B,.06+.02*i)
    put('fx',apito('G6','G4',B*2.6),34*BAR,.2)
    t=34*BAR+3*B
    put('per',prato(),t,.3);put('per',bumbo(),t,1.1)
    for n in('C2','G2','C3'): put('fag',sopro(n,.3,FG),t,.3)
    # 35-36: espia e volta ao começo
    linha(35,'. . . . . . G4 .','cla',C,.36); linha(36,'Ab4 . G4 . . . C6 .','cla',lambda n,d:xil(n) if n=='C6' else C(n,d),.38)
    linha(36,'C3 . G2 . C3 . . .','piz',P,.9)


def calma():
    # a mesma turma, andando devagar: contrabaixo beliscado, clarinete e um xilofone lá longe
    an=['C3 . . . G2 . . .','Ab2 . . . Eb3 . . .','F2 . . . C3 . . .','G2 . . . D3 . B2 .']
    ac=[['Eb4','G4','C5'],['Eb4','Ab4','C5'],['F4','Ab4','C5'],['F4','G4','B4']]
    me=['G4 - - . Eb4 . F4 .','Eb4 - C4 - . . . .','C5 - . Ab4 . G4 F4 .','G4 - - - . . . .',
        'G4 - - . Eb4 . F4 .','Ab4 - G4 - . . . .','F4 . G4 . Ab4 . C5 .','B4 - - . G4 - - .',
        '. . . . . . . .','C4 . Eb4 . G4 - . .','. . . . . . . .','D4 . F4 . B4 - . .',
        '. . . . . . . .','C5 . Ab4 . Eb4 - . .','F4 - Ab4 - G4 - F4 -','D4 - - - . . . .',
        'E4 - - . G4 . A4 .','C5 - A4 - G4 - . .','A4 - - . C5 . A4 .','G4 - - - . . . .',
        'E4 - - . G4 . A4 .','C5 - E5 - D5 - . .','B4 . A4 . G4 . F4 .','G4 - - - . . . .']
    an2=['C3 . . . G2 . . .','A2 . . . E3 . . .','F2 . . . C3 . . .','G2 . . . B2 . . .'];ac2=[['E4','G4','C5'],['E4','A4','C5'],['F4','A4','C5'],['F4','G4','B4']]
    eco={3:'. . . . D6 . B5 .',8:'G5 . Eb5 . C6 . . .',10:'Ab5 . F5 . C6 . . .',12:'G5 . Eb5 . C6 . G5 .',15:'. . . . G5 . B5 .',19:'. . . . C6 . E6 .',23:'. . . . D5 . G5 .'}
    for i in range(NB):
        A,H=(an2,ac2) if i>=16 else (an,ac)
        linha(i,A[i%4],'piz',P,.95); linha(i,me[i],'cla',C,.34)
        for q in (1,3):
            for n in H[i%4]: put('aco',corda(n,.4,.55),(i*4+q)*B,.22)
            put('per',bloco(610),(i*4+q)*B,.09)
        for q in range(8): put('per',ruido(.05,110,1),(i*4+q*.5)*B,.022*(1.4 if q%2 else 1))
        if i in eco: linha(i,eco[i],'xil',X,.26)

calma() if CALMA else correria()

pan={'xil':.22,'cla':-.28,'fag':-.1,'piz':.05,'aco':.35,'per':0,'fx':.15}
gan={'xil':.6,'cla':.75,'fag':.7,'piz':.85,'aco':.8,'per':.8,'fx':.7}
L=np.zeros(N+T);R=L.copy()
for k,x in mix.items():
    a=(pan[k]+1)*np.pi/4;L+=gan[k]*x*np.cos(a);R+=gan[k]*x*np.sin(a)
def sala(x,sd):
    g=np.random.default_rng(sd);n=int(.45*SR);ir=g.standard_normal(n)*np.exp(-np.arange(n)/SR*13);ir=np.convolve(ir,np.ones(6)/6,'same');ir/=np.sqrt((ir**2).sum())
    M=len(x)+n;return np.fft.irfft(np.fft.rfft(x,M)*np.fft.rfft(ir,M),M)[:len(x)]
o=np.stack([L+.16*sala(L,1),R+.16*sala(R,2)])
def volta(o): y=o[:,:N].copy();y[:,:T]+=o[:,N:N+T];return y   # a cauda do fim entra no começo: emenda sem corte
y=volta(o);y=np.tanh(1.25*y/np.abs(y).max()*1.3);y*=.84/np.abs(y).max()
def grava(z,n,*op):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-',*op,n],input=z.T.astype('<f4').tobytes(),check=True)
saida=sys.argv[2]
if len(sys.argv)>3:
    grava(np.concatenate([y,y[:,:int(.5*SR)]],1),saida,'-b:a','112k');print(saida,NB*BAR);sys.exit()
fim=y.copy();k=int(.02*SR);fim[:,-k:]*=np.linspace(1,0,k)
grava(fim,saida,'-b:a','160k')
np.save('/tmp/mus.npy',y)
seg=[(0,NB)] if CALMA else [(0,8),(8,24),(24,32),(32,35),(35,37)]
print('duração',N/SR,'pico',np.abs(y).max(),'nan',np.isnan(y).any())
for a,b in seg: z=y[:,int(a*BAR*SR):int(b*BAR*SR)];print(a,b,'rms dB',round(20*np.log10(np.sqrt((z**2).mean())),1))
print('emenda',np.abs(y[:,0]-y[:,-1]).max())
for k,x in mix.items(): print(k,round(20*np.log10(gan[k]*np.sqrt((x**2).mean())+1e-9),1))
# afinação das cordas
for n in('C3','G2','F2','E4','C5'):
    z=corda(n,.7)[2000:];s=np.abs(np.fft.rfft(z*np.hanning(len(z)),1<<19));fr=np.fft.rfftfreq(1<<19,1/SR);w=(fr>f(n)*.94)&(fr<f(n)*1.06);p=fr[w][s[w].argmax()];print(n,'cents',round(1200*np.log2(p/f(n)),1))
