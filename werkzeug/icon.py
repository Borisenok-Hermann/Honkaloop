from playwright.sync_api import sync_playwright
import base64,io
from PIL import Image
u=open('hero.txt').read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);g=b.new_page(viewport={'width':1024,'height':1024})
    g.set_content('<canvas id=c width=1024 height=1024 style="position:fixed;left:0;top:0"></canvas>')
    g.evaluate('''async u=>{const x=document.getElementById('c').getContext('2d'),P=Math.PI;
     const L=(x0,y0,x1,y1,...s)=>{const q=x.createLinearGradient(x0,y0,x1,y1);s.forEach((v,i)=>q.addColorStop(i/(s.length-1),v));return q};
     x.fillStyle=L(0,0,300,1024,'#ffd84d','#ffb21f','#ff8a1f');x.fillRect(0,0,1024,1024);
     // Sonnenstrahlen, ganz weich
     x.save();x.translate(512,500);x.globalAlpha=.16;x.fillStyle='#fff';for(let i=0;i<14;i++){x.rotate(P/7);x.beginPath();x.moveTo(0,0);x.lineTo(1000,-105);x.lineTo(1000,105);x.fill()}x.restore();
     const hg=x.createRadialGradient(330,150,0,330,150,760);hg.addColorStop(0,'rgba(255,255,255,.6)');hg.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=hg;x.fillRect(0,0,1024,1024);
     const arc=(r,w,st)=>{x.lineWidth=w;x.strokeStyle=st;x.beginPath();x.arc(512,500,r,0,7);x.stroke()};
     // Glasring mit Straße
     x.save();x.shadowColor='rgba(150,60,0,.45)';x.shadowBlur=60;x.shadowOffsetY=30;arc(330,178,'#5a4be0');x.restore();
     arc(330,178,L(200,100,800,950,'#8f82ff','#5a49e6','#3a2cb8'));
     x.setLineDash([62,42.5]);x.lineCap='round';arc(330,15,'rgba(255,255,255,.85)');x.setLineDash([]);x.lineCap='butt';
     arc(330,178,L(0,90,0,900,'rgba(255,255,255,.34)','rgba(255,255,255,0)','rgba(255,255,255,.12)'));
     for(const r of[417,243])arc(r,9,L(200,100,800,950,'rgba(255,255,255,1)','rgba(255,255,255,.3)','rgba(255,255,255,.85)'));
     const i=new Image();await new Promise(r=>{i.onload=r;i.src=u});
     // Schatten unter dem Auto
     x.save();x.filter='blur(26px)';x.fillStyle='rgba(50,15,60,.55)';x.beginPath();x.ellipse(522,792,300,82,0,0,7);x.fill();x.restore();
     x.drawImage(i,-22,-62,1090,1090)}''',u)
    I=Image.open(io.BytesIO(g.screenshot())).convert('RGB');b.close()
for f,n in(('apple-touch-icon',180),('favicon-32',32),('icon-192',192),('icon-512',512),('icon-1024',1024)):I.resize((n,n),Image.LANCZOS).save(f'/home/claude/honkaloop/{f}.png')
W=Image.open('props.png').convert('RGB').resize((1180,590));O=Image.new('RGB',(1180,590+600),'white');O.paste(W,(0,0));O.paste(I.resize((580,580)),(0,600));O.paste(I.resize((180,180)),(620,620));O.paste(I.resize((60,60)),(830,620));O.save('ic.png')
