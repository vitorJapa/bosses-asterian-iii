// Mesmo calculo do atualizar.py, para rodar no navegador (Web Worker) a cada visita.
// Horarios de Brasilia, guardados como se fossem UTC. Unidade das contas: dias.
const DIA=864e5,T0=Date.UTC(2026,0,1);
const FIX={Feroxa:[13],"Gaz'haragoth":[1,15]},HORA={Feroxa:17,"Gaz'haragoth":20},HS=[1,3,7,14,30];
const P=x=>Date.parse(x.slice(0,16)+':00Z'),iso=t=>new Date(t).toISOString().slice(0,16),days=(a,b)=>(b-a)/DIA,d0=t=>Math.floor(t/DIA)*DIA;
const norm=s=>s.toLowerCase().replace('weakened ','').replace(/[^a-z]/g,''),mean=a=>a.reduce((x,y)=>x+y,0)/a.length,K=(b,w)=>b+'|'+w;
const quant=(a,q)=>{const i=(a.length-1)*q,k=Math.floor(i);return a[k]+(a[Math.min(k+1,a.length-1)]-a[k])*(i-k)};
const br=s=>{const m=/^(\d\d)\/(\d\d)\/(\d{4})(?: (\d\d):(\d\d))?$/.exec(s);if(!m)throw Error('data invalida: '+s);return Date.UTC(m[3],m[2]-1,m[1],m[4]??12,m[5]??0)};

