const fs=require('fs');eval(fs.readFileSync('core.js','utf8').replace(/^const /gm,'var ').replace(/^function /gm,'function '));
function mul(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const pick=(R,a)=>a[Math.floor(R()*a.length)],N=300;
function params(n,R){
  if(n===1)return{L:3,K:4,C:3,Q:2,E:2,run:.75};
  if(n===2)return{L:3,K:4,C:3,Q:3,E:3,run:.5};
  if(n===3)return{L:4,K:4,C:4,Q:3,E:3,run:.45};
  const t=Math.min(1,n/120),wave=((n%5)/4-.5)*.25,d=Math.max(0,Math.min(1,t+wave));
  const L=Math.round(4+d*3*(.6+R()*.4)),K=Math.round(4+d*2.3*(.6+R()*.5)),Q=R()<.25+d*.2?(n>40&&R()<.4?4:2):3;
  const C=Math.min(9,Math.max(4,Math.round(4+d*4.4-R()*1.2)));
  return{L,K,C,Q,E:Math.max(2,Math.round(2+d*3+R()*1.5)),run:.4-.25*d,
    gates:n>=8&&R()<.55?Math.ceil(R()*Math.min(3,L-2)):0,hidQ:n>=12&&R()<.3+.15*d,hidL:n>=18&&R()<.35,link:n>=25&&R()<.4?1+Math.floor(R()*2):0,lock:n>=33&&R()<.35?1:0};
}
const force={8:{gates:2},9:{gates:1},12:{hidQ:1},13:{hidQ:1},18:{hidL:1},19:{hidL:1},25:{link:1},26:{link:1},33:{lock:1},34:{lock:1}};
function make(p,R){
  const T=Math.max(p.L+p.E,p.C),cnt=Array(p.C).fill(1);for(let i=p.C;i<T;i++)cnt[Math.floor(R()*p.C)]++;
  let bag=[];cnt.forEach((k,c)=>{for(let i=0;i<k*p.K;i++)bag.push(c)});
  // Mischen, dabei etwas zu kurzen Farbläufen neigen
  const seq=[];let last=-1;while(bag.length){let i=Math.floor(R()*bag.length);if(last>=0&&R()<p.run){const j=bag.indexOf(last);if(j>=0)i=j}last=bag[i];seq.push(bag.splice(i,1)[0])}
  const lanes=[];for(let i=0;i<p.L;i++)lanes.push(seq.splice(0,p.K));
  const q=Array.from({length:p.Q},()=>[]);seq.forEach((c,i)=>q[i%p.Q].push(c));
  // hintere Farben möglichst verschieden
  const seen=new Set();for(const l of lanes){if(seen.has(l[0])){const k=l.findIndex(c=>!seen.has(c));if(k>0)[l[0],l[k]]=[l[k],l[0]]}seen.add(l[0])}
  if(lanes.some(l=>mono(l)))return null;
  const ch=(c,h)=>String.fromCharCode((h?65:97)+c);
  const D={k:p.K,l:lanes.map(l=>l.map((c,i)=>ch(c,p.hidL&&i>0&&i<p.K-1&&R()<.6)).join('')),q:q.map(l=>l.map((c,i)=>ch(c,p.hidQ&&i>0&&R()<.55)).join(''))};
  if(p.gates){const g=Array(p.L).fill('0');for(let k=0;k<p.gates;){const i=Math.floor(R()*p.L);if(g[i]==='0'){g[i]='1';k++}}D.g=g.join('')}
  if(p.lock){D.u=Array(p.L).fill(0);D.u[Math.floor(R()*p.L)]=1+Math.floor(R()*2)}
  if(p.link){D.x=[];const m=Math.min(...q.map(a=>a.length));for(let k=0;k<p.link;k++){const row=Math.floor(R()*m),n=p.Q>2&&R()<.35?3:2,j=Math.floor(R()*(p.Q-n+1));if(!D.x.some(g=>g[0][1]===row))D.x.push(Array.from({length:n},(_,i)=>[j+i,row]))}}
  return D;
}
let minR=1;const out=[];const T0=Date.now();
const ONLY=process.argv[2]?process.argv[2].split(',').map(Number):null,OFF=+(process.argv[3]||0),OLD=ONLY?JSON.parse(fs.readFileSync('levels.json')):null;
for(let n=1;n<=N;n++){
  if(ONLY&&!ONLY.includes(n)){out.push(OLD[n-1]);continue}
  const hard=n>=20&&n%10===0,target=n<=3?1:n<=7?.9:hard?Math.max(.03,.3-n*.004):Math.max(.12,.85-n*.008);
  const cand=[];
  for(let a=0;a<70;a++){
    const R=mul(n*7919+(a+OFF)*104729+5),p=Object.assign(params(n,R),force[n]||{}),D=make(p,R);if(!D)continue;
    const{S,G}=fromLevel(D);let w=0;const M=60;for(let i=0;i<M;i++)if(playout(S,G,R,true))w++;
    const pr=w/M;if(pr===0)continue;cand.push([Math.abs(pr-target),pr,D]);if(cand.filter(c=>c[0]<.06).length>=4)break;
  }
  cand.sort((a,b)=>a[0]-b[0]);let best=null,rb=0;
  for(const [,pr,D] of cand){const{S,G}=fromLevel(D),R=mul(n),seen=new Set();let bs=null;rb=0;
    for(let i=0;i<2500&&rb<1;i++){const m=playout(S,G,R,i%5!==4);if(!m||seen.has(m.join('')))continue;seen.add(m.join(''));const q=robust(S,G,m,R,60);if(q>rb){rb=q;bs=m}}
    if(rb>=1){best=D;best._p=pr;best.s=bs.join('');break}}
  if(!best){console.log('kein Level',n);continue}
  minR=Math.min(minR,rb);if(hard)best.h=1;out.push(best);
  if(n<=12||n%20===0)console.log(n,'L',best.l.length,'K',best.k,'Q',best.q.length,'q',best.q[0].length,'Sieg%',best._p.toFixed(2),target.toFixed(2),Object.keys(best).filter(k=>'guxh'.includes(k)).join(''));
}
out.forEach(d=>delete d._p),console.log('min robust',minR);fs.writeFileSync('levels.json',JSON.stringify(out));console.log(out.length,JSON.stringify(out).length,'Bytes',Date.now()-T0,'ms');
