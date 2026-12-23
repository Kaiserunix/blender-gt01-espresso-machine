"""Small mesh construction primitives. All input dimensions are mm."""
import bpy
import bmesh
from math import cos, sin, tau, pi
from mathutils import Matrix
from .dimensions import *

def init():
    for name in GROUPS:
        bpy.context.scene.collection.children.link(bpy.data.collections.new(name))

def collection(group, aux=''):
    c = bpy.data.collections[GROUPS[group]]
    if not aux:
        return c
    key = f'AUX_{group}_{aux}'
    if key not in bpy.data.collections:
        c.children.link(bpy.data.collections.new(key))
    return bpy.data.collections[key]

def basis(axis):
    return Vector(axis).normalized().to_track_quat('Z','Y').to_matrix()

Z = (0,0,1)
X = (1,0,0)
F = (0,-1,0)

def loop(w,d,r,n=8):
    r = min(r, w/2-.001, d/2-.001)
    return [(u*(w/2-r)+r*cos(a),v*(d/2-r)+r*sin(a))
            for k,(u,v) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)])
            for a in [(k+i/n)*pi/2 for i in range(n+1)]]

class Part:
    def __init__(self,mat):
        self.mat=mat
        self.verts=[]
        self.faces=[]
        self.slots=[]

    def ring(self,pts):
        start=len(self.verts)
        self.verts.extend(pts)
        return list(range(start,len(self.verts)))

    def face(self,idx,mat):
        self.faces.append(idx)
        self.slots.append(mat or self.mat)

    def loft(self,rows,mat=None,ends=(True,True),close=False):
        rings=[self.ring(row) for row in rows]
        if ends[0] and not close:
            self.face(rings[0][::-1],mat)
        for a,b in zip(rings,rings[1:]+rings[:int(close)]):
            for i in range(len(a)):
                self.face((a[i-1],a[i],b[i],b[i-1]),mat)
        if ends[1] and not close:
            self.face(rings[-1],mat)
        return self

    def turn(self,c,profile,axis=Z,mat=None,n=80,closed=False):
        rot=basis(axis)
        unit=[(cos(i*tau/n),sin(i*tau/n)) for i in range(n)]
        return self.loft([[Vector(c)+rot@Vector((r*x,r*y,h)) for x,y in unit]
                          for h,r in profile],mat,close=closed)

    def cyl(self,c,r,h,axis=Z,mat=None,n=64):
        return self.turn(c,[(-h/2,r),(h/2,r)],axis,mat,n)

    def plate(self,c,w,d,h,r,axis=Z,mat=None,angle=0):
        rot=basis(axis)@Matrix.Rotation(rad(angle),3,'Z')
        return self.loft([[Vector(c)+rot@Vector((x,y,z)) for x,y in loop(w,d,r)]
                         for z in ((-h/2,h/2) if h else (0,))],mat,(bool(h),True))

    def pan(self,c,w,d,h,r,bend=3,gauge=0,lip=0):
        rows=[]
        def row(inset,z):
            return [Vector(c)+Vector((x,y,z))
                    for x,y in loop(w-2*inset,d-2*inset,r-inset)]
        # Closed rolled sections for pans with welded inserts. Plain open
        # sheets retain their editable Solidify instead.
        for side in (-1,1) if gauge else (0,):
            arc=bend-side*gauge/2
            shell=[row(bend-arc*sin(j*pi/12),bend-arc*cos(j*pi/12)) for j in range(7)]
            if lip:
                shell.extend([row(side*gauge/2,h-6),row(side*gauge/2-lip,h-4)])
            shell.append(row(side*gauge/2-lip,h))
            rows.extend(shell[::-1] if side==1 else shell)
        return self.loft(rows,ends=(True,bool(gauge)))

    def tube(self,points,r,mat=None,bend=10,n=24,wall=0):
        # Round each elbow with a quadratic tangent transition.
        p=list(map(Vector,points))
        path=[p[0]]
        for a,b,c in zip(p,p[1:],p[2:]):
            x=min(bend,(a-b).length*.46,(c-b).length*.46)
            u,v=b+(a-b).normalized()*x,b+(c-b).normalized()*x
            for j in range(13):
                t=j/12
                path.append(u*(1-t)**2+b*(2*t*(1-t))+v*t*t)
        path.append(p[-1])
        normal=(path[1]-path[0]).orthogonal().normalized()
        rows=[]
        for i,center in enumerate(path):
            tangent=(path[min(len(path)-1,i+1)]-path[max(i-1,0)]).normalized()
            side=tangent.cross(normal).normalized()
            normal=side.cross(tangent)
            rows.append([normal*cos(tau*k/n)+side*sin(tau*k/n) for k in range(n)])
        outer=[[c+r*v for v in row] for c,row in zip(path,rows)]
        inner=[[c+(r-wall)*v for v in row] for c,row in zip(path,rows)]
        return self.loft(outer+(inner[::-1] if wall else []),mat,close=bool(wall))

    def make(self,g,name,bevel=0,thick=0,origin=None,aux=''):
        o=Vector(origin) if origin is not None else sum(self.verts,Vector())/len(self.verts)
        me=bpy.data.meshes.new(name+'_Form')
        me.from_pydata([mm(v-o) for v in self.verts],[],self.faces)
        # Pigments share the same vitreous substrate and BSDF. Each stroke
        # remains editable as a face-corner colour, including the steam hand.
        inks={'Red':(.49,.013,.008,1),'Jade':(.012,.225,.146,1)}
        keys=['Enamel' if k in inks else k for k in self.slots]
        mats=list(dict.fromkeys(keys))
        for key in mats:
            me.materials.append(bpy.data.materials[key])
        for face,key in zip(me.polygons,keys):
            face.material_index=mats.index(key)
        if 'Enamel' in mats:
            pigment=me.color_attributes.new(name='Vitreous ink',type='FLOAT_COLOR',domain='CORNER')
            for face,k in zip(me.polygons,self.slots):
                for i in face.loop_indices:
                    pigment.data[i].color=inks.get(k,(0,0,0,0))
        bm=bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.normal_update()
        for f in bm.faces:
            f.smooth=True
        for e in bm.edges:
            e.smooth=e.is_manifold and e.calc_face_angle(0)<rad(38)
        bm.to_mesh(me)
        bm.free()
        me.update()
        if 'Walnut' in mats:
            coords=me.attributes.new('Wood stock','FLOAT_VECTOR','POINT')
            rotation=Matrix.Identity(3)
            if name=='PF_WalnutGrip':
                rotation=Matrix.Rotation(rad(-7),3,'X')
            if name=='BrewLever':
                rotation=Matrix.Rotation(rad(90),3,'X')
            for item,v in zip(coords.data,me.vertices):
                item.vector=rotation @ v.co
        obj=bpy.data.objects.new(name,me)
        collection(g,aux).objects.link(obj)
        obj.location=mm(o)
        if 'Satin' in mats:
            obj['vertical_grain']=float(name.startswith('SideSkin_'))
        if thick:
            m=obj.modifiers.new('Formed wall','SOLIDIFY')
            m.thickness=thick*.001
            m.offset=0
            m.use_even_offset=True
        if bevel:
            edge(obj,bevel)
        if aux=='Cutters':
            obj.display_type='WIRE'
            obj.hide_select=True
            obj.hide_render=True
            obj.hide_set(True)
        return obj

def edge(o,r):
    b=o.modifiers.new('Edge break','BEVEL')
    b.width=r*.001
    b.segments=4
    b.harden_normals=True
    b.angle_limit=rad(36)
    return o

def cut(o,c):
    m=o.modifiers.new('Pierce '+c.name,'BOOLEAN')
    m.operation='DIFFERENCE'
    m.solver='EXACT'
    m.object=c
    return o

def mirror(o,y=False):
    m=o.modifiers.new('Matched pair','MIRROR')
    m.use_axis=(True,y,False)
    m.use_mirror_merge=False
    return o

def array(o,count,step):
    m=o.modifiers.new('Repeat','ARRAY')
    m.count=count
    m.use_relative_offset=False
    m.use_constant_offset=True
    m.constant_offset_displace=mm(step)
    return o
