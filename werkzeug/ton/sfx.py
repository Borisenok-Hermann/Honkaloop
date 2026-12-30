from synth import *
import json,subprocess
from scipy.io import wavfile
def seq(*p): # (Zeit,Klang,Lautstärke)
    n=max(int(a*SR)+len(x) for a,x,_ in p);y=np.zeros(n)
    for a,x,v in p:i=int(a*SR);y[i:i+len(x)]+=x*v
    return y
def clown(f=330,d=.17,v=1): # Gummiball-Hupe: schnarrendes Rohrblatt, Tonhöhe klappt hoch und weg
    t=T(d+.05);p=f*(.8+.2*np.minimum(1,t/.025))*np.where(t<d,1,1-.35*(t-d)/.05);ph=tau*np.cumsum(p)/SR;y=np.tanh(3.2*np.sin(ph)+1.3*np.sin(2*ph+.6));y+=bp(nz(d+.05)[:len(t)],700,2600)*.12
    y=bp(y,f*2.2,f*3.6,1)*1.3+bp(y,1500,2600,1)*.9+.22*y;return y*np.minimum(1,t/.008)*np.where(t<d,1,np.exp(-(t-d)/.013))*v
def boing(f0,f1,d,w=9):
    t=T(d);return np.sin(tau*np.cumsum(f0*(f1/f0)**(t/d)*(1+.13*np.exp(-t/(d*.5))*np.sin(tau*w/d*t*.5)))/SR)*np.exp(-t/(d*.42))
def pop(f=520,d=.09):t=T(d);return np.sin(tau*np.cumsum(f*(1+1.6*t/d))/SR)*np.exp(-t/(d*.28))*np.minimum(1,t/.001)
def putt(n,f,sp,acc=.0): # Tuckermotor aus kleinen Knuffen
    p=[];a=0
    for k in range(n):
        t=T(.055);p.append((a,(np.sin(tau*np.cumsum(f*(1+.04*k)*(1.7-.7*np.minimum(1,t/.012)))/SR)*np.exp(-t/.014)+bp(nz(.055),400,1700)*np.exp(-t/.009)*.35),1-.5*k/n));a+=sp*(1-acc*k/n)
    return seq(*p)
def swoosh(d,a,b,q=.5):
    x=nz(d);t=T(d);o=np.zeros_like(x);m=10
    for k in range(m):
        c=a*(b/a)**(k/(m-1));o+=bp(x,c*(1-q*.5),min(c*(1+q),18000))*np.exp(-((t/d-(k+.5)/m)*m/1.3)**2)
    return o*np.sin(np.pi*np.clip(t/d,0,1))**.7
def wood(f=900):t=T(.09);return (np.sin(tau*f*t)+.5*np.sin(tau*f*2.63*t))*np.exp(-t/.014)
def rev(x,d=.7,w=.25):h=ir(d,6000)[0];y=fftconvolve(x,h);y[:len(x)]=y[:len(x)]*w+x;y[len(x):]*=w;return y*np.where(np.arange(len(y))<len(y)-900,1,np.linspace(1,0,900)[np.clip(np.arange(len(y))-(len(y)-900),0,899)])
h=lambda s:hz(midi(s))
X={}
X['go1']=seq((0,boing(230,520,.16),.55),(.05,putt(9,125,.062,.35),.9),(.1,swoosh(.5,400,1900),.22))
X['go2']=seq((0,boing(270,600,.15),.55),(.05,putt(10,145,.055,.35),.9),(.1,swoosh(.45,500,2200),.22))
X['go3']=seq((0,boing(200,460,.17),.55),(.05,putt(8,108,.068,.35),.9),(.1,swoosh(.5,350,1700),.22))
X['slot']=rev(seq((0,marimba(h('C5')),.8),(0,wood(1150),.35),(.0,pop(300,.07),.35)),.4,.14)
X['chain']=rev(seq((0,marimba(h('C5')),.6),(.07,marimba(h('E5')),.6),(.14,marimba(h('G5')),.7),(.14,celesta(h('C6'),.3),.35)),.6,.2)
X['land1']=seq((0,boing(150,85,.13,3),.8),(.0,lp(nz(.05),900)*np.exp(-T(.05)/.012),.5),(.035,pop(640,.05),.16))
X['land2']=seq((0,boing(180,100,.12,3),.8),(.0,lp(nz(.05),1000)*np.exp(-T(.05)/.012),.5),(.035,pop(760,.05),.16))
X['clear']=rev(seq((0,brass(h('C5'),.09,.9),.3),(0,brass(h('E5'),.09,.9),.26),(0,brass(h('G4'),.09,.9),.24),(.13,brass(h('F5'),.34,.95),.32),(.13,brass(h('A5'),.34,.9),.28),(.13,brass(h('C5'),.34,.9),.24),(.13,snare(),.35),(0,snare(),.22),(.13,tamb(),.35),*[(.16+.055*k,pop(420+90*k,.08),.32) for k in range(6)]),.8,.2)
X['pop']=pop(480,.1)
X['coin']=rev(seq((0,celesta(h('E6'),.05),.4),(.06,celesta(h('B6'),.25),.5),(0,wood(3100),.12)),.4,.15)
X['nope']=seq((0,brass(h('Eb3'),.1,.6,True),.55),(.15,brass(h('D3'),.17,.6,True),.6))
X['jam']=seq((0,clown(300,.16),.5),(.12,clown(247,.2),.5),(.3,clown(392,.13),.45),(.42,clown(277,.3),.5),(.62,clown(220,.34),.5))
def wah(f,d): # gedämpfte Posaune mit Wah
    t=T(d+.16);y=brass(f,d,.8,False,.012,.04,(-3,3));w=.5-.5*np.cos(tau*np.clip(t/d,0,1)*1.0);return bp(y,280,900)*(1-w)+bp(y,700,2300)*w*1.2
