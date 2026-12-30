import numpy as np
from scipy.signal import lfilter,butter,sosfilt,fftconvolve
SR=44100;rng=np.random.default_rng(7);tau=2*np.pi
def T(d):return np.arange(int(d*SR))/SR
def bp(x,lo,hi,o=2):return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2):return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2):return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def nz(d):return rng.standard_normal(int(d*SR))
def env(t,a,d,r=.05,s=1.):# Anstieg, Haltezeit, Ausklang
    return np.minimum(1,t/a)*np.where(t<d,1,np.exp(-(t-d)/r))
N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def midi(s):
    n=N[s[0]];i=1
    while s[i] in'#b':n+=1 if s[i]=='#' else -1;i+=1
    return n+12*(int(s[i:])+1)
def hz(m):return 440*2**((m-69)/12)
# ---- Instrumente ----
def pluck(f,d,bright=.5,g=.996,body=True):
    n=int((d+.4)*SR);p=SR/f-.5;P=int(p);fr=p-P;ex=np.zeros(n);L=P+1;b=rng.uniform(-1,1,L);b=lfilter([bright],[1,bright-1],b);b-=b.mean();k=max(1,int(L*.18));b=b-np.roll(b,k)*.7;ex[:L]=b
    c=np.convolve([1-fr,fr],[.5,.5])*g;a=np.zeros(P+3);a[0]=1;a[P:P+3]-=c;y=lfilter([1],a,ex)
    if body:y=y+.5*bp(y,90,240)+.35*bp(y,350,700)
    t=np.arange(n)/SR;y*=np.where(t<d,1,np.exp(-(t-d)/.06));return y/(np.abs(y).max()+1e-9)
def brass(f,d,v=.8,mute=False,vib=.006,att=.028,det=(-5,0,6)):
    t=T(d+.16);o=np.zeros_like(t);e=env(t,att,d,.045);cut=(2.2+7.5*v*(np.minimum(1,t/.05)*(.62+.38*np.exp(-t/.13))))*(700/ max(f,300))**.35
    for c in det:
        ph=tau*np.cumsum(f*2**(c/1200)*(1-.035*np.exp(-t/.018))*(1+vib*np.sin(tau*5.4*t+c)*np.clip((t-.18)/.2,0,1)))/SR
        for k in range(1,20):
            if k*f>13000:break
            o+=np.sin(k*ph+k*c)*np.exp(-k/cut)*(1.0 if k>1 else .8)
    o=o*e
    if mute:o=bp(o,900,3200)*1.9+.25*o
    return o/(np.abs(o).max()+1e-9)
def flute(f,d,ney=False):
    t=T(d+.2);e=env(t,.05 if not ney else .08,d,.06);v=np.clip((t-.15)/.25,0,1);ph=tau*np.cumsum(f*(1+.007*v*np.sin(tau*5.2*t))*(1-(.03 if ney else .012)*np.exp(-t/.05)))/SR
    y=np.sin(ph)+.32*np.sin(2*ph+.4)+.13*np.sin(3*ph)+(.12*np.sin(4*ph) if ney else .03*np.sin(4*ph));b=bp(nz(d+.2)[:len(t)],f*.9,min(f*2.6,15000))
    y=y*(1+.12*v*np.sin(tau*5.2*t))+b*(.42 if ney else .17)+b*np.exp(-t/.03)*.6;return y*e/1.7
def rhodes(f,d,v=.7):
    t=T(d+.35);e=np.exp(-t/(1.5*(220/f)**.35))*np.where(t<d,1,np.exp(-(t-d)/.09))*np.minimum(1,t/.004)
    y=np.sin(tau*f*t+1.7*v*np.exp(-t/.45)*np.sin(tau*f*t))+.22*v*np.exp(-t/.09)*np.sin(tau*f*14*t if f*14<16000 else tau*f*7*t);return y*e