function calcular(S,otb,agora){
  const RT=P(S.rt_ate),OTB=br(otb.updated),NOW=Math.max(agora,RT,OTB);
  const MU=S.mundos,W0=MU.principal,AS=MU.instancia,ms=o=>Object.fromEntries(Object.entries(o).map(([w,x])=>[w,P(x)])),AB=ms(MU.abertura),FE=ms(MU.fechamento),OPEN=AB[W0];
  // 'asterian' no otbosstracker era o Asterian I e pode virar o Asterian novo: antes da abertura vale o antigo
  const rom={asterian:'Asterian I','asterian-ii':'Asterian II','asterian-iii':'Asterian III','asterian-iv':'Asterian IV','asterian-v':'Asterian V'},OTBW=new Set;
  const nomes=Object.fromEntries(Object.keys(S.ev).map(b=>[norm(b),b])),TOT=new Map,aprox=new Map,cob=new Set;
  for(const [w,x] of Object.entries(otb.worlds)){const W=rom[w]||w[0].toUpperCase()+w.slice(1);OTBW.add(W);
    for(const b of [...x.bosses,...x.demonLords]){const n=nomes[norm(b.boss)]||b.boss;cob.add(n);TOT.set(K(n,W),b.total_mortes);const L=b.last_kills.map(q=>br(q.date));aprox.set(K(n,W),L);if(w==='asterian')aprox.set(K(n,'Asterian'),L.filter(t=>d0(t)>d0(AB.Asterian)))}}
  const G=new Map;
  for(const [b,ws] of Object.entries(S.ev))for(const [w,L] of Object.entries(ws)){const e=[];for(const m of L){const t=T0+m*6e4;if(!e.length||t-e.at(-1)>=20*36e5)e.push(t)}G.set(K(b,w),e)}
  for(const [k,L] of aprox)for(const t of [...L].sort((a,b)=>a-b)){const e=G.get(k)||[],w=k.split('|')[1];if(t>=(FE[w]??Infinity)||w in AB&&d0(t)<d0(AB[w]))continue;
    if(d0(t)>=d0(RT)&&d0(t)<=d0(OTB)&&e.every(x=>Math.abs(days(t,x))>1)){e.push(Math.min(t,OTB));e.sort((a,b)=>a-b);G.set(k,e)}}
  const asof=(b,w)=>Math.min(cob.has(b)&&OTBW.has(w)?Math.max(OTB,RT):RT,FE[w]??Infinity),dois=k=>k.split('|');
  const bs=[...new Set([...[...G.keys()].map(k=>dois(k)[0]),...[...TOT].filter(x=>x[1]).map(x=>dois(x[0])[0])])].sort(),ws=[...new Set([...[...G.keys()].map(k=>dois(k)[1]),...Object.keys(AB)])].sort(),vivos=ws.filter(w=>!(w in FE));
  const lac=S.lacunas.map(g=>g.map(P)),lacB=S.lacunas_bellum.map(g=>g.map(P)),gaps=w=>w==='Bellum'?[...lac,...lacB]:lac;
  const IV=new Map;
  for(const [k,ev] of G){const [b,w]=dois(k),fim=asof(b,w);IV.set(k,ev.map((x,i)=>{const nx=ev[i+1],lim=nx||fim,c=gaps(w).map(g=>g[0]).filter(g=>x<g&&g<lim);return c.length?[days(x,Math.min(...c)),0]:nx?[days(x,nx),1]:[Math.max(days(x,fim),0),0]}))}
  const CL=ws.filter(w=>!AS.includes(w)),PO={},DI={};
  for(const b of bs){const iv=PO[b]=CL.flatMap(w=>IV.get(K(b,w))||[]);if(iv.reduce((s,x)=>s+x[1],0)<3)continue;
    let s=1,ac=0;const v=[],c=[];
    for(const t of [...new Set(iv.filter(x=>x[1]).map(x=>x[0]))].sort((a,b)=>a-b)){const n=iv.filter(x=>x[0]>=t).length,k=iv.filter(x=>x[0]===t&&x[1]).length;v.push(t);ac+=s*k/n;c.push(ac);s*=1-k/n}
    DI[b]={v,c:c.map(x=>x/ac)}}
  const sorteia=({v,c})=>{const r=Math.random();let a=0,z=c.length-1;while(a<z){const m=(a+z)>>1;c[m]>r?z=m:a=m+1}return v[a]*(.97+.06*Math.random())};
  // desconto de servidor novo: mortes registradas / esperadas nos mundos de instancia, ultimos 30 dias
  let esp=0,ob=0;const jan={};for(const w of AS)(jan[AB[w]+'|'+Math.min(FE[w]??RT,RT)]??=[]).push(w);
  for(const b in DI){if(FIX[b])continue;for(const [k,gr] of Object.entries(jan)){const [o,f]=k.split('|').map(Number),dd=days(o,f),lo=Math.max(0,days(o,RT)-30);if(dd<=lo)continue;
      let n=0;for(let i=0;i<1000;i++)for(let t=sorteia(DI[b]);t<=dd;t+=sorteia(DI[b]))if(t>lo)n++;esp+=gr.length*n/1000;
      for(const w of gr)for(const t of G.get(K(b,w))||[]){const x=days(o,t);if(lo<x&&x<=dd)ob++}}}
  const Q=Math.min(.95,Math.max(.4,ob/esp));
  const sim=(b,w,ev0,H,N)=>{const el=Math.max(days(ev0,asof(b,w)),0),sh=days(ev0,NOW),out=[];
    for(let i=0;i<40*N&&out.length<N;i++){let t=0,ok=true;const z=[];for(;;){t+=sorteia(DI[b]);if(t>sh+H)break;if(Math.random()>=Q)continue;if(t<=el){ok=false;break}if(t>sh)z.push(t-sh)}if(ok)out.push(z)}
    if(out.length<200){const T=PO[b].reduce((s,x)=>s+x[0],0),r=PO[b].reduce((s,x)=>s+x[1],0)/T*Q;out.length=0;while(out.length<N){const z=[];for(let t=-Math.log(1-Math.random())/r;t<=H;t-=Math.log(1-Math.random())/r)z.push(t);out.push(z)}}
    return out};
  // ocultos: ficam no historico (e no desconto acima), mas nao aparecem no site
  const lista=bs.filter(b=>!(S.ocultos||[]).includes(b));
  const prox=b=>{const o=[];for(let x=d0(NOW)+HORA[b]*36e5;o.length<4;x+=DIA)if(x>NOW&&FIX[b].includes(new Date(x).getUTCDate()))o.push(x);return o};
  const acerto=b=>{let h=0,t=0;for(const w of AS)for(let x=d0(AB[w])+DIA;x<d0(Math.min(FE[w]??RT,RT));x+=DIA)if(FIX[b].includes(new Date(x).getUTCDate())){t++;if((G.get(K(b,w))||[]).some(y=>d0(y)===x))h++}return t?h/t:.5};
  const fixo=(b,hs)=>{const p=acerto(b),x=prox(b);return hs.map(h=>1-(1-p)**x.filter(y=>days(NOW,y)<=h).length)},frac=(f,hs)=>hs.map(h=>f.filter(x=>x<=h).length/f.length);
  const visto=t=>t==null?null:iso(t).replace('T12:00','T00:00'),r1=x=>Math.round(x*10)/10,D=d0(NOW),pr=[],mu=[];
  for(const b of lista){const e=G.get(K(b,W0))||[],oth=AS.filter(w=>w!==W0&&G.has(K(b,w))),iv=PO[b].filter(x=>x[1]).map(x=>x[0]).sort((a,b)=>a-b);
    const r={b,n:e.length,u:visto(e.at(-1)),m:iv.length?r1(quant(iv,.5)):null,c:[null,null,null,null,null],j:[null,null,null],e:null,o:oth.join(', '),f:'Sem dados',d:null};
    if(FIX[b]){const p=acerto(b),x=prox(b);Object.assign(r,{c:fixo(b,HS),j:[0,0,0].map(()=>iso(x[0])),f:'Data fixa',p,x:x.slice(0,2).map(iso),e:r1(p*x.filter(y=>days(NOW,y)<=30).length),d:Array.from({length:31},(_,i)=>x.some(y=>d0(y)===D+i*DIA)?p:0)})}
    else if(DI[b]){const s=sim(b,W0,e.at(-1)??OPEN,90,4000),f=s.map(z=>z[0]??999),g=[...f].sort((a,b)=>a-b),off=days(D,NOW),hit=Array(31).fill(0);
      for(const z of s)for(const i of new Set(z.map(t=>Math.floor(t+off))))if(i<31)hit[i]++;
      Object.assign(r,{c:frac(f,HS),j:[.25,.5,.75].map(q=>{const k=quant(g,q);return k<90?iso(NOW+k*DIA):null}),e:r1(mean(s.map(z=>z.filter(t=>t<=30).length))),d:hit.map(h=>h/s.length),f:iv.length>=100&&(e.length||oth.length>=2)?'Média':'Baixa'})}
    pr.push(r)}
  const cond=(z,d,hs)=>{const k=15,risk=z.reduce((s,x)=>s+(x[0]>d?x[2]:0),0),T=z.reduce((s,x)=>s+x[2]*x[0],0),E=z.reduce((s,x)=>s+x[2]*x[1],0);
    return [hs.map(h=>{let s=1;for(const t of new Set(z.filter(x=>x[1]&&x[0]>d&&x[0]<=d+h).map(x=>x[0]))){let a=0,n=0;for(const x of z){if(x[0]>=t)n+=x[2];if(x[1]&&x[0]===t)a+=x[2]}s*=1-a/n}return (risk*(1-s)+k*(1-Math.exp(-E/T*h)))/(risk+k)}),risk]};
  const ini={},tempo={};for(const w of vivos){ini[w]=AB[w]??Math.min(...[...G].filter(([k])=>dois(k)[1]===w).map(x=>x[1][0]));tempo[w]=days(ini[w],NOW)-gaps(w).filter(g=>g[1]>ini[w]).reduce((s,g)=>s+days(Math.max(g[0],ini[w]),g[1]),0)}
  const PB=Object.fromEntries(pr.map(r=>[r.b,r])),OC=CL.flatMap(w=>(IV.get(K('Ocyakao',w))||[]).filter(x=>x[1]).map(x=>Math.round(x[0]/15))),HO=OC.length/Math.max(OC.reduce((a,b)=>a+b,0),1),H3=[1,3,7];
  for(const w of vivos)for(const b of lista){const k=K(b,w),e=G.get(k)||[],t=TOT.get(k),ap=aprox.get(k)||[];if(!e.length&&!t)continue;
    const u=e.length?e.at(-1):ap.length?Math.max(...ap):null,old=!AS.includes(w);let c=[null,null,null],f='Sem dados';
    if(FIX[b]){f='Data fixa';c=old?H3.map(h=>prox(b).some(x=>days(NOW,x)<=h)?.9:0):fixo(b,H3)}
    else if(w===W0){c=PB[b].c.slice(0,3);f=PB[b].f}
    else if(DI[b]&&!old&&u){c=frac(sim(b,w,u,8,2500).map(z=>z[0]??999),H3);f=PO[b].reduce((s,x)=>s+x[1],0)>=100?'Média':'Baixa'}
    else if(b==='Ocyakao'&&u){let x=u;while(x<=NOW)x+=15*DIA;c=H3.map(h=>days(NOW,x)<=h?HO:0);f='Data fixa'}
    else if(DI[b]&&u){const z=CL.flatMap(q=>(IV.get(K(b,q))||[]).map(x=>[x[0],x[1],q===w?3:1])),[y,risk]=cond(z,Math.max(days(u,NOW),0),H3),own=(IV.get(k)||[]).reduce((s,x)=>s+x[1],0),ne=z.reduce((s,x)=>s+x[1],0);c=y;f=ne<30||risk<10?'Baixa':own>=15&&risk>=30?'Alta':'Média'}
    mu.push({b,w,t:t??null,n:e.length,q:e.length>1&&old?r1(tempo[w]/e.length):null,u:visto(u),c,f})}
  if(pr.length<50||mu.length<350||[...pr,...mu].some(r=>r.c.some(x=>x!=null&&!(x>=0&&x<=1))))throw Error('resultado incompleto');
  return {P:pr,M:mu,META:{ts:iso(NOW),rt:iso(RT),otb:iso(OTB),cob:OTBW.has(W0)?lista.filter(b=>cob.has(b)).length:0,w:W0,otbw:vivos.filter(w=>OTBW.has(w)),q:Q,ini:Object.fromEntries(vivos.map(w=>[w,iso(ini[w]).slice(0,10)]))}};
}
if(typeof module!=='undefined')module.exports={calcular};
else onmessage=e=>{try{postMessage(calcular(e.data.S,e.data.otb,P(e.data.agora)))}catch(x){postMessage({erro:String(x)})}};
