from synth import *
import subprocess,json,sys
from scipy.io import wavfile
CH={'':(0,4,7),'m':(0,3,7),'7':(0,4,7,10),'m7':(0,3,7,10),'M7':(0,4,7,11),'6':(0,4,7,9),'m6':(0,3,7,9),'m9':(0,3,10,14),'M9':(0,4,11,14),'13':(0,4,10,21),'7#9':(0,4,10,15)}
def chord(s):
    i=2 if len(s)>1 and s[1] in'#b' else 1;r=midi(s[:i]+'2')%12;return r,CH[s[i:]]
def mel(txt):
    out=[];t=0
    for bar in txt.strip().split('|'):
        t0=t
        for tok in bar.split():
            n,l=tok.split('/');l=float(l)
            if n!='r':out.append((t,midi(n),l))
            t+=l
        assert abs(t-t0-4)<1e-6,(bar,t-t0)
    return out
def bars(txt): # Akkorde: Leerzeichen teilt den Takt
    o=[];t=0
    for b in txt.split('|'):
        c=b.split()
        for x in c:o.append((t,4/len(c),x));t+=4/len(c)
    return o
def voic(r,iv,lo=55): # Lage um lo herum
    return sorted(((r+i-lo)%12)+lo for i in iv[:4])
def song(bpm,A,B,Am,Bm,play,swing=0,**kw):
    b=60/bpm;L=128;M=Mix(L*b)
    def at(x): # Swing auf Achteln
        f=x%1;q=x//1;f=f*2*(.5+swing) if f<.5 else (.5+swing)+(f-.5)*2*(.5-swing);return (q+f)*b
    for s,(c,m) in enumerate(((A,Am),(A,Am),(B,Bm),(A,Am))):play(M,s,s*32,bars(c),mel(m),at,b)
    return M.out(**kw)
hum=lambda s=.006:rng.normal(0,s)
def walk(ch):
    seq=[]
    for i,(t,l,c) in enumerate(ch):
        r,iv=chord(c);r2=chord(ch[(i+1)%len(ch)][2])[0];base=r+36 if r+36<=45 else r+24;base=base if base>=28 else base+12;nx=r2+36 if r2+36<=45 else r2+24
        tones=[base,base+iv[1],base+iv[2],base+(iv[3] if len(iv)>3 and iv[3]<12 else 9)] if l==4 else [base,base+iv[2]]
        if l==4 and i%2:tones[3]=nx+(1 if i%4==1 else -1)
        for k,m in enumerate(tones):seq.append((t+k,m))
    return seq
# 1 Bonbonstadt: Ska mit Bläsersatz
def p_ska(M,s,o,ch,ml,at,b):
    for t,m in walk(ch):M.add(upright(hz(m),b*.85),at(o+t)+hum(),.62,0,.04)
    for t,l,c in ch:
        r,iv=chord(c)
        for k in range(int(l)):
            for m in voic(r,iv,57):M.add(organ(hz(m),b*.22),at(o+t+k+.5),.085,-.35,.2);M.add(pluck(hz(m),b*.13,.75,.985),at(o+t+k+.5)+.004,.1,.4,.15)
        if s!=2:
            for m in voic(r,iv,60)[:3]:M.add(brass(hz(m),b*.3,.55),at(o+t+l-1.0),.035,-.2,.3)
    for t,m,l in ml:
        if s==2:M.add(organ(hz(m),b*l*.92),at(o+t),.3,.1,.25);M.add(flute(hz(m+12),b*l*.9),at(o+t),.09,.3,.4)
        else:
            M.add(brass(hz(m-12),b*l*.86,.95),at(o+t)+hum(),.36,-.12,.25);M.add(brass(hz(m),b*l*.84,.75),at(o+t)+hum(),.24,.18,.3)
            if s==3 or(s==1 and t>=16):M.add(brass(hz(m-12+{0:4}.get(0)-1 if m%12 in(2,4,7,9) else m-8),b*l*.8,.6),at(o+t)+hum(),.06,.4,.3)
    for q in range(32):
        M.add(hat(),at(o+q),.22,.3,.05);M.add(hat(q%4==3),at(o+q+.5),.34,.3,.08)
        if q%4 in(0,2):M.add(kick(),at(o+q),.55,0,.03)
        if q%4==2 or q%4==0:pass
        if q%2==1:M.add(rim() if s==0 else snare(),at(o+q),.34 if s==0 else .4,.08,.18)
        if s in(1,3):M.add(tamb(),at(o+q+.5),.16,-.4,.1)
    for k in range(6):M.add(snare(),at(o+30.5+k*.25),.12+.05*k,.05,.15)
    M.add(crash(),at(o),.16,.2,.2)
