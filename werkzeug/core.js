/* ---------- Regeln & Löser ----------
   Spur nimmt ein Auto an, wenn ihr hinterstes (oberes) Auto dieselbe Farbe hat – unten schiebt es eins heraus.
   Leere Spuren nehmen jede Farbe. Ist eine Spur voll und einfarbig, räumt sie sich; Schrankenspuren schließen danach. */
const SF=1.02; // Höhe eines Stellplatzes in Spurbreiten
function geo(cols,rows){const g=1.05,w=cols+2*g,h=rows*SF+2*g,L=2*(w+h),i=[],o=[];for(let k=0;k<cols;k++){i.push(w/2+h+g+k+.5);o.push((w/2-(g+k+.5)+L)%L)}return{L,i,o}}
const mono=c=>{for(let i=1;i<c.length;i++)if(c[i]!==c[0])return false;return true};
function accepts(S,l,col){ // 0 nein, 1 leer, 2 Farbe passt
  if(l.closed||(l.lock&&S.done<l.lock))return 0;
  if(!l.c.length)return 1;
  return l.c[0]===col&&(l.c.length===S.K||mono(l.c))?2:0;
}
function wants(S,col){let e=0;for(const l of S.lanes){const a=accepts(S,l,col);if(a===2)return 2;if(a)e=1}return e}
function put(S,l,col){ // gibt herausgeschobene Farbe oder null zurück; räumt volle einfarbige Spur
  let out=null;if(l.c.length===S.K)out=l.c.pop();l.c.unshift(col);
  if(l.c.length===S.K&&mono(l.c)){l.c=[];S.done++;if(l.gate)l.closed=true}
  return out;
}
function settle(S,G){
  for(let n=0;n<600;n++){
    let bd=1e9,bc=null,bl=-1;
    for(const c of S.ring){const w=wants(S,c.col);if(!w)continue;
      for(let i=0;i<S.lanes.length;i++)if(accepts(S,S.lanes[i],c.col)===w){const d=(G.i[i]-c.s+G.L*2)%G.L;if(d<bd){bd=d;bc=c;bl=i}}}
    if(!bc)return;
    for(const c of S.ring)c.s=(c.s+bd)%G.L;
    const o=put(S,S.lanes[bl],bc.col);S.ring.splice(S.ring.indexOf(bc),1);if(o!=null)S.ring.push({col:o,s:G.o[bl]});
  }
}
const groupOf=(S,j)=>{const d=S.qi[j];const g=S.links.find(g=>g.some(m=>m[0]===j&&m[1]===d));return g||[[j,d]]};
function canTap(S,j){if(S.qi[j]>=S.q[j].length)return false;const g=groupOf(S,j);return g.every(m=>S.qi[m[0]]===m[1])&&S.ring.length+g.length<=S.cap}
function tapQ(S,j){groupOf(S,j).forEach((m,k)=>{S.ring.push({col:S.q[m[0]][m[1]],s:-k*1.3});S.qi[m[0]]++});for(const c of S.ring)if(c.s<0)c.s+=S.GL}
const isWon=S=>!S.ring.length&&S.q.every((q,j)=>S.qi[j]>=q.length)&&S.lanes.every(l=>!l.c.length);
const cloneS=S=>({K:S.K,cap:S.cap,done:S.done,GL:S.GL,links:S.links,q:S.q,qi:S.qi.slice(),ring:S.ring.map(c=>({col:c.col,s:c.s})),lanes:S.lanes.map(l=>({c:l.c.slice(),gate:l.gate,closed:l.closed,lock:l.lock}))});
const spin=(S,G,R)=>{const d=R()*G.L;for(const c of S.ring)c.s=(c.s+d)%G.L}; // Autos kreisen weiter: Zeitpunkt des nächsten Zugs ist beliebig
function playout(S0,G,R,smart){ // ein Zufallsspiel; gibt Zugliste bei Sieg, sonst null
  const S=cloneS(S0),mv=[];settle(S,G);
  for(;;){
    if(isWon(S))return mv;
    const op=[];let tot=0;
    for(let j=0;j<S.q.length;j++)if(canTap(S,j)){
      const g=groupOf(S,j);let w=.05;
      for(const m of g){const a=wants(S,S.q[m[0]][m[1]]);w+=a===2?1:a?.25:0}
      if(!smart)w=1;else if(S.ring.length+g.length>=S.cap-1&&w<.9)w*=.08;op.push([j,w]);tot+=w}
    if(!op.length)return null;
    let r=R()*tot,j=op[0][0];for(const o of op){r-=o[1];if(r<=0){j=o[0];break}}
    mv.push(j);spin(S,G,R);tapQ(S,j);settle(S,G);
  }
}
function solve(S0,G,R,ms,max){const t=Date.now();for(let n=0;n<(max||1e9);n++){const m=playout(S0,G,R,n%4!==3);if(m)return m;if(Date.now()-t>ms)return null}return null}
function robust(S0,G,mv,R,n){let k=0;for(let t=0;t<n;t++){const S=cloneS(S0);settle(S,G);let ok=true;for(const j of mv){if(!canTap(S,j)){ok=false;break}spin(S,G,R);tapQ(S,j);settle(S,G)}if(ok&&isWon(S))k++;else if(t>5&&k<t*.5)break}return k/n}
const sig=S=>S.lanes.map(l=>(l.closed?'x':'')+l.c.join('')).join('|')+'/'+S.ring.map(c=>c.col).sort().join('')+'/'+S.qi.join()+'/'+S.cap;
function route(S0,G,mv,map){const S=cloneS(S0);settle(S,G);for(const j of mv){if(!canTap(S,j))return;map.set(sig(S),j);spin(S,G,Math.random);tapQ(S,j);settle(S,G)}}
/* Level-Text: Farben a–i, Großbuchstabe = verdeckt. {k:Reihen,l:Spuren,g:Schranken,u:Schloss,q:Schlangen,x:Kopplungen, s:geprüfte Lösung} */
const cc=ch=>ch.toLowerCase().charCodeAt(0)-97;
function fromLevel(D,cap){const G=geo(D.l.length,D.k);return{G,S:{K:D.k,cap:cap||5,done:0,GL:G.L,links:D.x||[],q:D.q.map(s=>[...s].map(cc)),qi:D.q.map(()=>0),ring:[],
  lanes:D.l.map((s,i)=>({c:[...s].map(cc),gate:D.g?D.g[i]==='1':false,closed:false,lock:D.u?D.u[i]:0}))}}}