def organ(f,d):
    t=T(d+.04);y=sum(a*np.sin(tau*f*k*t+k) for k,a in((.5,.5),(1,1),(1.5,.35),(2,.6),(3,.4),(4,.28),(6,.1)) if f*k<15000);return y*env(t,.006,d,.012)*(1+.12*np.sin(tau*6.4*t))/2.6
def vibes(f,d):
    t=T(max(d,.9)+.7);y=np.sin(tau*f*t)*np.exp(-t/1.1)+.28*np.sin(tau*f*4*t)*np.exp(-t/.28)+.1*np.sin(tau*f*10*t)*np.exp(-t/.05)*(f*10<16000);return y*(1+.22*np.sin(tau*5.3*t))*np.minimum(1,t/.002)*np.where(t<d+.5,1,np.exp(-(t-d-.5)/.12))
def celesta(f,d=.6):
    t=T(d+.8);return (np.sin(tau*f*t)*np.exp(-t/.5)+.35*np.sin(tau*f*3*t)*np.exp(-t/.16)+.18*np.sin(tau*f*5.4*t)*np.exp(-t/.07)*(f*5.4<17000))*np.minimum(1,t/.0015)/1.4
def marimba(f,d=.3):
    t=T(.6);return (np.sin(tau*f*t)*np.exp(-t/.17)+.35*np.sin(tau*f*3.93*t)*np.exp(-t/.04)+.12*np.sin(tau*f*9.2*t)*np.exp(-t/.012)*(f*9.2<17000))*np.minimum(1,t/.001)
def upright(f,d):
    t=T(d+.12);y=sum(a*np.sin(tau*f*k*t+.3*k)*np.exp(-t*(1.6+.9*k)) for k,a in((1,1),(2,.62),(3,.34),(4,.2),(5,.12),(6,.07)))
    y+=lp(nz(d+.12)[:len(t)],1400)*np.exp(-t/.012)*.35;return y*np.minimum(1,t/.004)*np.where(t<d,1,np.exp(-(t-d)/.03))/1.5
def ebass(f,d):
    t=T(d+.05);s=sum(np.sin(tau*f*k*t)/k*np.exp(-t*(1+k*1.1)) for k in range(1,14));return np.tanh(1.5*s)*np.minimum(1,t/.004)*np.where(t<d,1,np.exp(-(t-d)/.02))/1.2
def strings(f,d):
    t=T(d+.5);o=np.zeros_like(t)
    for c in(-9,-3,4,10):
        ph=tau*f*2**(c/1200)*t+c+.05*np.sin(tau*(4.8+c*.03)*t)*1.5
        for k in range(1,9):o+=np.sin(k*ph)/k*np.exp(-k/4.2)
    return o*np.minimum(1,t/.28)*np.where(t<d,1,np.exp(-(t-d)/.18))/4.5
# ---- Schlagwerk ----
def kick(p=52,d=.3):
    t=T(d);return np.tanh(1.6*np.sin(tau*np.cumsum(p+105*np.exp(-t/.022))/SR)*np.exp(-t/.1))+hp(nz(d),2500)*np.exp(-t/.004)*.18
def snare():
    t=T(.24);return bp(nz(.24),900,7500)*np.exp(-t/.06)*.55+(np.sin(tau*196*t)+.6*np.sin(tau*331*t))*np.exp(-t/.045)*.5
def rim():
    t=T(.08);return (np.sin(tau*1720*t)+.6*np.sin(tau*2510*t)+.4*np.sin(tau*820*t))*np.exp(-t/.011)*.7
def brush(d=.2):
    t=T(d);return bp(nz(d),2200,9500)*np.sin(np.pi*np.minimum(1,t/d))**1.3*.3
def brushhit():
    t=T(.22);return bp(nz(.22),1300,8500)*np.exp(-t/.05)*.4
def hat(o=False):
    d=.32 if o else .07;t=T(d);m=sum(np.sign(np.sin(tau*x*t)) for x in(3173,4219,5333,6271,7411,8539));return hp(m*.12+nz(d)*.25,7200,3)*np.exp(-t/(.1 if o else .016))
