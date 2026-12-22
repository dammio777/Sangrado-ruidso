import pickle,shapely,networkx as nx,math,json
t=pickle.load(open('segment.pkl','rb')); G=nx.Graph()
D=lambda a,b:math.hypot((a[0]-b[0])*110650,(a[1]-b[1])*110600)
ok={'motorway':1.3,'trunk':1.1,'primary':1,'secondary':.8,'tertiary':1,'residential':1.6,'unclassified':1.5,'living_street':2,'service':3}
for r in t:
    if r['subtype']!='road' or r['class'] not in ok: continue
    c=[tuple(round(v,6) for v in p[:2]) for p in shapely.from_wkb(r['geometry']).coords]
    for a,b in zip(c,c[1:]): G.add_edge(a,b,w=D(a,b)*ok[r['class']],d=D(a,b))
G=G.subgraph(max(nx.connected_components(G),key=len))
near=lambda p:min(G.nodes,key=lambda n:D(n,p))
def rt(ps):
    out=[];L=0
    for a,b in zip(ps,ps[1:]):
        q=nx.shortest_path(G,near(a),near(b),weight='w'); out+=q if not out else q[1:]
    return out,sum(D(a,b) for a,b in zip(out,out[1:]))
A=(-75.4923,6.2299); SIL=(-75.512+447/44000,6.24-878/44000); FL=(-75.5583,6.2465); ARV=(-75.5030,6.2806); HER=(-75.512+781/44000,6.24-815/44000)
R={}
for k,p in dict(medellin=[FL,(-75.5113,6.2395),SIL,A],silletero=[SIL,A],arvi_finca=[ARV,HER],finca_aero=[HER,A],arvi_aero=[ARV,A]).items():
    R[k],L=rt(p); print(k,len(R[k]),round(L/1000,2),'km')
json.dump(R,open('rutas.json','w'))
