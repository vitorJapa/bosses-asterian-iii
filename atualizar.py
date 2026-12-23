"""Atualiza os dados do site "Bosses do Dimensian".
uso: python atualizar.py [novos.json]
novos.json (opcional, coletado na pagina do rubinottools): {"hora":"AAAA-MM-DDTHH:MM","min":"...","ev":["data|mundo|boss",...]}
Todos os horarios sao de Brasilia (a fonte os marca como UTC, mas grava a hora de Sao Paulo).
Saida: site/projecao.json, site/mundos.json, site/meta.json e o historico em site/eventos.json.
A pagina refaz este mesmo calculo em site/calculo.js: mude os dois juntos e aumente o ?v= do calculo.js no index.html (cache)."""
import json,sys,re,os,math,collections,datetime as D,urllib.request
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
rng=np.random.default_rng(); T0=D.datetime(2026,1,1)
days=lambda a,b:(b-a).total_seconds()/86400
FIX={'Feroxa':(13,),"Gaz'haragoth":(1,15)}; HORA={'Feroxa':17,"Gaz'haragoth":20}
norm=lambda s:re.sub('[^a-z]','',s.lower().replace('weakened ',''))
S=json.load(open('site/eventos.json',encoding='utf8')); P=lambda x:D.datetime.fromisoformat(x[:16])
# mundos: principal (o da pagina inicial), instancia (mundos do mesmo tipo dele), abertura e fechamento
MU=S['mundos']; W0=MU['principal']; A=MU['instancia']; AB={w:P(x) for w,x in MU['abertura'].items()}; FE={w:P(x) for w,x in MU['fechamento'].items()}; OPEN=AB[W0]
EV=S['ev']; RT=P(S['rt_ate'])   # EV[boss][mundo]=[minutos desde T0]
novos=0
if len(sys.argv)>1:
    n=json.load(open(sys.argv[1],encoding='utf8')); h=P(n['hora'])
    agora=D.datetime.now(D.timezone(D.timedelta(hours=-3))).replace(tzinfo=None)
    assert abs(days(h,agora))<.25,'hora da coleta nao confere com o relogio'
    assert isinstance(n['ev'],list) and n.get('min'),'coleta vazia'
    if P(n['min'])>RT: S['lacunas'].append([S['rt_ate'],n['min'][:16]])
    for x in n['ev']:
        t,w,b=x.split('|'); assert re.fullmatch(r"[A-Za-z .'\-]{2,40}",b) and re.fullmatch(r'[A-Za-z ]{3,20}',w),x
        assert P(t)<=h+D.timedelta(hours=1),x
        m=round((P(t)-T0).total_seconds()/60); L=EV.setdefault(b,{}).setdefault(w,[])
        if all(abs(m-y)>2 for y in L): L.append(m); L.sort(); novos+=1
    RT=h; S['rt_ate']=h.isoformat()[:16]
otb=None
try:
    otb=json.loads(urllib.request.urlopen(urllib.request.Request('https://otbosstracker.com/data/bosses.json',headers={'User-Agent':'boss-dashboard/1.0'}),timeout=40).read())
    S['otb_ate']=D.datetime.strptime(otb['updated'],'%d/%m/%Y %H:%M').isoformat()[:16]
except Exception as e: print('otbosstracker indisponivel:',e)
# 'asterian' no otbosstracker era o Asterian I e pode virar o Asterian novo: antes da abertura vale o antigo
rom={'asterian':'Asterian I','asterian-ii':'Asterian II','asterian-iii':'Asterian III','asterian-iv':'Asterian IV','asterian-v':'Asterian V'}
nm={norm(b):b for b in EV}; TOT={}; aprox={}
for w,x in (otb['worlds'] if otb else {}).items():
    W=rom.get(w,w.capitalize())
    for b in x['bosses']+x['demonLords']:
        k=nm.get(norm(b['boss']),b['boss']); TOT[k,W]=b['total_mortes']; aprox[k,W]=[D.datetime.strptime(q['date'],'%d/%m/%Y')+D.timedelta(hours=12) for q in b['last_kills']]
        if w=='asterian': aprox[k,'Asterian']=[t for t in aprox[k,W] if t.date()>AB['Asterian'].date()]
OTBW={rom.get(w,w.capitalize()) for w in otb['worlds']} if otb else set()   # mundos que ele cobre
OTB=P(S['otb_ate']) if otb else RT
NOW=max(RT,OTB); cob={b for b,_ in aprox}       # cob: bosses que o otbosstracker cobre
G={}
for b,ws in EV.items():
    for w,L in ws.items():
        e=[]
        for m in L:
            t=T0+D.timedelta(minutes=m)
            if not e or (t-e[-1]).total_seconds()>=20*3600: e.append(t)
        G[b,w]=e
for (b,w),L in aprox.items():                     # so datas depois da ultima coleta completa
    for t in sorted(L):
        if w in FE and t>=FE[w] or w in AB and t.date()<AB[w].date(): continue
        if t.date()>=RT.date() and t.date()<=NOW.date() and all(abs(days(t,x))>1 for x in G.get((b,w),[])): G.setdefault((b,w),[]).append(min(t,NOW)); G[b,w].sort()