def ride():
    t=T(.7);m=sum(np.sin(tau*x*t+x) for x in(2911,3767,4733,5923,7331,9011));return hp(m*.09+nz(.7)*.05,2800)*(np.exp(-t/.2)+.8*np.exp(-t/.012))
def shaker():
    t=T(.09);return bp(nz(.09),5200,12000)*np.sin(np.pi*np.minimum(1,t/.085))**.7*np.exp(-t/.04)*.5
def clap():
    t=T(.26);y=np.zeros_like(t)
    for q in(0,.011,.023):y+=np.where(t>=q,np.exp(-(t-q)/(.009 if q<.02 else .06)),0)
    return bp(nz(.26),900,4200)*y*.55
def dum():
    t=T(.4);return np.sin(tau*np.cumsum(82+55*np.exp(-t/.02))/SR)*np.exp(-t/.13)+bp(nz(.4),300,900)*np.exp(-t/.01)*.3
def tek(v=1):
    t=T(.14);return (bp(nz(.14),1800,6500)*np.exp(-t/.012)*.6+np.sin(tau*610*t)*np.exp(-t/.022)*.4+np.sin(tau*1190*t)*np.exp(-t/.016)*.3)*v
def tamb():
    t=T(.16);return hp(sum(np.sin(tau*x*t+x) for x in(6100,7350,8420,9650,11100))*.1+nz(.16)*.18,5500)*np.exp(-t/.04)
def crash():
    t=T(1.8);return hp(nz(1.8)*.3+sum(np.sin(tau*x*t+x) for x in(3511,4637,5881,7027,8513))*.05,3300)*np.exp(-t/.5)
def ir(d,dark=5200,pre=.012):
    n=int(d*SR);t=np.arange(n)/SR;out=[]
    for _ in(0,1):x=nz(d)*np.exp(-t/(d/5.5));x=lp(x,dark,1);x=hp(x,220,1);out.append(np.concatenate([np.zeros(int(pre*SR)),x]))
    return np.array(out)/np.sqrt((np.array(out)**2).sum(1,keepdims=True))
class Mix: # kreisförmiger Mischer: Ausklang läuft an den Anfang zurück -> nahtlose Schleife
    def __init__(s,sec):s.n=int(round(sec*SR));s.d=np.zeros((2,s.n));s.w=np.zeros((2,s.n))
    def add(s,x,at,v=1,pan=0,rev=.15):
        i=int(at*SR)%s.n;L=np.cos((pan+1)*np.pi/4)*v;R=np.sin((pan+1)*np.pi/4)*v;x=x[:s.n];k=min(len(x),s.n-i)
        for c,q in((0,L),(1,R)):
            for b,m in((s.d,1),(s.w,rev)):
                b[c,i:i+k]+=x[:k]*q*m
                if k<len(x):b[c,:len(x)-k]+=x[k:]*q*m
    def out(s,rd=1.4,dark=5200,wet=.9,drive=1.15,rms=.13):
        h=ir(rd,dark);o=[]
        for c in(0,1):
            H=np.zeros(s.n);m=h[c]
            for i in range(0,len(m),s.n):q=m[i:i+s.n];H[:len(q)]+=q
            o.append(s.d[c]+wet*np.fft.irfft(np.fft.rfft(s.w[c])*np.fft.rfft(H),s.n))
        y=np.array(o);F=np.fft.rfft(y);fr=np.fft.rfftfreq(s.n,1/SR);F*=(1-.72/(1+(fr/190)**2))*(1+.55*np.exp(-(np.log2(np.maximum(fr,1)/2200)/1.3)**2))/(1+(38/np.maximum(fr,.1))**4)**.5*(1+.18*np.clip((fr-3000)/6000,0,1));y=np.fft.irfft(F,s.n)
        for _ in range(3):y*=rms/np.sqrt((y**2).mean());y=np.tanh(y*drive*1.25)/ (drive*1.25)
        return y*min(1,.89/np.abs(y).max())