# 2 Strand: Bossa mit Nylongitarre und Flöte
def p_bossa(M,s,o,ch,ml,at,b):
    for t,l,c in ch:
        r,iv=chord(c);base=r+36 if r+36<=43 else r+24
        for k,m in((0,base),(1.5,base+7),(2,base+7),(3.5,base)):
            if k<l:M.add(upright(hz(m),b*(1.3 if k in(0,2) else .42)),at(o+t+k)+hum(),.55 if k in(0,2) else .36,0,.05)
        two=int(t//4)%2
        for k in((0,1,2.5,3.5) if not two else(.5,1.5,2,3)):
            for j,m in enumerate(voic(r,iv,55)):M.add(pluck(hz(m),b*.55,.32,.993),at(o+t+k)+j*.006+hum(.004),.17,-.3,.22)
    for t,m,l in ml:
        if s==2:M.add(vibes(hz(m),b*l),at(o+t),.2,.25,.3);M.add(flute(hz(m-12),b*l*.95),at(o+t),.07,-.1,.35)
        else:
            M.add(flute(hz(m),b*l*.95),at(o+t)+hum(),.25,.1,.4)
            if s in(1,3):M.add(pluck(hz(m-12),b*l*.9,.4,.994),at(o+t)+.006,.17,.42,.3)
    for q in range(64):M.add(shaker(),at(o+q/2),.3 if q%2 else .2,.4,.06)
    for z in range(4):
        for k in(0,1.5,3,5,6.5):M.add(rim(),at(o+z*8+k),.22,-.25,.25)
        for k in range(8):M.add(kick(48,.25),at(o+z*8+k),.22 if k%2==0 else .14,0,.02)
    for k in(27,27.5,29.5,30,31,31.5):M.add(tek(.6),at(o+k),.25,.5,.3)
# 3 Winter: Swing-Trio mit Vibrafon
def p_swing(M,s,o,ch,ml,at,b):
    for t,m in walk(ch):M.add(upright(hz(m),b*.92),at(o+t)+hum(),.62,0,.06)
    for t,l,c in ch:
        r,iv=chord(c)
        for m in voic(r,iv,55):
            M.add(strings(hz(m),b*l*.92),at(o+t),.05 if s else .03,(m%5-2)*.2,.35)
            for k in((0,1.5) if l==4 else(0,)):M.add(rhodes(hz(m),b*.4,.4),at(o+t+k)+hum(),.055,-.3,.2)
    for t,m,l in ml:
        if s==2:M.add(brass(hz(m-12),b*l*.9,.5,True),at(o+t)+.01,.2,-.1,.4)
        else:
            M.add(vibes(hz(m),b*l),at(o+t)+hum(.004),.27,.12,.35)
            if s==3:M.add(celesta(hz(m+12)),at(o+t),.07,.5,.5)
            if s==1:M.add(vibes(hz(m-(3 if m%12 in(2,7,9,0) else 4)),b*l),at(o+t),.1,.3,.35)
    for q in range(32):
        M.add(ride(),at(o+q),.3,.35,.1)
        if q%2:M.add(ride(),at(o+q+.5),.2,.35,.1);M.add(brushhit(),at(o+q),.5,-.1,.15);M.add(hat(),at(o+q),.25,-.3,.05)
        M.add(brush(b*.9),at(o+q),.3,-.15,.1)
        if q%4==0:M.add(kick(50,.22),at(o+q),.22,0,.02)
        M.add(tamb(),at(o+q),.05,.55,.2)
# 4 Wüste: Oud, Darbuka und Ney
def p_oud(M,s,o,ch,ml,at,b):
    for t,l,c in ch:
        r,iv=chord(c);base=r+36 if r+36<=45 else r+24
        for k,m,d in((0,base,.7),(1.5,base+12,.3),(2,base,.6),(3,base+7,.35),(3.5,base+12,.3)):
            if k<l:M.add(ebass(hz(m),b*d),at(o+t+k)+hum(),.34,0,.04)
        for k in(.5,1.5,2.5,3.5):
            if k<l:
                for j,m in enumerate(voic(r,iv,55)[:3]):M.add(pluck(hz(m),b*.2,.6,.988),at(o+t+k)+j*.007,.11,.42,.15)
        M.add(strings(hz(r+36 if r>6 else r+48),b*l),at(o+t),.05,-.3,.4)
    for t,m,l in ml:
        if s==2:M.add(flute(hz(m-12),b*l*.97,True),at(o+t)+hum(),.27,.05,.5)
        else:
            n=max(1,int(round(l/.25))) if l>=1 else 1 # Triller der Oud auf langen Tönen
            for k in range(n):M.add(pluck(hz(m-12),b*(l/n)*.95,.55,.991),at(o+t+k*l/n)+hum(.004),.6 if k==0 else .3,-.1,.25)
            if s:M.add(pluck(hz(m),b*l*.8,.7,.99),at(o+t)+.008,.13,.3,.3)
            if s==3:M.add(flute(hz(m-12),b*l*.9,True),at(o+t),.09,.35,.5)
    for z in range(8):
        for k,f,v in((0,dum,.6),(.5,tek,.34),(1.5,tek,.34),(2,dum,.5),(3,tek,.4),(.75,tek,.13),(1.25,tek,.12),(2.5,tek,.16),(2.75,tek,.14),(3.5,tek,.17),(3.75,tek,.15)):M.add(f(),at(o+z*4+k)+hum(.003),v,.15 if f is tek else 0,.18)
        for k in(1,3):M.add(clap(),at(o+z*4+k),.16,-.35,.25)
        if s in(1,3):
            for k in range(8):M.add(tamb(),at(o+z*4+k/2),.13 if k%2 else .08,.5,.12)
    for k in range(8):M.add(tek(),at(o+30+k*.25),.14+.03*k,.2,.2)
# 5 Nacht: Soul mit E-Piano und gedämpfter Trompete
def p_soul(M,s,o,ch,ml,at,b):
    for t,l,c in ch:
        r,iv=chord(c);base=r+36 if r+36<=43 else r+24
        for k,m,d in((0,base,.65),(.75,base,.2),(1.5,base+12,.3),(2.25,base+7,.22),(2.5,base+10 if 10 in iv else base+7,.4),(3.5,base+12,.22)):M.add(ebass(hz(m),b*d),at(o+t+k)+hum(.004),.36,0,.03)
        for k,d in((0,1.3),(1.75,.35),(2.5,1.3)):
            for m in voic(r,iv,57):M.add(rhodes(hz(m),b*d,.75),at(o+t+k)+hum(.005),.12,-.25+.5*(k==2.5),.25)
        if s in(2,3):
            for m in voic(r,iv,60):M.add(strings(hz(m),b*l),at(o+t),.035,.3,.4)
    for t,m,l in ml:
        if s==2:M.add(vibes(hz(m),b*l),at(o+t),.21,.2,.35);M.add(flute(hz(m-12),b*l*.9),at(o+t),.08,-.2,.4)
        else:
            M.add(brass(hz(m-12),b*l*.93,.7,True,.009,.035,(-4,4)),at(o+t)+hum(),.4,.05,.45)
            if s==3:M.add(rhodes(hz(m),b*l*.9,.9),at(o+t),.08,.4,.4)
    for q in range(32):
        M.add(kick(48),at(o+q),.52 if q%4 in(0,2) or s in(1,2) else .0001,0,.02)
        if q%2:M.add(clap(),at(o+q),.42,.05,.25);M.add(snare(),at(o+q),.16,0,.1)
        for k in range(4):M.add(shaker(),at(o+q+k/4+(.035 if k%2 else 0)),(.13,.08,.24,.09)[k],.42,.05)
        M.add(hat(q%4==3),at(o+q+.5),.3,-.35,.06)
    for k in(2.75,10.75,18.75,26.75):M.add(kick(48),at(o+k),.35,0,.02);M.add(rim(),at(o+k+.5),.14,.5,.3)
S={
'wiese':lambda:song(142,'F|Dm|Gm|C7|F|Dm|Gm C7|F','Bb|Bb|F|F|G7|G7|C7|C7',
 'r/.5 C5/.5 F5/.5 G5/.5 A5/1 F5/1|A5/.5 G5/.5 F5/.5 D5/1.5 r/1|r/.5 D5/.5 G5/.5 A5/.5 Bb5/1 G5/1|Bb5/.5 A5/.5 G5/.5 E5/1.5 r/1|r/.5 C5/.5 F5/.5 G5/.5 A5/1 C6/1|D6/.5 C6/.5 A5/.5 F5/1.5 r/1|G5/.5 A5/.5 Bb5/.5 G5/.5 E5/.5 G5/.5 C5/1|F5/1 r/.5 F5/.5 F5/1 r/1',
 'D5/1.5 F5/.5 Bb5/2|A5/.5 Bb5/.5 A5/.5 G5/.5 F5/1 D5/1|C5/1.5 F5/.5 A5/2|G5/.5 A5/.5 G5/.5 F5/.5 C5/2|D5/.5 D5/.5 G5/.5 G5/.5 B5/1 B5/1|A5/.5 G5/.5 F5/.5 D5/.5 B4/1 D5/1|C5/1 E5/1 G5/1 Bb5/1|C6/.5 C6/.5 r/.5 C6/.5 C6/1 r/1',p_ska,.07,rd=1.1),
'strand':lambda:song(128,'CM7|CM7|Dm7|G7|Em7|A7|Dm7|G7','FM7|Fm6|Em7|A7|Dm7|G7|CM7|G7',
 'G5/1.5 E5/.5 D5/.5 E5/1.5|G5/.5 A5/.5 G5/1 E5/1 r/1|F5/1.5 D5/.5 C5/.5 D5/1.5|F5/.5 G5/.5 F5/1 B4/1 r/1|B5/1.5 G5/.5 F#5/.5 G5/1.5|A5/.5 B5/.5 A5/1 C#5/1 E5/1|D5/1 F5/1 A5/1 C6/1|B5/1.5 A5/.5 G5/2',
 'A5/2 C6/1 A5/1|Ab5/2 C6/1 Ab5/1|G5/1.5 B5/.5 D6/1 B5/1|A5/1 G5/1 E5/1 C#5/1|F5/.5 A5/.5 C6/1 A5/.5 F5/.5 D5/1|B5/1 A5/1 F5/1 D5/1|E5/1.5 G5/.5 C5/2|r/4',p_bossa,0,rd=1.6),
'winter':lambda:song(118,'BbM7|Gm7|Cm7|F7|Dm7|G7|Cm7 F7|Bb6','EbM7|Ebm6|Bb6|G7|C7|C7|F7|F7',
 'F5/.5 D5/.5 F5/1 Bb5/1.5 A5/.5|G5/1 D5/1 r/1 D5/.5 Eb5/.5|G5/.5 Eb5/.5 G5/1 C6/1.5 Bb5/.5|A5/1 F5/1 r/2|A5/.5 F5/.5 A5/1 D6/1.5 C6/.5|B5/1 G5/1 F5/.5 D5/.5 B4/1|C5/.5 Eb5/.5 G5/.5 Bb5/.5 A5/.5 G5/.5 F5/.5 Eb5/.5|D5/1 F5/1 Bb5/1 r/1',
 'G5/2 Bb5/1 D6/1|Gb5/2 Bb5/1 C6/1|D6/1.5 C6/.5 Bb5/1 F5/1|F5/1 D5/1 B4/1 D5/1|E5/.5 G5/.5 Bb5/1 A5/.5 G5/.5 E5/1|G5/1 E5/1 C5/1 E5/1|F5/1 A5/1 C6/1 Eb6/1|D6/.5 C6/.5 A5/.5 F5/.5 r/2',p_swing,.16,rd=1.5),
'wueste':lambda:song(104,'D|D|Eb|D|Gm|D|Cm Eb|D','Gm|Cm|D|D|Gm|Eb|Cm|D',
 'D5/.5 Eb5/.25 F#5/.25 G5/.5 F#5/.5 Eb5/.5 D5/.5 A4/1|F#5/.5 G5/.25 A5/.25 Bb5/.5 A5/.5 G5/.5 F#5/.5 D5/1|Bb5/.5 A5/.25 G5/.25 Bb5/.5 A5/.5 G5/.5 Eb5/.5 G5/1|F#5/.5 Eb5/.25 D5/.25 Eb5/.5 C5/.5 D5/2|G5/.5 A5/.25 Bb5/.25 C6/.5 Bb5/.5 A5/.5 G5/.5 D5/1|A5/.5 G5/.25 F#5/.25 G5/.5 F#5/.5 Eb5/.5 D5/.5 A5/1|Eb5/.5 G5/.5 C6/.5 Bb5/.5 A5/.5 G5/.5 F#5/.5 Eb5/.5|D5/1 r/.5 D5/.5 D5/1 r/1',
 'D6/2 C6/.5 Bb5/.5 A5/1|G5/2 Eb5/1 G5/1|F#5/1.5 G5/.5 A5/2|Bb5/.5 A5/.5 G5/.5 F#5/.5 D5/2|G5/1 Bb5/1 D6/2|Eb6/1 D6/.5 C6/.5 Bb5/2|C6/1 Bb5/.5 A5/.5 G5/1 Eb5/1|F#5/1 A5/1 D6/2',p_oud,0,rd=1.9,dark=4200),
'nacht':lambda:song(108,'FM9|Em7|Dm9|Am9|FM9|Em7|Dm9|Am9','Dm9|G13|CM9|Am9|Dm9|G13|E7#9|E7',
 'r/.5 E5/.5 G5/.5 A5/1 G5/.5 E5/1|D5/.5 E5/1.5 r/.5 B4/.5 D5/1|r/.5 C5/.5 D5/.5 F5/1 E5/.5 C5/1|A4/.5 C5/1.5 r/2|r/.5 E5/.5 G5/.5 C6/1 B5/.5 G5/1|A5/.5 G5/1 E5/.5 D5/1 E5/1|F5/.5 E5/.5 D5/.5 C5/.5 D5/1 A4/1|A4/2 r/2',
 'A5/1.5 G5/.5 F5/1 E5/1|D5/1.5 E5/.5 F5/1 B4/1|E5/1.5 G5/.5 B5/2|A5/.5 G5/.5 E5/.5 C5/.5 E5/2|A5/1.5 C6/.5 A5/1 F5/1|E5/.5 F5/.5 G5/.5 A5/.5 B5/2|G#5/1 B5/1 D6/1 C6/1|B5/2 G#5/1 r/1',p_soul,.02,rd=1.8,dark=4600)}
if __name__=='__main__':
    out={}
    for k,f in S.items():
        y=f();n=y.shape[1];pad=int(.25*SR);z=np.concatenate([y[:,-pad:],y,y[:,:pad]],1) # vorn/hinten periodisch verlängert
        wavfile.write(f'{k}.wav',SR,(z.T*32767).astype(np.int16));subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{k}.wav','-b:a','112k','-ar','44100',f'{k}.mp3'],check=True)
        out[k]=n/SR;print(k,round(n/SR,1),'s','peak',round(np.abs(y).max(),2),'rms',round(float(np.sqrt((y**2).mean())),3),flush=True)
    json.dump(out,open('music.json','w'))