asof=lambda b,w:min(max(OTB,RT) if b in cob and w in OTBW else RT,FE.get(w,NOW))
bs=sorted({b for b,_ in G}|{b for b,w in TOT if TOT[b,w]}); ws=sorted({w for _,w in G}|set(AB)); VIVOS=[w for w in ws if w not in FE]
gaps=lambda w:[(P(a),P(z)) for a,z in S['lacunas']]+([(P(a),P(z)) for a,z in S['lacunas_bellum']] if w=='Bellum' else [])
def ivs(b,w):
    out=[];ev=G[b,w];end=asof(b,w)
    for i,x in enumerate(ev):
        nx=ev[i+1] if i+1<len(ev) else None; lim=nx or end; c=[g[0] for g in gaps(w) if x<g[0]<lim]
        out.append((days(x,min(c)),0) if c else (days(x,nx),1) if nx else (max(days(x,end),0),0))
    return out
IV={k:ivs(*k) for k in G}; CL=[w for w in ws if w not in A]
pool=lambda b:[z for w in CL if (b,w) in IV for z in IV[b,w]]
def km(iv):
    T=np.array([t for t,_ in iv]);E=np.array([e for _,e in iv]);s=1;v=[];p=[]
    for t in np.unique(T[E==1]):
        n=(T>=t).sum();k=((T==t)&(E==1)).sum();v.append(t);p.append(s*k/n);s*=1-k/n
    p=np.array(p); return np.array(v),p/p.sum()
PO={b:pool(b) for b in bs}; DI={b:km(PO[b]) for b in bs if sum(e for _,e in PO[b])>=3}
def ren(dist,H,N):
    v,p=dist; m=int(min(500,H/max(v@p*.5,.8)+6)); return np.cumsum(rng.choice(v,(N,m),p=p)*rng.uniform(.97,1.03,(N,m)),axis=1)
def sim(b,w,ev0,H,N):
    """tempos futuros (dias a partir de NOW), dado que nada foi registrado no mundo w entre ev0 e asof(b,w)"""
    el=max(days(ev0,asof(b,w)),0); sh=days(ev0,NOW); out=[];tot=0
    while len(out)<N and tot<40*N:
        x=ren(DI[b],sh+H,N); x=np.where(rng.random(x.shape)<Q,x,np.inf); tot+=N
        out+=[np.sort(z[(z>sh)&(z<=sh+H)]-sh) for z in x[x.min(axis=1)>el]]
    if len(out)<200:
        T=sum(t for t,_ in PO[b]); r=sum(e for _,e in PO[b])/T*Q; out=[np.cumsum(rng.exponential(1/r,60)) for _ in range(N)]; out=[z[z<=H] for z in out]
    return out[:N]
# desconto de servidor novo: mortes registradas / esperadas nos mundos de instancia, ultimos 30 dias
esp=ob=0.; JAN={}
for w in A: JAN.setdefault((AB[w],min(FE.get(w,RT),RT)),[]).append(w)
for b in DI:
    if b in FIX: continue
    for (o,f),gr in JAN.items():
        d0=days(o,f); lo=max(0,days(o,RT)-30)
        if d0<=lo: continue
        x=ren(DI[b],d0,1000); esp+=len(gr)*((x>lo)&(x<=d0)).sum(axis=1).mean(); ob+=sum(lo<days(o,t)<=d0 for w in gr for t in G.get((b,w),[]))
Q=float(np.clip(ob/esp,.4,.95))
# ocultos: ficam no historico (e no desconto acima), mas nao aparecem no site
bs=[b for b in bs if b not in S.get('ocultos',[])]
def prox(b):
    x=NOW.replace(hour=HORA[b],minute=0);o=[]
    while len(o)<4:
        if x>NOW and x.day in FIX[b]: o.append(x)
        x+=D.timedelta(days=1)
    return o
def acerto(b):
    h=t=0
    for w in A:
        x=AB[w]+D.timedelta(days=1)
        while x.date()<min(FE.get(w,RT),RT).date():
            if x.day in FIX[b]: t+=1; h+=any(y.date()==x.date() for y in G.get((b,w),[]))
            x+=D.timedelta(days=1)
    return h/t if t else .5
