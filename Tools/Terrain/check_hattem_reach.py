import json,math,numpy as np,sys
from scipy import ndimage
b=json.load(open('Art/Terrain/Hattem_1535/blockout.json',encoding='utf-8'))
ring=b['ring']; H=b['houses']
# --v2: huizen zoals hattem_houses.py ze bouwt (huizen_v2.json: bijgesneden rechthoek, weggelaten, omgedraaid)
V2=None
if '--v2' in sys.argv:
    V2=json.load(open('Art/Terrain/Hattem_1535/huizen_v2.json',encoding='utf-8'))['panden']
    H2=[]
    for h in H:
        f=V2[h['id'][-6:]]
        if f['drop']: continue
        x0_,x1_,y0_,y1_=f['box']; ang=h['yaw_deg']+(180 if h.get('front',1)<0 else 0); a_=math.radians(ang)
        u,v=(x0_+x1_)/2,(y0_+y1_)/2
        h=dict(h,center=[h['center'][0]+u*math.cos(a_)-v*math.sin(a_),h['center'][1]+u*math.sin(a_)+v*math.cos(a_)],
               length=x1_-x0_,width=y1_-y0_,yaw_deg=ang,front=(-1 if f.get('flip') else 1),zijdeur=f.get('zijdeur'))
        H2.append(h)
    H=H2
xs=[p[0] for p in ring]; ys=[p[1] for p in ring]
x0,x1,y0,y1=min(xs)-5,max(xs)+5,min(ys)-5,max(ys)+5
res=0.25
nx,ny=int((x1-x0)/res),int((y1-y0)/res)
gx,gy=np.meshgrid(x0+(np.arange(nx)+.5)*res, y0+(np.arange(ny)+.5)*res)
def pip(poly):
    ins=np.zeros(gx.shape,bool); n=len(poly)
    for k in range(n):
        xa,ya=poly[k]; xb,yb=poly[(k+1)%n]
        cond=((ya>gy)!=(yb>gy))
        xint=(xb-xa)*(gy-ya)/((yb-ya) if yb!=ya else 1e-9)+xa
        ins^=cond&(gx<xint)
    return ins
inside=pip(ring)
R=0.45
def rectmask(cx,cy,L,W,ang,m):
    a=math.radians(ang);c,s=math.cos(a),math.sin(a)
    u=(gx-cx)*c+(gy-cy)*s; v=-(gx-cx)*s+(gy-cy)*c
    return (abs(u)<=L/2+m)&(abs(v)<=W/2+m)
free=ndimage.binary_erosion(inside,iterations=int((0.75+R)/res))
for h in H: free&=~rectmask(*h['center'],h['length'],h['width'],h['yaw_deg'],R)
c=b['castle']; free&=~rectmask(*c['center'],*c['size'],c['yaw_deg'],R)
r=b['church']['rect']; free&=~rectmask(r[0],r[1],r[2],r[3],r[4],R)
lab,n=ndimage.label(free)
kr=[p['pos'] for p in b['props'] if 'Marktkraam' in p.get('model','')]
mx,my=sum(p[0] for p in kr)/len(kr),sum(p[1] for p in kr)/len(kr)-6
def cell(x,y): return int((y-y0)/res),int((x-x0)/res)
seed=lab[cell(mx,my)]
print("vrije delen",n,"markt-deel m2",(lab==seed).sum()*res*res)
def ue(x,y): return round((x-201330)*100),round((498760-y)*100)
def reach(px,py):
    i,j=cell(px,py); return 0<=i<ny and 0<=j<nx and lab[i,j]==seed
bad=[]
for h in H:
    cx,cy=h['center']; sides=[]
    for side in range(4):
        aa=math.radians(h['yaw_deg']+90*side); half=(h['length'] if side%2==0 else h['width'])/2
        sides.append(any(reach(cx+math.cos(aa)*(half+d),cy+math.sin(aa)*(half+d)) for d in (0.8,1.2,1.8,2.5)))
    fi=0 if h.get('front',1)>0 else 2
    zd=h.get('zijdeur'); ok_side=zd is not None and sides[3 if zd=='l' else 1]
    if not sides[fi] and not ok_side:
        bad.append((h['id'],h['facade'],h.get('roof'),h['eave'],"zijden bereikbaar:"+"".join("x" if s else "-" for s in sides),ue(cx,cy),h.get('role')))
print(len(bad),"huizen: voorgevel niet bereikbaar")
for x in bad: print(*x)
