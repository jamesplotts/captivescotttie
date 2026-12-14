# Two new spurs for Captive Scott Tie Service, between the Scott Tie Plant's south track (t1)
# and the main line. A new switch on the plant lead at N7j8 (just past the main-line switch)
# starts the ties track (south, straight on); a second switch on it starts the logs track,
# 4.5 m to its north.
import sys,json,math
sys.path.insert(0,'/home/jamesp/railroadermods/sylvatie/tools')
from track import *
P='jamesplotts/cst/'
def fwd(h): h=math.radians(h); return (math.sin(h),math.cos(h))
def right(h): h=math.radians(h); return (math.cos(h),-math.sin(h))
H=257.55               # heading of the plant tracks and the main here (WSW)
SW='N7j8'
sw=N[SW]['position']
def node(x,z,y,h): return {'position':[round(x,3),round(y,3),round(z,3)],'rotation':[0.0,round(h%360,4),0.0]}
args=dict(a.split('=') for a in sys.argv[1:])
L1=float(args.get('L1',48)); H1=float(args.get('H1',263.5))   # first leg off the lead
L2=float(args.get('L2',36))                                    # on to the logs switch
TIES=float(args.get('TIES',95)); LOGS=float(args.get('LOGS',90)); CREO=float(args.get('CREO',18)); OFF=float(args.get('OFF',4.6)); LS=float(args.get('LS',46))
f=fwd(270.9019)
# c1: end of the curve off the lead
D1=float(args.get("D1",266)); c1x,c1z=sw[0]+fwd(D1)[0]*L1, sw[2]+fwd(D1)[1]*L1
nodes={}
nodes[P+'c1']=node(c1x,c1z,float(args.get('Y1',615.4)),H1)
f2=fwd((H1+H)/2)
c2x,c2z=c1x+f2[0]*L2, c1z+f2[1]*L2
nodes[P+'sw2']=node(c2x,c2z,float(args.get('Y2',615.3)),H)                       # switch for the logs track
fe=fwd(H)
nodes[P+'ties-end']=node(c2x+fe[0]*TIES,c2z+fe[1]*TIES,float(args.get('YE',615.2)),H)
r=right(H)
lx,lz=c2x+fe[0]*LS+r[0]*OFF, c2z+fe[1]*LS+r[1]*OFF
nodes[P+'logs-1']=node(lx,lz,float(args.get('YE',615.2)),H)
nodes[P+'logs-end']=node(lx+fe[0]*LOGS,lz+fe[1]*LOGS,float(args.get('YE',615.2)),H)
nodes[P+'creosote-end']=node(lx+fe[0]*(LOGS+CREO),lz+fe[1]*(LOGS+CREO),float(args.get('YE',615.2)),H)
segs={P+'lead':{'a':SW,'b':P+'c1'}, P+'lead2':{'a':P+'c1','b':P+'sw2'},
      P+'ties':{'a':P+'sw2','b':P+'ties-end'},
      P+'logs-turn':{'a':P+'sw2','b':P+'logs-1'}, P+'logs':{'a':P+'logs-1','b':P+'logs-end'},
      P+'creosote':{'a':P+'logs-end','b':P+'creosote-end'}}
allN=dict(N); allN.update(nodes)
def radius(pts):
    r=1e9
    for i in range(1,len(pts)-1):
        a,b,c=[(p[0],p[2]) for p in pts[i-1:i+2]]
        A=math.dist(a,b);B=math.dist(b,c);C=math.dist(a,c)
        area=abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))/2
        if area>1e-9: r=min(r,A*B*C/(4*area))
    return r
def pts_of(ids): return [p for s in ids for p in bez(N[S[s]['a']],N[S[s]['b']],200)]
main=pts_of(['Sh1o','Stky014rw','Stky0cg9c','S27l']); t1=pts_of(['Sggv','S505','Sgv1']); lead=pts_of(['S80zfh6f4','Sxhw','Svh2','Sqx6'])
shed=(23714.5,-928.9)
def mind(q,ref): return min(math.dist((q[0],q[2]),(r[0],r[2])) for r in ref)
for k,s in segs.items():
    pts=bez(allN[s['a']],allN[s['b']],200)
    inner=pts[25:-25] if k.endswith('lead') or k.endswith('turn') else pts
    print(f"{k}: {length(pts):.1f} m, min radius {radius(pts):.0f} m, to main {min(mind(q,main) for q in pts[10:]):.1f}, to t1 {min(mind(q,t1) for q in pts):.1f}, to lead {min(mind(q,lead) for q in inner):.1f}, to shed {min(math.dist((q[0],q[2]),shed) for q in pts):.1f}")
lt=bez(allN[P+'logs-turn'.replace('logs-turn','sw2')] if False else allN[P+'logs-1'],allN[P+'logs-end'],100); tt=bez(allN[P+'sw2'],allN[P+'ties-end'],200)
print('logs-ties spacing', round(min(mind(q,tt) for q in lt),2), round(max(mind(q,tt) for q in lt),2))
for s in ['S80zfh6f4','Sxhw','Sgv1']: print('  existing',s,f"{radius(bez(N[S[s]['a']],N[S[s]['b']],200)):.0f} m")
json.dump({'nodes':nodes,'segments':segs},open('/tmp/claude-1000/-home-jamesp/8f5c3f77-e11c-438d-a56f-3730134aa3d0/scratchpad/cst_graph.json','w'),indent=1)
