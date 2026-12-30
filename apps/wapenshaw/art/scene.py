# Builds the armoury and renders it. See ../README.md.
# python scene.py plate OUT.png WIDTH SAMPLES [hover=APP] [crop=x0,x1,y0,y1] [pos]
# python scene.py turn APP OUTDIR HEIGHT SAMPLES FROM TO OF
import bpy, math, sys, re, os, random
from mathutils import Vector, Euler
HERE=os.path.dirname(os.path.abspath(__file__)); T=HERE+'/tex/'
S=2.4/720
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; col=sc.collection
def link(o): col.objects.link(o); return o

# ---------- materials ----------
def nt(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; b=next(x for x in n.nodes if x.type=='BSDF_PRINCIPLED'); return m,n,b
def add(n,t,**k):
    x=n.nodes.new(t)
    for a,v in k.items(): setattr(x,a,v)
    return x
def img(n,path,noncolor,vec):
    t=add(n,'ShaderNodeTexImage',projection='BOX',projection_blend=.25); t.image=bpy.data.images.load(path,check_existing=True)
    if noncolor: t.image.colorspace_settings.name='Non-Color'
    n.links.new(vec,t.inputs['Vector']); return t
def tex(name,asset,scale,rot=(0,0,0),tint=(1,1,1),dark=1,bump=.02,rough=(0,1),metal=0,sat=1,offs=(0,0,0),disp=0,world=False,vary=0):
    m,n,b=nt(name); co=add(n,'ShaderNodeTexCoord'); mp=add(n,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; mp.inputs['Rotation'].default_value=rot; mp.inputs['Location'].default_value=offs
    src=co.outputs['Object']
    oi=add(n,'ShaderNodeObjectInfo')
    if world:
        ge=add(n,'ShaderNodeNewGeometry'); src=ge.outputs['Position']
        if vary:
            cb=add(n,'ShaderNodeCombineXYZ'); 
            for i,f in enumerate((7.3,3.1,11.7)):
                q=add(n,'ShaderNodeMath',operation='MULTIPLY'); q.inputs[1].default_value=f; n.links.new(oi.outputs['Random'],q.inputs[0]); n.links.new(q.outputs[0],cb.inputs[i])
            va=add(n,'ShaderNodeVectorMath',operation='ADD'); n.links.new(src,va.inputs[0]); n.links.new(cb.outputs[0],va.inputs[1]); src=va.outputs[0]
    n.links.new(src,mp.inputs['Vector']); v=mp.outputs['Vector']
    d=img(n,T+asset+'_Diffuse.jpg',False,v); r=img(n,T+asset+'_Rough.jpg',True,v); h=img(n,T+asset+'_Displacement.jpg',True,v)
    hs=add(n,'ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; hs.inputs['Value'].default_value=dark; n.links.new(d.outputs[0],hs.inputs['Color'])
    if vary:
        vr=add(n,'ShaderNodeMapRange'); vr.inputs[3].default_value=dark*(1-vary); vr.inputs[4].default_value=dark*(1+vary); n.links.new(oi.outputs['Random'],vr.inputs[0]); n.links.new(vr.outputs[0],hs.inputs['Value'])
    if disp:
        dp=add(n,'ShaderNodeDisplacement'); dp.inputs['Scale'].default_value=disp; dp.inputs['Midlevel'].default_value=.5; n.links.new(h.outputs[0],dp.inputs['Height']); n.links.new(dp.outputs[0],next(x for x in n.nodes if x.type=='OUTPUT_MATERIAL').inputs['Displacement']); m.displacement_method='BOTH'
    mx=add(n,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=1; n.links.new(hs.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(*tint,1)
    ao=add(n,'ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.25; ao.samples=6; n.links.new(mx.outputs[2],ao.inputs['Color']); n.links.new(ao.outputs['Color'],b.inputs['Base Color'])
    mr=add(n,'ShaderNodeMapRange'); mr.inputs[3].default_value,mr.inputs[4].default_value=rough; n.links.new(r.outputs[0],mr.inputs[0]); n.links.new(mr.outputs[0],b.inputs['Roughness'])
    bp=add(n,'ShaderNodeBump'); bp.inputs['Distance'].default_value=bump; n.links.new(h.outputs[0],bp.inputs['Height']); n.links.new(bp.outputs[0],b.inputs['Normal']); b.inputs['Metallic'].default_value=metal
    return m
def metal(name,color,rough=.32,wear=(.9,.88,.84),grime=.55,emit=None,grad=None,scr=.0009):
    m,n,b=nt(name); co=add(n,'ShaderNodeTexCoord'); v=co.outputs['Object']
    big=add(n,'ShaderNodeTexNoise'); big.inputs['Scale'].default_value=9; big.inputs['Detail'].default_value=8; n.links.new(v,big.inputs['Vector'])
    st=add(n,'ShaderNodeMapping'); st.inputs['Scale'].default_value=(40,40,420); st.inputs['Rotation'].default_value=(.0,.5,.0); n.links.new(v,st.inputs['Vector'])
    sn=add(n,'ShaderNodeTexNoise'); sn.inputs['Scale'].default_value=1; sn.inputs['Detail'].default_value=5; n.links.new(st.outputs[0],sn.inputs['Vector'])
    dn=add(n,'ShaderNodeTexNoise'); dn.inputs['Scale'].default_value=34; dn.inputs['Detail'].default_value=3; n.links.new(v,dn.inputs['Vector'])   # hammered dents
    base=add(n,'ShaderNodeMix',data_type='RGBA'); base.inputs[6].default_value=(*[c*grime for c in color],1); base.inputs[7].default_value=(*color,1); n.links.new(big.outputs[0],base.inputs[0])
    out=base.outputs[2]
    if grad:
        sep=add(n,'ShaderNodeSeparateXYZ'); n.links.new(v,sep.inputs[0]); 
        g=add(n,'ShaderNodeVectorMath',operation='DISTANCE'); n.links.new(v,g.inputs[0]); g.inputs[1].default_value=grad['c']
        nz=add(n,'ShaderNodeMath',operation='MULTIPLY_ADD'); nz.inputs[1].default_value=.06; n.links.new(big.outputs[0],nz.inputs[0]); n.links.new(g.outputs['Value'],nz.inputs[2])
        mr=add(n,'ShaderNodeMapRange'); mr.inputs[1].default_value,mr.inputs[2].default_value=grad['r']; n.links.new(nz.outputs[0],mr.inputs[0])
        cr=add(n,'ShaderNodeValToRGB'); e=cr.color_ramp.elements
        for i,(p,c) in enumerate(grad['stops']):
            x=e[i] if i<2 else e.new(p); x.position=p; x.color=(*c,1)
        n.links.new(mr.outputs[0],cr.inputs[0]); mu=add(n,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mu.inputs[0].default_value=.5; n.links.new(cr.outputs[0],mu.inputs[6]); n.links.new(big.outputs[0],mu.inputs[7]); out=mu.outputs[2]
    ao=add(n,'ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.05; ao.samples=6; n.links.new(out,ao.inputs['Color'])
    pw=add(n,'ShaderNodeMath',operation='POWER'); pw.inputs[1].default_value=1.6; n.links.new(ao.outputs['AO'],pw.inputs[0])
    dk=add(n,'ShaderNodeMix',data_type='RGBA'); dk.inputs[6].default_value=(.012,.009,.007,1); n.links.new(pw.outputs[0],dk.inputs[0]); n.links.new(out,dk.inputs[7])
    # worn edges
    bv=add(n,'ShaderNodeBevel'); bv.inputs['Radius'].default_value=.006; bv.samples=4; ge=add(n,'ShaderNodeNewGeometry')
    dt=add(n,'ShaderNodeVectorMath',operation='DOT_PRODUCT'); n.links.new(bv.outputs[0],dt.inputs[0]); n.links.new(ge.outputs['Normal'],dt.inputs[1])
    ed=add(n,'ShaderNodeMapRange'); ed.inputs[1].default_value=.995; ed.inputs[2].default_value=.9; n.links.new(dt.outputs['Value'],ed.inputs[0])
    em=add(n,'ShaderNodeMath',operation='MULTIPLY'); n.links.new(ed.outputs[0],em.inputs[0]); n.links.new(big.outputs[0],em.inputs[1])
    we=add(n,'ShaderNodeMix',data_type='RGBA'); we.inputs[7].default_value=(*wear,1); n.links.new(em.outputs[0],we.inputs[0]); n.links.new(dk.outputs[2],we.inputs[6]); n.links.new(we.outputs[2],b.inputs['Base Color'])
    rr=add(n,'ShaderNodeMapRange'); rr.inputs[1].default_value=.3; rr.inputs[2].default_value=.7; rr.inputs[3].default_value=rough+.22; rr.inputs[4].default_value=max(.08,rough-.08); n.links.new(big.outputs[0],rr.inputs[0]); n.links.new(rr.outputs[0],b.inputs['Roughness'])
    b1=add(n,'ShaderNodeBump'); b1.inputs['Distance'].default_value=scr; n.links.new(sn.outputs[0],b1.inputs['Height'])
    b2=add(n,'ShaderNodeBump'); b2.inputs['Distance'].default_value=.0035; n.links.new(dn.outputs[0],b2.inputs['Height']); n.links.new(b1.outputs[0],b2.inputs['Normal']); n.links.new(b2.outputs[0],b.inputs['Normal'])
    b.inputs['Metallic'].default_value=1
    return m
def glow(name,color,strength,edge=None):
    m,n,b=nt(name); k=.22 if HALL and name!='coal' else 1; b.inputs['Base Color'].default_value=(*[c*k for c in color],1); b.inputs['Roughness'].default_value=.12; b.inputs['Emission Color'].default_value=(*color,1)
    co=add(n,'ShaderNodeTexCoord'); nz=add(n,'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=22; nz.inputs['Detail'].default_value=6; n.links.new(co.outputs['Object'],nz.inputs['Vector'])
    mr=add(n,'ShaderNodeMapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.75; mr.inputs[3].default_value=strength*.35; mr.inputs[4].default_value=strength*1.5; n.links.new(nz.outputs[0],mr.inputs[0]); n.links.new(mr.outputs[0],b.inputs['Emission Strength'])
    b.inputs['Coat Weight'].default_value=.35; return m
R90=math.pi/2
# In the hall the fires stand close, so the weapons get darker metal and glass to keep their colour.
HALL=sys.argv[1:2]==['plate']; q=.5 if HALL else 1; dk_=lambda *c:tuple(v*q for v in c)
STEEL=metal('steel',dk_(.50,.50,.52),.27,dk_(.9,.88,.84)); IRON=metal('iron',(.10,.095,.09),.5,(.42,.38,.34)); BRASS=metal('brass',(.72,.42,.12),.28,(.95,.60,.20)); ROSE=metal('rose',dk_(.62,.26,.24),.3,dk_(1,.66,.6)); COPPER=metal('copper',(.56,.27,.15),.3,(.95,.6,.4))
WOOD=tex('shaft','rough_wood',2.2,(0,0,0),(.75,.55,.42),.75,.004,(.45,.9)); LEATHER=tex('leather','brown_leather',5,(0,0,0),(.6,.42,.34),.6,.003,(.4,.8))

# ---------- shapes from the SVG drawings ----------
def path(d,n=14):
    tk=re.findall(r'[A-Za-z]|-?\d*\.?\d+',d); i=0; x=y=0; subs=[]; cur=[]; c=''
    def num():
        nonlocal i; v=float(tk[i]); i+=1; return v
    while i<len(tk):
        if tk[i].isalpha(): c=tk[i]; i+=1
        rel=c.islower(); C=c.upper(); ox,oy=(x,y) if rel else (0,0)
        if C=='Z': subs.append(cur); x,y=cur[0]; cur=[]; continue
        if C=='M':
            if cur: subs.append(cur)
            x,y=ox+num(),oy+num(); cur=[(x,y)]; c='l' if rel else 'L'
        elif C=='L': x,y=ox+num(),oy+num(); cur.append((x,y))
        elif C=='H': x=ox+num(); cur.append((x,y))
        elif C=='V': y=oy+num(); cur.append((x,y))
        elif C=='C':
            p=[(ox+num(),oy+num()) for _ in range(3)]; q=[(x,y)]+p
            for k in range(1,n+1):
                t=k/n; w=[(1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3]; cur.append(tuple(sum(w[j]*q[j][a] for j in range(4)) for a in(0,1)))
            x,y=p[2]
        elif C=='A':
            r=num(); num(); num(); lg=num(); sw=num(); X,Y=ox+num(),oy+num()
            dx,dy=(X-x)/2,(Y-y)/2; q=math.hypot(dx,dy); r=max(r,q); h=math.sqrt(max(0,r*r-q*q))/q if q else 0; sg=1 if lg!=sw else -1
            cx,cy=x+dx-sg*h*dy*1,y+dy+sg*h*dx*1; a0=math.atan2(y-cy,x-cx); a1=math.atan2(Y-cy,X-cx); da=a1-a0
            if sw and da<0: da+=2*math.pi
            if not sw and da>0: da-=2*math.pi
            for k in range(1,n+1): cur.append((cx+r*math.cos(a0+da*k/n),cy+r*math.sin(a0+da*k/n)))
            x,y=X,Y
    if cur: subs.append(cur)
    return subs
def plate(P,d,mat,thick,bevel,res=0,y=0,tr=None):
    """Extrude a drawn shape. thick = half depth in drawing px, bevel = width of the ground edge in px."""
    subs=path(d) if isinstance(d,str) else d
    cu=bpy.data.curves.new('s','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'
    for s in subs:
        if tr: s=[tr(*p) for p in s]
        if math.dist(s[0],s[-1])<1e-6: s=s[:-1]
        sp=cu.splines.new('POLY'); sp.points.add(len(s)-1); sp.use_cyclic_u=True
        for p,(a,b) in zip(sp.points,s): p.co=(a-120,720-b,0,1)
    cu.bevel_depth=bevel; cu.offset=-bevel; cu.bevel_resolution=res
    # after scaling depth: bevel*k + ext*k = thick
    k=thick/(bevel*1.12) if bevel else 1; cu.extrude=bevel*.12 if bevel else thick
    o=bpy.data.objects.new('s',cu); link(o); o.parent=P; o.rotation_euler=(R90,0,0); o.scale=(S,S,S*k); o.location=(0,y*S,0); 
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); M=o.matrix_basis.copy(); bpy.data.objects.remove(o); me.transform(M); me.materials.clear(); me.materials.append(mat)
    q=bpy.data.objects.new('p',me); q.parent=P; return link(q)
def fixn(me):
    import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free()
def mesh(P,vs,fs,mat,smooth=False):
    me=bpy.data.meshes.new('m'); me.from_pydata(vs,[],fs); me.validate(); fixn(me); me.materials.append(mat); o=bpy.data.objects.new('m',me); o.parent=P
    if smooth: me.shade_smooth()
    return link(o)
def lathe(P,prof,mat,x=0,y=0,seg=40,smooth=True,sq=False):
    """prof: [(radius_px, y_px)] top to bottom, turned round the shaft."""
    vs=[];fs=[]
    for r,h in prof:
        for i in range(seg): a=2*math.pi*i/seg; vs.append(((x+r*math.cos(a))*S,(y+r*math.sin(a))*S,(720-h)*S))
    for j in range(len(prof)-1):
        for i in range(seg): a=j*seg+i; b=j*seg+(i+1)%seg; fs.append((a,b,b+seg,a+seg))
    fs+= [tuple(range(seg))[::-1],tuple(range((len(prof)-1)*seg,len(prof)*seg))]
    o=mesh(P,vs,fs,mat); 
    if smooth:
        o.data.shade_auto_smooth(angle=.7) if hasattr(o.data,'shade_auto_smooth') else o.data.shade_smooth()
    return o
def diamond(P,pts,mat,t):
    """Blade with a ridge: pts = [(y, half_width)], t = half depth at the ridge."""
    vs=[];fs=[]; W=max(w for _,w in pts)
    for h,w in pts:
        z=(720-h)*S; d=t*(.25+.75*w/W) if w else .3; vs+=[(-w*S,0,z),(0,-d*S,z),(w*S,0,z),(0,d*S,z)]
    for j in range(len(pts)-1):
        for i in range(4): a=4*j+i; b=4*j+(i+1)%4; fs.append((a,b,b+4,a+4))
    fs.append((3,2,1,0)); k=4*(len(pts)-1); fs.append((k,k+1,k+2,k+3)); return mesh(P,vs,fs,mat)
def shaft(P,top,grip=(430,560)):
    lathe(P,[(8.5,top),(8.5,712)],WOOD)
    lathe(P,[(9,690),(12,694),(12,712),(7,720)],IRON)
    n=int((grip[1]-grip[0])/9); pr=[]
    for i in range(n): y=grip[0]+i*9; pr+=[(9.2,y),(11,y+2.5),(11,y+6.5),(9.2,y+9)]
    lathe(P,pr,LEATHER)
    for y in(grip[0]-6,grip[1]+2): lathe(P,[(9,y),(12.5,y+1.5),(12.5,y+6),(9,y+8)],BRASS)
def braid(P,y0,y1,r,mat):
    """Two cords plaited round the socket."""
    for ph in range(4):
        for sgn in(1,-1):
            cu=bpy.data.curves.new('b','CURVE'); cu.dimensions='3D'; cu.bevel_depth=1.7*S; cu.bevel_resolution=2; sp=cu.splines.new('POLY'); n=40; sp.points.add(n)
            for i,p in enumerate(sp.points):
                t=i/n; a=ph*R90+sgn*t*math.pi*2; rr=r+1.1*math.sin(t*math.pi*8+ph*math.pi+(0 if sgn>0 else math.pi)); p.co=(rr*math.cos(a)*S,rr*math.sin(a)*S,(720-(y0+(y1-y0)*t))*S,1)
            cu.materials.append(mat); o=bpy.data.objects.new('b',cu); o.parent=P; link(o)

def spear(P):
    sun=glow('sun',(1,.21,.0),.75); shaft(P,300)
    diamond(P,[(-14,0),(18,12),(52,23),(74,25),(96,17),(110,11)],STEEL,8)
    plate(P,'M92 82L70 104 86 112H154L170 104 148 82 132 100H108z',STEEL,7,4,2)
    f=lambda a,b:(36+7*a,96+7*b)
    plate(P,'M5 1h14a4 4 0 0 1 4 4v14a4 4 0 0 1-4 4H5a4 4 0 0 1-4-4V5a4 4 0 0 1 4-4zM5 3.5A1.5 1.5 0 0 0 3.5 5v9.5h17V5A1.5 1.5 0 0 0 19 3.5z',STEEL,11,5,1,tr=f)
    plate(P,'M4 2.1h16l-.5 .55h-15z',BRASS,12.4,1,1,tr=f)
    plate(P,'M6 14.7a6 6 0 0 1 12 0z',sun,6,6,4,tr=f)
    for x0,x1,y in((6.5,17.5,17),(8.5,15.5,19.3)): plate(P,f'M{x0} {y}h{x1-x0}v.95h{x0-x1}z',sun,12.6,1.5,2,tr=f)
    lathe(P,[(18,254),(19,258),(19,264),(14,270),(12.5,312),(15,315),(15,322),(9,326)],STEEL); braid(P,272,310,13.4,BRASS)
def halberd(P):
    heart=glow('heart',(.85,.0,.035),.42); shaft(P,330)
    diamond(P,[(-14,0),(16,8),(48,14),(82,15),(100,9)],STEEL,8)
    # beak
    plate(P,'M108 132C78 134 48 142 14 164L44 174 38 206C62 192 84 186 108 188z',STEEL,8,9)
    # the slip of paper: its torn edge is the cutting edge
    rn=random.Random(11); z=[(130,112),(172,104),(216,80)]; y=80; i=0
    while y<326: y+=rn.uniform(7,15); i+=1; z.append((214+9*math.sin((y-80)/250*math.pi)+(rn.uniform(8,17) if i%2 else rn.uniform(-3,3)),min(y,336)))
    z+=[(214,340),(172,312),(130,300)]
    hp=path('M170 236c-24-16-34-28-29-41 5-12 22-12 29 0 7-12 24-12 29 0 5 13-5 25-29 41z')[0]
    big=lambda x,y:(172+(x-170)*1.16,212+(y-206)*1.16)
    plate(P,[z,[big(*p) for p in hp]],STEEL,7.5,6.5)
    plate(P,[hp],heart,5,8,3,tr=lambda x,y:(172+(x-170)*1.05,212+(y-206)*1.05))
    for yy in(128,286): plate(P,f'M136 {yy}h{66 if yy<200 else 58}v3h{-66 if yy<200 else -58}z',ROSE,7.4,1,1)
    plate(P,'M103 104h34v212h-34z',ROSE,16,5,1)
    for yy in(122,166,254,298):
        for sd in(-1,1):
            o=lathe(P,[(1,0),(4,.8),(5.2,3),(5.2,5)],BRASS,seg=16); o.data.transform(__import__('mathutils').Matrix.Translation((0,0,-720*S))); o.rotation_euler=(R90 if sd<0 else -R90,0,0); o.location=(0,sd*20*S,(720-yy)*S)
    lathe(P,[(17,98),(20,101),(20,108),(15,112)],BRASS); lathe(P,[(16,312),(20,316),(20,324),(13,330),(12,352),(9,356)],ROSE)
def hammer(P):
    lens=glow('lens',(1,.36,.0),.85); shaft(P,330)
    c=(0,-.12,(720-212)*S)
    heat=metal('heat',(.5,.2,.4),.26,(1,.8,.62),grad=dict(c=c,r=(.20,.40),stops=[(0,(1,.62,.16)),(1,(.10,.07,.36)),(.2,(1,.30,.08)),(.45,(.72,.06,.22)),(.72,(.30,.05,.36))]))
    # the chip
    plate(P,'M46 142l14-14h120l14 14v140l-14 14H60l-14-14z',heat,46,9,1)
    for x in(50,181): plate(P,f'M{x} 146h9v132h-9z',IRON,48.5,3,1)
    # its pins, as spikes
    def pin(x,y,dx,dy,L=34,w=8):
        o=diamond(P,[(0,1.2),(10,w*.8),(L-6,w),(L+10,w)],BRASS,w); o.data.transform(__import__('mathutils').Matrix.Translation((0,0,-(720-L)*S))); o.rotation_euler=(0,math.atan2(dx,-dy),0); o.location=(( x-120)*S,0,(720-y)*S)
        o2=diamond(P,[(L-9,w+3.5),(L-1,w+3.5)],BRASS,w+3.5); o2.data.transform(__import__('mathutils').Matrix.Translation((0,0,-(720-L)*S))); o2.rotation_euler=o.rotation_euler; o2.location=o.location
    for yy in(168,212,256): pin(46,yy,-1,0,40,10); pin(194,yy,1,0,40,10)
    for x in(78,162): pin(x,128,0,-1,34,9)
    pin(120,128,0,-1,48,11)
    # the magnifier: ring, glass, and the shaft for a handle
    for sd in(-1,1):
        seg=64
        o=lathe(P,[(41,-5),(45,-10),(53,-10),(57,-4),(57,6),(41,6)],STEEL,seg=seg); o.data.transform(__import__('mathutils').Matrix.Translation((0,0,-720*S))); o.rotation_euler=(R90 if sd<0 else -R90,0,0); o.location=(0,sd*47*S,(720-212)*S)
        g=lathe(P,[(.5,-15),(12,-14),(24,-10.5),(35,-4),(42,3)],lens,seg=48); g.data.transform(__import__('mathutils').Matrix.Translation((0,0,-720*S))); g.rotation_euler=o.rotation_euler; g.location=o.location
    lathe(P,[(26,294),(30,298),(30,312),(18,326),(13,372),(16,375),(16,382),(9,386)],STEEL); braid(P,336,370,15.5,BRASS)
WEAPONS=dict(farpane=spear,nuprint=halberd,ocb=hammer); X=dict(farpane=-1.4,nuprint=0,ocb=1.4)
def weapon(k,loc=(0,0,0),rot=0,tilt=0):
    e=link(bpy.data.objects.new(k,None)); WEAPONS[k](e); e.location=loc; e.rotation_euler=(tilt,0,rot); return e

# ---------- lights, camera, render ----------
def light(kind,loc,energy,color,size=.1,target=None,**k):
    l=bpy.data.lights.new('l',kind); l.energy=energy; l.color=color
    if kind=='AREA': l.size=size
    elif kind!='SUN': l.shadow_soft_size=size
    for a,v in k.items(): setattr(l,a,v)
    o=link(bpy.data.objects.new('l',l)); o.location=loc
    if target is not None: o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    o.visible_camera=False; return o
def setup(w,h,samples,transparent=False):
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
    for d in p.devices: d.use=d.type=='OPTIX'
    sc.render.engine='CYCLES'; c=sc.cycles; c.device='GPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.012; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=8; c.volume_bounces=1; c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False
    sc.render.resolution_x,sc.render.resolution_y=w,h; sc.render.film_transparent=transparent; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA' if transparent else 'RGB'
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.use_persistent_data=True
    if not sc.world: sc.world=bpy.data.worlds.new('w')
    sc.world.use_nodes=True
FIRE=(1,.40,.11); COLD=(.42,.60,1)
def bg(c,s):
    b=next(x for x in sc.world.node_tree.nodes if x.type=='BACKGROUND'); b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=s
a=sys.argv[1:]
import time; t0=time.time()
if a and a[0]=='turn':
    _,k,outd,h,smp,fr,to,of=a; h=int(h); setup(int(h*.8),h,int(smp),True); bg((.05,.07,.12),.35)
    e=weapon(k); ZC=1.62 if k!='ocb' else 1.6
    cam=bpy.data.cameras.new('c'); cam.lens=85; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; co=link(bpy.data.objects.new('c',cam)); D=6.4; co.location=(0,-D,ZC+.04); co.rotation_euler=(R90+.0,0,0); sc.camera=co
    light('AREA',(-2.4,-2.0,2.2),170,(1,.55,.25),1.1,(0,0,ZC)); light('AREA',(2.6,.9,2.6),200,FIRE,.8,(0,0,ZC)); light('AREA',(1.6,-3.4,3.4),45,(.7,.8,1),1.6,(0,0,ZC)); light('AREA',(-1.8,1.8,2.8),120,COLD,.8,(0,0,ZC))
    for i in range(int(fr),int(to)):
        e.rotation_euler=(0,0,2*math.pi*i/int(of)); sc.render.filepath=os.path.abspath(outd)+f'/{k}-{i:02d}.png'; bpy.ops.render.render(write_still=True)
    print(k,'built and rendered in',round(time.time()-t0)); sys.exit()

# ---------- the hall ----------
mode,outp,W,smp=a[:4]; W=int(W); opt=dict(x.split('=') if '=' in x else (x,'1') for x in a[4:])
V0,V1=-.24,5.36; ASP=11.04/(V1-V0); H=round(W/ASP/2)*2; setup(W,H,int(smp)); bg((.10,.14,.25),.10)
WALL=tex('wall','rock_wall_08',.40,(0,0,0),(.86,.90,1),1.1,.03,(.35,.9),sat=.6,world=True,disp=.13)
STONE=tex('stone','rock_face_03',.45,(0,0,.0),(.80,.86,1),.36,.05,(.45,.95),sat=.22,world=True,vary=.28)
FLOOR=tex('floor','stone_tiles_02',.45,(0,0,0),(.8,.82,.9),.40,.03,(.12,.55),sat=.4,world=True)
BEAM=tex('beam','dark_wooden_planks',.55,(0,0,R90),(.80,.62,.50),.50,.02,(.3,.8),sat=.75,world=True,vary=.2); POST=tex('post','dark_wooden_planks',.55,(R90,0,0),(.80,.62,.50),.50,.02,(.3,.8),sat=.75,world=True,vary=.2); CARVE=tex('carve','rough_wood',2.2,(0,0,0),(.60,.40,.28),.42,.004,(.35,.8),world=True)
rnd=random.Random(5)
def box(c,s,mat,bev=.02,rot=(0,0,0),seg=2):
    x,y,z=[v/2 for v in s]; vs=[(i*x,j*y,k*z) for i in(-1,1) for j in(-1,1) for k in(-1,1)]; fs=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=mesh(None,vs,fs,mat); o.location=c; o.rotation_euler=rot
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=seg
    return o
def cyl(x,y,prof,mat,seg=36):   # prof in metres: (radius, z)
    return lathe(None,[(r/S,720-z/S) for r,z in prof],mat,x/S,y/S,seg)
# back wall: one sheet, pushed out by the stone's own height map
import numpy as np
nx,nz=1100,620; gx,gz=np.meshgrid(np.linspace(-6.2,6.2,nx),np.linspace(-.3,6.6,nz)); co_=np.stack([gx,np.zeros_like(gx),gz],-1).reshape(-1,3); q=(np.arange((nz-1)*nx).reshape(nz-1,nx)[:,:-1]).ravel(); fc=np.stack([q,q+1,q+nx+1,q+nx],-1)
me=bpy.data.meshes.new('wall'); me.vertices.add(len(co_)); me.vertices.foreach_set('co',co_.ravel()); me.loops.add(fc.size); me.loops.foreach_set('vertex_index',fc.ravel()); me.polygons.add(len(fc)); me.polygons.foreach_set('loop_start',np.arange(0,fc.size,4)); me.update(); me.materials.append(WALL); me.shade_smooth(); link(bpy.data.objects.new('wall',me))
box((0,-5,-.05),(16,12,.1),FLOOR,0)
# piers that frame the hall
for sx in(-1,1):
    z=0
    while z<6.4:
        h=rnd.uniform(.42,.56); box((sx*3.95+rnd.uniform(-.015,.015),-.32,z+h/2),(.86,.9,h-.02),STONE,.035,(0,0,rnd.uniform(-.012,.012))); z+=h
    box((sx*3.95,-.36,.16),(1.06,1.1,.34),STONE,.05); 
    box((sx*3.95,-.32,3.55),(.9,.94,.02),IRON,.004)
# plinth
PZ=.98; PY=-.92
for i in range(3): box((0,PY/2-.05,.14+i*.265),(6.7-.02*i,-PY,.255),BEAM,.03)
box((0,PY/2-.08,PZ-.075),(6.95,-PY+.12,.15),BEAM,.03)
for x in(-3.3,-2.1,-.7,.7,2.1,3.3): 
    box((x,PY-.075,.42),(.11,.05,.86),IRON,.012)
    for z in(.12,.42,.74): cyl_=lathe(None,[(1,0),(5,1.2),(7.5,4),(7.5,7)],IRON,seg=14); cyl_.data.transform(__import__('mathutils').Matrix.Translation((0,0,-720*S))); cyl_.rotation_euler=(R90,0,0); cyl_.location=(x,PY-.122,z)
# iron name plates
for x in X.values():
    box((x,PY-.085,.42),(1.22,.045,.66),IRON,.02)
    for dx in(-.55,.55):
        for dz in(-.27,.27):
            o=lathe(None,[(1,0),(4,1),(6,3.5),(6,6)],BRASS,seg=14); o.data.transform(__import__('mathutils').Matrix.Translation((0,0,-720*S))); o.rotation_euler=(R90,0,0); o.location=(x+dx,PY-.122,.42+dz)
# rack: carved posts, two rails and iron hooks
def knot(x0,x1,z,y,amp,mat,n=None,vert=False,r=.017):
    L=x1-x0; n=n or round(L/(amp*2.9))
    for ph in range(3):
        cu=bpy.data.curves.new('k','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=2; sp=cu.splines.new('POLY'); m=n*16; sp.points.add(m)
        for i,p in enumerate(sp.points):
            t=i/m; q=2*math.pi*(t*n+ph/3); u=x0+L*t; w=amp*math.sin(q); d=y-.012*math.cos(2*q)
            p.co=((z+w,d,u,1) if vert else (u,d,z+w,1))
        cu.materials.append(mat); link(bpy.data.objects.new('k',cu))
for sx in(-1,1):
    for px in(2.12,):
        box((sx*px,-.30,2.18),(.24,.24,2.5),POST,.025); knot(1.12,3.3,sx*px,-.43,.062,CARVE,vert=True)
        box((sx*px,-.30,3.47),(.32,.32,.10),IRON,.015); lathe(None,[(1,0),(16,8),(24,24),(20,40),(30,46),(30,54)],IRON,sx*px/S,-.30/S,24).location=(0,0,3.70-2.4)
        for z in(1.06,): box((sx*px,-.30,z),(.30,.30,.13),IRON,.015)
for z,hh in((2.02,.17),(2.92,.0)):
    if hh: box((0,-.30,z),(4.3,.13,hh),BEAM,.02); knot(-1.98,1.98,z,-.375,.05,CARVE,r=.013)
for x in X.values():
    for sx in(-1,1):
        cu=bpy.data.curves.new('h','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.013; cu.bevel_resolution=3; sp=cu.splines.new('NURBS'); pts=[(x+sx*.085,-.34,2.02),(x+sx*.085,-.52,2.02),(x+sx*.07,-.60,2.03),(x+sx*.03,-.62,2.05)]; sp.points.add(3); sp.use_endpoint_u=True
        for p,c in zip(sp.points,pts): p.co=(*c,1)
        cu.materials.append(IRON); link(bpy.data.objects.new('h',cu))
    cyl(x,-.50,[(.05,PZ+.09),(.075,PZ+.08),(.085,PZ+.03),(.13,PZ+.025),(.14,PZ-.01)],IRON)
for k,x in X.items(): weapon(k,(x,-.50,PZ-.42),{'farpane':-.16,'nuprint':-.10,'ocb':.24}[k]).scale=(1.24,)*3
# candles
WAX,n_,b_=nt('wax'); b_.inputs['Base Color'].default_value=(.62,.50,.34,1); b_.inputs['Roughness'].default_value=.45; b_.inputs['Subsurface Weight'].default_value=.6; b_.inputs['Subsurface Radius'].default_value=(.05,.02,.01)
FL,n_,b_=nt('flame'); b_.inputs['Base Color'].default_value=(0,0,0,1); b_.inputs['Emission Color'].default_value=(1,.36,.07,1); b_.inputs['Emission Strength'].default_value=16
def candle(x,y,z,h,r=.032):
    cyl(x,y,[(.004,z+h-.006),(r*.7,z+h-.004),(r*.95,z+h+.006),(r,z+h-.01),(r*1.03,z+h*.5),(r*1.12,z+.02),(r*1.7,z+.004),(r*1.8,z)],WAX,20)
    cyl(x,y,[(.001,z+h+.072),(.004,z+h+.055),(.0095,z+h+.028),(.008,z+h+.014),(.003,z+h+.006)],FL,14); light('POINT',(x,y-.0,z+h+.05),3.2,(1,.45,.14),.02)
CS=[(-.80,-.62,.17),(-.68,-.70,.10),(-.60,-.58,.23),(.62,-.66,.13),(.74,-.58,.21),(.83,-.70,.08),(-2.42,-.62,.20),(-2.55,-.70,.11),(2.40,-.70,.12),(2.52,-.60,.22)]
for x,y,h in CS: candle(x,y,PZ,h)
# braziers
def brazier(x,y,s=1):
    g=lambda p:[(r*s,z) for r,z in p]; ZB=1.72
    cyl(x,y,g([(.05,ZB-.2),(.20,ZB-.16),(.33,ZB),(.36,ZB+.10),(.38,ZB+.10),(.38,ZB+.14),(.33,ZB+.14),(.30,ZB+.02),(.02,ZB-.05)]),IRON)
    cyl(x,y,g([(.045,ZB-.15),(.035,1.2),(.06,1.16),(.035,1.12),(.035,.3),(.09,.24),(.03,.2)]),IRON)
    for i in range(3): t=i*2.094+.5; o=box((x+.17*math.cos(t),y+.17*math.sin(t),.13),(.045,.045,.44),IRON,.01); o.rotation_euler=Euler((math.sin(t)*.95,-math.cos(t)*-.95,0))
    for i in range(10): t=i*.628; box((x+.36*s*math.cos(t),y+.36*s*math.sin(t),ZB+.22),(.028,.028,.22),IRON,.006)
    em=glow('coal',(1,.10,.0),1.6); dk=IRON
    for i in range(46): t=rnd.uniform(0,6.28); q=.29*s*math.sqrt(rnd.random()); box((x+q*math.cos(t),y+q*math.sin(t),ZB+.10+rnd.uniform(0,.10)-q*.15),[rnd.uniform(.05,.11) for _ in range(3)],em if rnd.random()<.6 else dk,.012,[rnd.uniform(0,3) for _ in range(3)])
BX=2.95; BY=-1.05
F=float(opt.get('fire',1))
for sx in(-1,1):
    brazier(sx*BX,BY)
    light('POINT',(sx*BX,BY-.02,2.12),235*F,FIRE,.13); light('POINT',(sx*BX,BY,2.45),120*F,(1,.46,.15),.10)
# a cold shaft from a slit high up out of frame, a little fire behind us
light('AREA',(-3.4,-2.6,6.6),float(opt.get('cold',38)),COLD,.4,(.5,-.35,1.9),spread=math.radians(26))
arms=bpy.data.collections.new('arms')
for o in bpy.data.objects:
    if o.parent and o.parent.name in X: arms.objects.link(o)
for k,x in X.items():
    for loc,e,c in(((x-1.5,-2.2,5.2),24,(.62,.76,1)),((x+1.0,-3.4,3.2),4,(1,.62,.34))):
        l=light('AREA',loc,e,c,.7,(x,-.5,2.6)); l.light_linking.receiver_collection=arms
light('AREA',(1.6,-7,2.0),float(opt.get('room',38)),FIRE,1.6,(.2,0,1.9))
if 'hover' in opt: light('SPOT',(X[opt['hover']]-.5,-3.6,2.9),float(opt.get("spot",620)),(1,.66,.36),.18,(X[opt['hover']],-.5,2.25),spot_size=math.radians(26),spot_blend=.9)
# smoke in the air
m=bpy.data.materials.new('air'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); o_=add(n,'ShaderNodeOutputMaterial'); v=add(n,'ShaderNodeVolumeScatter'); v.inputs['Density'].default_value=float(opt.get('air',.008)); v.inputs['Anisotropy'].default_value=.35; v.inputs['Color'].default_value=(.9,.92,1,1); n.links.new(v.outputs[0],o_.inputs['Volume'])
box((0,-2.4,2.6),(13,4.8,5.6),m,0)
cam=bpy.data.cameras.new('c'); D=8.2; cam.sensor_fit='VERTICAL'; cam.sensor_height=24; span=V1-V0; cam.lens=24*D/span; cz=1.55; cam.shift_y=((V0+V1)/2-cz)/span
if ASP>1: cam.shift_y=((V0+V1)/2-cz)/span/ASP if cam.sensor_fit=='AUTO' else ((V0+V1)/2-cz)/span
co=link(bpy.data.objects.new('c',cam)); co.location=(0,-.5-D,cz); co.rotation_euler=(R90,0,0); sc.camera=co
if 'crop' in opt:
    r=sc.render; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=map(float,opt['crop'].split(','))
from bpy_extras.object_utils import world_to_camera_view as wv
bpy.context.view_layer.update()
if 'pos' in opt:
    for k,x in X.items(): print(k,[tuple(round(c,4) for c in wv(sc,co,Vector(p)))[:2] for p in((x,-.5,PZ),(x,-.5,PZ+2.4),(x-.61,PY-.11,.09),(x+.61,PY-.11,.75))])
    print('fire',[tuple(round(c,4) for c in wv(sc,co,Vector((sx*BX,BY,1.86))))[:2] for sx in(-1,1)])
sc.render.image_settings.color_depth='8'; sc.render.filepath=os.path.abspath(outp); bpy.ops.render.render(write_still=True); print('done',W,H,round(time.time()-t0),'s')