sl=lambda f,d:(lambda t:sum(np.sin(k*tau*np.cumsum(f*(1-.16*np.clip((t-.25)/(d-.25),0,1)**1.5)*(1+.022*np.sin(tau*6*t)))/SR)/k*np.exp(-k/4) for k in range(1,14))*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.12))(T(d))
X['fail']=rev(seq((0,wah(h('Bb3'),.24),.9),(.3,wah(h('A3'),.24),.9),(.6,wah(h('Ab3'),.24),.9),(.9,bp(sl(h('G3'),.95),260,2000),.42)),.9,.18)
fan=[(0,'G4',.1),(.12,'C5',.1),(.24,'E5',.1),(.36,'G5',.24),(.66,'E5',.1),(.78,'G5',.62)]
X['win']=rev(seq(*[(a,brass(h(n),d,.95),.32) for a,n,d in fan],*[(a,brass(h(n)*2**(-5/12),d,.8),.17) for a,n,d in fan],*[(.78,brass(h(n),.62,.8),.16) for n in('C5','E4','C4')],*[(.03*k,snare(),.05+.012*k) for k in range(22)],(.78,crash(),.4),(.78,kick(),.6),*[(.95+.07*k,celesta(h(n),.3),.2) for k,n in enumerate(('C6','E6','G6','C7'))],(1.62,clown(392,.09),.34),(1.76,clown(392,.2),.36)),1.1,.2)
X['buy']=rev(seq((0,wood(700),.4),(.05,bp(nz(.09),2500,9000)*np.exp(-T(.09)/.03),.5),(.13,celesta(h('G6'),.5),.55),(.135,celesta(h('B6'),.5),.4),(.2,celesta(h('D7'),.5),.25),*[(.2+.035*k,wood(3000+400*(k%3)),.1) for k in range(7)]),.6,.18)
X['whoosh']=seq((0,swoosh(.42,300,3400),.8),(.3,boing(320,760,.22),.3))
X['gate']=seq((0,wood(520),.7),(.07,wood(640),.6),(.1,boing(420,300,.28,14),.32))
X['crane']=seq(*[(.055*k,wood(1300+60*(k%2)),.35) for k in range(9)],(.52,wood(420),.8),(.54,boing(170,340,.4,7),.5))
X['siren']=seq(*[(.2*k,brass(h('A4' if k%2 else 'D5'),.17,.55,True),.42) for k in range(6)])
X['jingle']=rev(seq(*[(.13*k,celesta(h(n),.25),.42) for k,n in enumerate(('G5','E5','C5','E5','G5','C6','A5','G5'))]),.7,.22)
X['fire']=seq((0,brass(h('F3'),.32,.95),.5),(0,brass(h('C4'),.32,.95),.4),(.38,brass(h('Bb3'),.42,.95),.5),(.38,brass(h('F4'),.42,.95),.38))
X['tick']=seq((0,wood(1500),.45),(0,pop(700,.05),.3))
X['peg']=seq((0,wood(2100),.5),)
X['ding']=rev(seq((0,vibes(h('G5'),.1),.4),(.1,vibes(h('D6'),.35),.45)),.6,.2)
def rocket():
    t=T(.5);p=bp(nz(.6),180,3200)*np.exp(-T(.6)/.09);p[0:900]*=1.6;c=np.zeros(int(.8*SR));
    for _ in range(26):i=rng.integers(0,len(c)-400);c[i:i+300]+=hp(nz(300/SR+.0001)[:300],3000)*np.exp(-np.arange(300)/60)*rng.uniform(.2,.8)*(1-i/len(c))
    return seq((0,np.sin(tau*np.cumsum(np.where(T(.35)<.3,75,60))/SR)*np.exp(-T(.35)/.09),.9),(0,p,.65),(.1,c,.45))