iso=lambda x:x.isoformat()[:16] if x else None; r5=lambda x:round(float(x),5)
def fixo(b,hs): p=acerto(b); return [r5(1-math.prod(1-p for x in prox(b) if days(NOW,x)<=h)) for h in hs]
DIA0=NOW.replace(hour=0,minute=0); pr=[]; mu=[]; HS=(1,3,7,14,30)
for b in bs:
    e=G.get((b,W0),[]); oth=[w for w in A if w!=W0 and (b,w) in G]; iv=[t for t,k in PO[b] if k]
    r=dict(b=b,n=len(e),u=iso(e[-1]).replace('T12:00','T00:00') if e else None,m=round(float(np.median(iv)),1) if iv else None,c=[None]*5,j=[None]*3,e=None,o=', '.join(oth),f='Sem dados',d=None)
    if b in FIX:
        p=acerto(b);x=prox(b);r.update(c=fixo(b,HS),j=[iso(x[0])]*3,f='Data fixa',p=r5(p),x=[iso(y) for y in x[:2]],e=round(sum(p for y in x if days(NOW,y)<=30),1),d=[r5(p) if any(y.date()==(DIA0+D.timedelta(days=i)).date() for y in x) else 0 for i in range(31)])
    elif b in DI:
        s=sim(b,W0,e[-1] if e else OPEN,90,4000); f=np.array([z[0] if len(z) else 999 for z in s]); off=days(DIA0,NOW)
        q=[float(np.quantile(f,k)) for k in (.25,.5,.75)]; hit=np.zeros(31)
        for z in s:
            for i in {int(t) for t in z+off if t<31}: hit[i]+=1
        r.update(c=[r5((f<=h).mean()) for h in HS],j=[iso(NOW+D.timedelta(days=k)) if k<90 else None for k in q],e=round(float(np.mean([(z<=30).sum() for z in s])),1),d=[r5(k/len(s)) for k in hit],
                 f='Média' if len(iv)>=100 and (e or len(oth)>=2) else 'Baixa')
    pr.append(r)
def cond(z,d,h,k=15):
    risk=sum(w for t,_,w in z if t>d); T=sum(w*t for t,_,w in z); base=1-math.exp(-sum(w*e for _,e,w in z)/T*h); s=1.
    for t in sorted({t for t,e,_ in z if e and d<t<=d+h}): s*=1-sum(w for x,e,w in z if e and x==t)/sum(w for x,_,w in z if x>=t)
    return (risk*(1-s)+k*base)/(risk+k),risk
def obs(w):
    ini=AB.get(w) or min(G[k][0] for k in G if k[1]==w); return ini,days(ini,NOW)-sum(days(max(a,ini),z) for a,z in gaps(w) if z>ini)
OB={w:obs(w) for w in VIVOS}; PB={r['b']:r for r in pr}
OC=[round(t/15) for w in CL for t,e in IV.get(('Ocyakao',w),[]) if e]; HO=len(OC)/max(sum(OC),1)
for w in VIVOS:
    for b in bs:
        e=G.get((b,w),[]); t=TOT.get((b,w)); ap=aprox.get((b,w),[])
        if not e and not t: continue
        u=e[-1] if e else max(ap) if ap else None; c=[None]*3; f='Sem dados'
        if b in FIX:
            c=fixo(b,HS[:3]); f='Data fixa'
            if w not in A:
                p=.9 ; c=[r5(p) if any(days(NOW,x)<=h for x in prox(b)) else 0 for h in HS[:3]]
        elif w==W0: c=PB[b]['c'][:3]; f=PB[b]['f']
        elif b in DI and w in A and u:
            z=np.array([x[0] if len(x) else 999 for x in sim(b,w,u,8,2500)]); c=[r5((z<=h).mean()) for h in HS[:3]]; f='Média' if sum(k for _,k in PO[b])>=100 else 'Baixa'
        elif b=='Ocyakao' and u:
            x=u
            while x<=NOW: x+=D.timedelta(days=15)
            c=[r5(HO) if days(NOW,x)<=h else 0 for h in HS[:3]]; f='Data fixa'
        elif b in DI and u:
            z=[(a,k,3 if q==w else 1) for q in CL if (b,q) in IV for a,k in IV[b,q]]; el=max(days(u,NOW),0); y=[cond(z,el,h) for h in HS[:3]]; c=[r5(k[0]) for k in y]; own=sum(k for _,k in IV.get((b,w),[])); ne=sum(k for _,k,_ in z)
            f='Baixa' if ne<30 or y[0][1]<10 else 'Alta' if own>=15 and y[0][1]>=30 else 'Média'
        mu.append(dict(b=b,w=w,t=t,n=len(e),q=round(OB[w][1]/len(e),1) if len(e)>1 and w not in A else None,u=iso(u).replace('T12:00','T00:00') if u else None,c=c,f=f))
assert len(pr)>=50 and len(mu)>=350 and all(x is None or 0<=x<=1 for r in pr+mu for x in r['c'])
def dump(f,a): open('site/'+f,'w',encoding='utf8',newline='\n').write('[\n'+',\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in a)+'\n]\n')
dump('projecao.json',pr);dump('mundos.json',mu)
json.dump(dict(ts=iso(NOW),rt=iso(RT),q=round(Q,2),w=W0,otbw=sorted(OTBW&set(VIVOS)),ini={w:OB[w][0].date().isoformat() for w in VIVOS}),open('site/meta.json','w',encoding='utf8'),ensure_ascii=False)
json.dump(S,open('eventos.tmp','w',encoding='utf8'),ensure_ascii=False,separators=(',',':')); os.replace('eventos.tmp','site/eventos.json')
print(f'OK. Dados ate {iso(NOW)} (coleta completa ate {iso(RT)}). Mortes novas: {novos}. Desconto: {Q:.2f} ({ob:.0f}/{esp:.0f}). Bosses: {len(pr)}. Linhas: {len(mu)}.')
