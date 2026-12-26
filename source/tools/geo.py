import json,math,heapq,numpy as np
CFG={'tyo':dict(o=(35.6590,139.7480)),'tlv':dict(o=(32.0720,34.7665)),'ama':dict(o=(40.6270,14.5900)),'lax':dict(o=(34.0995,-118.3530))}
def proj(k):
    la0,lo0=CFG[k]['o'];kx=111320*math.cos(math.radians(la0))*1.0009;ky=110950
    return lambda la,lo:((lo-lo0)*kx,-(la-la0)*ky)
def load(k):
    return json.load(open(f'/home/claude/work/data/{k}.json'))['elements']
OK={'trunk':1,'primary':1,'secondary':1.05,'tertiary':1.15,'unclassified':1.4,'residential':1.5,'trunk_link':1.3,'primary_link':1.3,'secondary_link':1.3,'tertiary_link':1.3,'living_street':2.5}
def graph(k,els,classes=OK):
    P=proj(k);G={};pos={}
    for e in els:
        t=e.get('tags',{})
        if e['type']!='way' or t.get('highway') not in classes or (t.get('tunnel')=='yes' and k!='ama') or (t.get('layer','0') not in('0','') and k=='tyo'):continue
        w=classes[t['highway']];ns=e['nodes'];g=e['geometry']
        for i,n in enumerate(ns):pos[n]=P(g[i]['lat'],g[i]['lon'])
        for a,b in zip(ns,ns[1:]):
            d=math.dist(pos[a],pos[b]);one=t.get('oneway')=='yes'
            G.setdefault(a,[]).append((b,d*w,e['id']));G.setdefault(b,[]).append((a,d*w*(3 if one else 1),e['id']))
    return G,pos
def route(k,G,pos,wps):
    P=proj(k);out=[]
    seen=set();best=set()
    for n0 in G:
        if n0 in seen:continue
        c={n0};st=[n0]
        while st:
            for v,_,_ in G[st.pop()]:
                if v not in c:c.add(v);st.append(v)
        seen|=c
        if len(c)>len(best):best=c
    near=[min(pos,key=lambda n:math.dist(pos[n],P(*w)) if n in best else 1e9) for w in wps]
    for a,b in zip(near,near[1:]):
        D={a:0};pr={};H=[(0,a)]
        while H:
            d,u=heapq.heappop(H)
            if u==b:break
            if d>D[u]:continue
            for v,w,_ in G[u]:
                if d+w<D.get(v,1e18):D[v]=d+w;pr[v]=u;heapq.heappush(H,(d+w,v))
        p=[b]
        while p[-1]!=a:p.append(pr[p[-1]])
        out+=p[::-1][(1 if out else 0):]
    return [pos[n] for n in out]