X['boom']=rocket()
X['h_std']=seq((0,clown(349,.1),.55),(.17,clown(349,.2),.6))
X['h_bike']=rev(seq(*[(.028*k,celesta(2350 if k%2 else 2210,.1),.3*np.exp(-k/9)) for k in range(18)],*[(.62+.028*k,celesta(2350 if k%2 else 2210,.1),.24*np.exp(-k/7)) for k in range(12)]),.4,.1)
X['h_truck']=seq((0,brass(h('Eb3'),.75,1),.5),(0,brass(h('G3'),.75,1),.42),(.01,brass(h('Bb3'),.75,1),.36),(0,upright(h('Eb2'),.7),.3))
def quak(f):t=T(.2);ph=tau*np.cumsum(f*(1.22-.45*t/.2)*(1+.04*np.sin(tau*38*t)))/SR;y=np.tanh(4*np.sin(ph));y=bp(y,820,1300,1)*1.6+bp(y,2300,3000,1)*.8;return y*np.minimum(1,t/.01)*np.minimum(1,(.2-t)/.04)
X['h_duck']=seq((0,quak(300),.75),(.24,quak(285),.7),(.4,quak(270),.6))
X['h_melody']=seq(*[(a,clown(h(n),d),.5) for a,n,d in((0,'C5',.08),(.13,'C5',.08),(.26,'E5',.1),(.42,'G5',.1),(.58,'E5',.1),(.74,'C5',.28))])
# Umgebung
t=T(3.2);w=np.sin(np.pi*t/3.2)
dr=np.zeros_like(t)
for _ in range(38):
    x=pop(rng.uniform(650,1700),.06)*rng.uniform(.1,.4);i=rng.integers(0,len(t)-len(x));dr[i:i+len(x)]+=x
X['a_wiese']=(bp(nz(3.2),1500,6000)*.05+dr*.5)*w # Brunnen
X['a_strand']=lp(nz(3.2),900,1)*np.sin(np.pi*np.clip(t/3.2,0,1))**2*.7+hp(nz(3.2),2500)*np.exp(-((t-2)/.5)**2)*.12
X['a_winter']=rev(seq(*[(rng.uniform(0,1.6),celesta(h(n),.6),.2) for n in('D6','F6','G6','Bb6','C7','D7')]),1.2,.4)
g=bp(nz(3.2),250,900)*(.6+.4*np.sin(tau*.7*t))*w
X['a_wueste']=g*.6
cr=np.sin(tau*4300*t)*(np.sin(tau*27*t)>0)*(np.sin(tau*1.3*t)>.15)
X['a_nacht']=cr*w*.12+lp(nz(3.2),300)*w*.25
# --- alles in eine Datei: Startmarke, dann Klänge mit Abstand
P={};out=[np.zeros(int(.1*SR))];mark=np.zeros(200);mark[:40]=.95;out.append(mark);pos=200;gap=np.zeros(int(.06*SR));out.append(np.zeros(2000));pos+=2000
for k,y in X.items():
    pk=np.abs(y).max();y=np.tanh(y/pk*1.15)*.9;f=int(.004*SR);y[-f:]*=np.linspace(1,0,f);P[k]=[round(pos/SR,4),round(len(y)/SR,3)];out+= [y,gap];pos+=len(y)+len(gap)
z=np.concatenate(out);wavfile.write('sfx.wav',SR,(z*32767).astype(np.int16));subprocess.run(['ffmpeg','-y','-loglevel','error','-i','sfx.wav','-ac','1','-b:a','96k','sfx.mp3'],check=True)
json.dump(P,open('sfx.json','w'));print(len(P),'Klänge',round(len(z)/SR,1),'s')
