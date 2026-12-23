"""Verify the evaluated file, independently of the model generator."""
import argparse
import bmesh
import bpy
import json
import numpy as np
import sys
from collections import Counter
from itertools import combinations
from math import degrees,cos,sin,tau
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[1]
GROUPS=['01_Chassis_InnerOuter','02_BrewGroup_Portafilter','03_Controls_Gauge',
        '04_WaterTank_DripTray','05_Steam_HotWater']
NAMES=[
'BasePan RubberFeet SideSkin_L SideSkin_R InnerFrame RearVentPanel FrontFascia Splashback CupWarmerDeck Boiler_Brew Boiler_Steam PumpAssembly FeedManifold Pipe_Brew Pipe_Steam Pipe_HotWater Probe_Brew Probe_Steam HeatShield',
'GroupHead BayonetCollar ShowerScreen GroupGasket PF_Body PF_Basket58 PF_SpoutUnion PF_DualSpout PF_Ferrule PF_WalnutGrip PF_EndCap',
'GaugeCase GaugeDualDial GaugeGlass Needle_Brew Needle_Steam PID_Module PID_Digits PID_Plus PID_Minus PowerToggle BrewLever SteamKnob HotWaterKnob',
'WaterTank TankHandle TankLevelScale TankCover ServiceLid LidHingePin LidDamper DripTrayBasin GrateFrame GrateSlats TrayRails DryBeanBin',
'SteamSocket SteamBall SteamTube SteamSleeve SteamTip HotWaterSpout']
BODIES=[x for line in NAMES for x in line.split()]
LIMITS={'LidPivot':('R',[(0,85),(0,0),(0,0)]),
        'TraySlide':('T',[(0,0),(0,120),(0,0)]),
        'PF_Twist':('R',[(0,0),(0,0),(0,34)]),
        'PF_Drop':('T',[(0,0),(0,0),(-60,0)]),
        'SteamBallPivot':('R',[(-16,0),(0,28),(0,0)])}
MOUNT={'LidPivot':'ServiceLid','TraySlide':'DripTrayBasin GrateFrame GrateSlats',
       'PF_Twist':'PF_Body PF_Basket58 PF_SpoutUnion CUT_SpoutPorts PF_DualSpout PF_Ferrule PF_WalnutGrip PF_EndCap',
       'PF_Drop':'PF_Twist','SteamBallPivot':'SteamBall SteamTube SteamSleeve SteamTip CUT_Jets'}
TARGET={1:[0]*6,40:[80,0,0,0,-14,25],80:[80,110,32,58,-14,25],120:[0]*6}

def require(test,reason):
    if not test:
        raise AssertionError(reason)

def obj(name):
    return bpy.context.scene.objects[name]

def evaluated(name):
    return obj(name).evaluated_get(bpy.context.evaluated_depsgraph_get())

def integrity():
    s=bpy.context.scene
    require(bpy.app.version==(4,5,18),'Blender version')
    require(s.get('assembly_revision')=='GT-01 / 03','assembly revision')
    require((s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,
             s.render.pixel_aspect_x,s.render.pixel_aspect_y)==(1920,1080,100,1,1),'camera gate')
    require(s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1,'units')
    require((s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)==(1,120,24,1),'timeline')
    require(not bpy.data.libraries,'linked library')
    missing=[]
    for lib in (bpy.data.images,bpy.data.fonts,bpy.data.movieclips,bpy.data.sounds,bpy.data.cache_files):
        for item in lib:
            path=getattr(item,'filepath','')
            if path and path!='<builtin>' and not getattr(item,'packed_file',None):
                if not path.startswith('//') or not Path(bpy.path.abspath(path)).is_file():
                    missing.append(item.name)
    require(not missing,('missing_files',missing))
    for name in BODIES:
        part=obj(name)
        require(part.type=='MESH' and not part.hide_render and not part.hide_viewport,name)
        require(len(part.data.materials)>0,name+' material')
        for m in part.data.materials:
            require(m and m.use_nodes and any(n.type=='OUTPUT_MATERIAL' and n.is_active_output
                    and n.inputs['Surface'].is_linked for n in m.node_tree.nodes),name+' nodes')
            require(all(n.type!='TEX_IMAGE' for n in m.node_tree.nodes),name+' image')
    require([(k.frame,k.camera.name) for k in sorted(s.timeline_markers,key=lambda o:o.frame)
            if k.camera]==[(1,'Camera_A'),(44,'Camera_B'),(83,'Camera_A')],'camera cuts')
    print('integrity OK missing_files=[] libraries=[]')

def editability():
    types=Counter()
    for name in BODIES:
        for m in obj(name).modifiers:
            require(m.show_viewport and m.show_render,f'{name} {m.name} inactive')
            types[m.type]+=1
            if m.type=='BOOLEAN':
                c=m.object
                require(c and c.display_type=='WIRE' and c.hide_render and c.hide_select
                    and (c.hide_get() or c.hide_viewport),name+' exposed or missing cutter')
                require(m.operation=='DIFFERENCE' and m.solver=='EXACT',name+' boolean')
            if m.type=='SOLIDIFY':
                require(m.thickness>0,name+' thickness')
            if m.type=='ARRAY':
                require(m.count>=2,name+' array')
            if m.type=='BEVEL':
                require(m.width>0,name+' bevel')
        print(name,[m.type for m in obj(name).modifiers])
    require(types.total()>=45 and set(types)>={'BEVEL','ARRAY','BOOLEAN','MIRROR','SOLIDIFY'},types)
    require([m.type for m in obj('PF_DualSpout').modifiers]==['BEVEL','MIRROR'],'spout pair')
    require([m.type for m in obj('PF_SpoutUnion').modifiers]==['BOOLEAN','BEVEL'] and
            obj('PF_SpoutUnion').modifiers[0].object==obj('CUT_SpoutPorts'),'spout ports')
    for name,(mode,limits) in LIMITS.items():
        o=obj(name)
        expected='LIMIT_ROTATION' if mode=='R' else 'LIMIT_LOCATION'
        rules=[c for c in o.constraints if c.type==expected]
        require(len(rules)==1,name+' constraint count')
        c=rules[0]
        require(c.owner_space=='LOCAL' and c.influence==1 and not c.mute,name+' local limit')
        for axis,bounds in zip('xyz',limits):
            for edge,bound in zip(('min','max'),bounds):
                require(getattr(c,'use_'+('limit' if mode=='R' else edge)+'_'+axis),name+' lock')
                val=getattr(c,edge+'_'+axis)
                require(abs((degrees(val) if mode=='R' else 1000*val)-bound)<.001,name+' range')
        require(o.animation_data and o.animation_data.action,name+' missing curves')
        require(all(obj(child).parent==o for child in MOUNT[name].split()),name+' parenting')
        print(name,c.type,c.owner_space,limits)
    print('editability OK',dict(types),types.total())

def shape(name,check=False):
    o=evaluated(name)
    bm=bmesh.new()
    try:
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        if check:
            require(len(bm.faces) and all(e.is_manifold and e.is_contiguous for e in bm.edges),name+' open or flipped')
            require(bm.calc_volume(signed=True)>1e-13,name+' volume')
        xyz=list(zip(*(v.co[:] for v in bm.verts)))
        box=tuple((min(coords)*1000,max(coords)*1000) for coords in xyz)
        return BVHTree.FromBMesh(bm),box,len(bm.faces)
    finally:
        bm.free()

def ray(tree,origin,direction):
    hit=tree.ray_cast(Vector(origin)*.001,Vector(direction))
    return None if hit[0] is None else hit[0]*1000

def surfaces(parts):
    def shot(name,origin,direction):
        return ray(parts[name][0],origin,direction)
    for x in (-121,121):
        for i in range(13):
            z=79+16*i
            for dx in (-14,0,14):
                require(shot('RearVentPanel',(x+dx,210,z),(0,-1,0)) is None,('blocked',x,z))
            require(shot('RearVentPanel',(x,210,z+7),(0,-1,0)) is not None,'missing vent web')
    require(shot('RearVentPanel',(0,210,200),(0,-1,0)) is None,'water sight')
    holes=0
    for ring in range(1,7):
        for i in range(6*ring):
            a=tau*(i+.5*(ring%2))/(ring*6)
            require(shot('ShowerScreen',(ring*4*cos(a),-30+ring*4*sin(a),190),(0,0,1)) is None,'screen')
            holes+=1
    require(shot('ShowerScreen',(0,-30,190),(0,0,1)) is not None,'screen web')
    for side in (-1,1):
        port=shot('PF_SpoutUnion',(side*5.05,-30,179),(0,0,1))
        outlet=shot('PF_DualSpout',(side*19,-30,160),(0,0,1))
        require(port is not None and port.z>185,'invalid chamber')
        require(outlet is not None and outlet.z>170,'invalid outlet')
    web=shot('PF_SpoutUnion',(0,-30,179),(0,0,1))
    require(web is not None and abs(web.z-180)<.01,'missing centre web')
    thickness={}
    for name,pt,axis,nominal in [
        ('SideSkin_L',(-159.25,90,158),0,1.5),('SideSkin_R',(159.25,90,158),0,1.5),
        ('RearVentPanel',(94,198,206),1,1.2),('Splashback',(0,32,175),1,1.5),
        ('FrontFascia',(10,-80,305),1,1.6),('WaterTank',(0,193,200),1,2.6),
        ('DripTrayBasin',(0,-50,32.6),2,1.5)]:
        direction=Vector((0,0,0))
        direction[axis]=1
        a=shot(name,Vector(pt)-direction*4,direction)
        b=shot(name,Vector(pt)+direction*4,-direction)
        require(a is not None and b is not None,name+' missing surface')
        thickness[name]=round((a-b).length,4)
        require(abs(thickness[name]-nominal)<.09,(name,thickness[name]))
    print('holes',26,holes,'wall_mm',thickness)
    return thickness

def complexity():
    bpy.context.scene.frame_set(1)
    for key,expected in zip(GROUPS,NAMES):
        c=bpy.context.scene.collection.children[key]
        require(set(c.objects.keys())==set(expected.split()),key)
        print(key,len(c.objects))
    mats={m.name for n in BODIES for m in obj(n).data.materials}
    require(len(mats)==12 and len({obj(n).data for n in BODIES})==61,'material or parts')
    parts={n:shape(n,True) for n in BODIES}
    bounds=[(min(b[i][0] for t,b,k in parts.values()),max(b[i][1] for t,b,k in parts.values())) for i in range(3)]
    dims=[round(v-u,2) for u,v in bounds]
    require(all(abs(a-b)<5 for a,b in zip(dims,(320,400,380))) and abs(bounds[2][0])<.02,dims)
    surfaces(parts)
    print('complexity OK',dims,'faces',sum(v[2] for v in parts.values()),'materials',len(mats))

def pose(frame):
    s=bpy.context.scene
    s.frame_set(frame)
    values=[]
    for n,(mode,bounds) in LIMITS.items():
        m=evaluated(n).matrix_local
        v=([degrees(k) for k in m.to_euler('XYZ')] if mode=='R' else [k*1000 for k in m.translation])
        for k,(a,b) in zip(v,bounds):
            require(a-.001<=k<=b+.001,(frame,n,v))
        if n=='SteamBallPivot':
            values.extend(v[:2])
        else:
            values.append({'LidPivot':v[0],'TraySlide':v[1],'PF_Twist':v[2],'PF_Drop':-v[2]}[n])
    if frame in TARGET:
        require(max(abs(x-y) for x,y in zip(values,TARGET[frame]))<.25,(frame,values))
        print('pose',frame,[round(x,3) for x in values])
    if values[3]>.001:
        require(abs(values[2]-32)<.01,('bayonet sequence',frame))
    require(s.camera.name==('Camera_B' if 44<=frame<=82 else 'Camera_A'),('camera',frame))
    return [round(v,5) for v in values]

INSERTS={
    ('Boiler_Brew','Probe_Brew'):('probe gland',2.7),
    ('Boiler_Steam','Probe_Steam'):('probe gland',2.7),
    ('PF_Body','PF_Ferrule'):('neck socket',3.2),
    ('SteamBall','SteamTube'):('ball bore',1.1),
}
SEATS={
    'InnerFrame':'Boiler_Brew Boiler_Steam PumpAssembly BasePan DryBeanBin WaterTank',
    'BasePan':'TrayRails',
    'FrontFascia':'GroupHead GaugeCase PID_Module PID_Plus PID_Minus SteamKnob HotWaterKnob HotWaterSpout PowerToggle BrewLever',
    'Boiler_Brew':'Pipe_Brew FeedManifold',
    'Boiler_Steam':'Pipe_Steam FeedManifold',
    'Pipe_Steam':'Pipe_HotWater',
    'PumpAssembly':'FeedManifold',
    'GroupHead':'BayonetCollar GroupGasket',
    'PF_SpoutUnion':'PF_Body PF_DualSpout',
    'PF_Ferrule':'PF_WalnutGrip',
    'PF_WalnutGrip':'PF_EndCap',
    'TankHandle':'TankCover',
    'GrateFrame':'GrateSlats',
    'SteamTube':'SteamTip',
}

def sampled_depth(source,target,shapes):
    """Deepest vertex inside the mate, in mm. Confirm sign with a second ray
    from the candidate point to reject concave nearest-edge false positives."""
    tree,box,_=shapes[target]
    part=evaluated(source)
    xyz=vertices(part)
    lo,hi=np.array(box).T*.001
    selected=xyz[((xyz>=lo)&(xyz<=hi)).all(axis=1)]
    depth=0.
    for p in selected:
        point=Vector(p)
        near,n,_,distance=tree.find_nearest(point)
        if distance<=max(depth,.000001) or (point-near).dot(n)>=0:
            continue
        direction=Vector((.751,.431,.5)).normalized()
        _,normal,_,_=tree.ray_cast(point,direction)
        if normal is not None and normal.dot(direction)>0:
            depth=distance
    return round(depth*1000,5)

def assembly_contacts(moving,shapes):
    seats={frozenset((a,b)) for a,names in SEATS.items() for b in names.split()}
    contacts=[]
    abnormal=[]
    for a,b in combinations(BODIES,2):
        if moving.get(a)!=moving.get(b) or not shapes[a][0].overlap(shapes[b][0]):
            continue
        kind,limit=INSERTS.get((a,b),('mating face',.04) if frozenset((a,b)) in seats else ('unknown',0))
        depth=max(sampled_depth(a,b,shapes),sampled_depth(b,a,shapes))
        item=dict(parts=[a,b],interface=kind,sampled_depth_mm=depth,limit_mm=limit)
        if kind=='unknown' or depth>limit:
            abnormal.append(item)
        else:
            contacts.append(item)
    print('Assembly interfaces',len(contacts),'rejected',abnormal)
    require(not abnormal,('abnormal assembly contact',abnormal))
    return contacts

def vertices(part):
    coords=np.empty((len(part.data.vertices),3),dtype=np.float32)
    part.data.vertices.foreach_get('co',coords.ravel())
    m=np.asarray(part.matrix_world,dtype=np.float32)
    return coords@m[:3,:3].T+m[:3,3]

PANEL=('FrontFascia','GaugeCase','PID_Module','PID_Digits')

def framing(scene,frame,static):
    """Measure every evaluated body on both cameras at the delivery gate."""
    cam=scene.camera
    graph=bpy.context.evaluated_depsgraph_get()
    lens=cam.calc_matrix_camera(graph,x=1920,y=1080)
    transform=np.asarray(lens @ cam.matrix_world.inverted(),dtype=np.float32)
    edges={}
    panel={}
    for n in BODIES:
        xyz=static[n] if n in static else vertices(evaluated(n))
        clip=xyz@transform[:,:3].T+transform[:,3]
        require(clip[:,3].min()>0,('behind camera',frame,n))
        uv=.5+.5*clip[:,:2]/clip[:,3:4]
        edges[n]=float(min(uv.min(),1-uv.max()))
        if n in PANEL:
            top=float(1-uv[:,1].max())
            require(top>=.06,('panel top',frame,n,round(top*1080,2)))
            panel[n]=round(top*1080,2)
        if n=='GrateSlats':
            grate_height=round(float(np.ptp(uv[:,1]))*1080,1)
        if n=='DripTrayBasin':
            lip=round(float(uv[:,1].min())*1080,1)
    closest=min(edges,key=edges.get)
    guard=.05 if cam.name=='Camera_B' else .025
    require(edges[closest]>=guard,('framing',frame,closest,edges[closest]))
    if 44<=frame<=59:
        require(grate_height>100,('grate too flat',frame,grate_height))
    return dict(camera=cam.name,margin=round(edges[closest],5),closest=closest,
                panel_top_px=panel,steam_tip=round(edges['SteamTip'],5),
                grate_height_px=grate_height,basin_bottom_px=lip)

def kinematics(write=True):
    s=bpy.context.scene
    s.frame_set(1)
    shapes={n:shape(n) for n in BODIES}
    walls=surfaces(shapes)
    moving={n:obj(n).parent.name for n in BODIES if obj(n).parent}
    pairs=[(a,b) for a,b in combinations(BODIES,2) if moving.get(a)!=moving.get(b)]
    contacts=assembly_contacts(moving,shapes)
    static={n:vertices(evaluated(n)) for n in BODIES if n not in moving}
    rows=[]
    previous=None
    minima={}
    for f in range(1,121):
        state=pose(f)
        if previous:
            for i,(t,u) in enumerate(((34,97),(59,90),(56,102),(73,89),(36,99),(36,99))):
                delta=(state[i]-previous[i])*(-1 if i==4 else 1)
                require(delta>=-.001 if f<=t else delta<=.001 if f>u else abs(delta)<.001,
                        ('non-monotone',f,i))
        previous=state
        for n in moving:
            shapes[n]=shape(n)
        conflicts=[]
        for a,b in pairs:
            ta,ba,_=shapes[a]
            tb,bb,_=shapes[b]
            if any(a1<b0 or b1<a0 for (a0,a1),(b0,b1) in zip(ba,bb)):
                continue
            if ta.overlap(tb):
                conflicts.append((a,b))
        require(not conflicts,('collision',f,conflicts))
        def low(n,axis=2):
            return shapes[n][1][axis][0]
        def high(n,axis=2):
            return shapes[n][1][axis][1]
        gaps={'spout_grate_z':low('PF_DualSpout')-high('GrateFrame'),
              'tip_grate_z':low('SteamTip')-high('GrateFrame'),
              'lid_deck_y':low('ServiceLid',1)-high('CupWarmerDeck',1),
              'basket_screen_z':low('ShowerScreen')-high('PF_Basket58'),
              'tray_splash_y':low('Splashback',1)-high('DripTrayBasin',1)}
        for k,d in gaps.items():
            minima[k]=round(min(minima.get(k,d),d),4)
            require(d>.12,(f,k,d))
        rows.append(dict(frame=f,pose=state,camera=framing(s,f,static),gap_mm={k:round(d,4) for k,d in gaps.items()},
                         collisions=conflicts))
    travel=round(rows[43]['camera']['basin_bottom_px']-rows[58]['camera']['basin_bottom_px'],1)
    detail=[r['camera'] for r in rows[43:82]]
    minima_top={n:min(c['panel_top_px'][n] for c in detail) for n in PANEL}
    for name in PANEL:
        y=[c['panel_top_px'][name] for c in detail]
        require(max(abs(np.diff(y)))<28 and max(abs(np.diff(y,2)))<9,('panel jitter',name))
    print('Camera B minimum top px',minima_top,'minimum margin',min(c['margin'] for c in detail))
    print('Projected tray motion px',travel,'minimum margin',min(r['camera']['margin'] for r in rows))
    require(travel>65,'insufficient tray presentation')
    require(all(max(abs(x-y) for x,y in zip(r['pose'],TARGET[80]))<.01
                for r in rows[82:89]),'extended hold')
    s.frame_set(1)
    print('kinematics OK frames',len(rows),'pairs per frame',len(pairs),'min axial mm',minima)
    report=dict(axes=['lid_deg','slide_mm','twist_deg','drop_mm','steam_x_deg','steam_y_deg'],
        wall_mm=walls,approved_contacts=contacts,abnormal_contacts=[],minimum_axial_gap_mm=minima,
        checked_motion_pairs=len(pairs),camera_b_minimum_top_px=minima_top,
        projected_tray_motion_px=round(travel,1),frames=rows)
    if write:
        dest=ROOT/'work/qa/v03/motion_report.json'
        dest.parent.mkdir(exist_ok=True,parents=True)
        dest.write_text(json.dumps(report,indent=2),encoding='utf8')
    return report

CHECKS={'integrity':integrity,'editability':editability,'complexity':complexity,'kinematics':kinematics}
def main(args):
    p=argparse.ArgumentParser()
    for name in CHECKS:
        p.add_argument('--check-'+name,dest=name,action='store_true')
    p.add_argument('--negative',choices=['fps','constraint','vent','stroke','framing'])
    flags=p.parse_args(args)
    if flags.negative=='fps':
        bpy.context.scene.render.fps=25
    elif flags.negative=='constraint':
        obj('PF_Drop').constraints.clear()
    elif flags.negative=='vent':
        obj('RearVentPanel').modifiers['Pierce CUT_Louvres'].show_viewport=False
    elif flags.negative=='stroke':
        obj('PF_Drop').constraints[0].min_z=-.024
    elif flags.negative=='framing':
        lens=obj('Camera_B').data
        for frame,shift in ((67,0),(68,-.12),(69,0)):
            lens.shift_y=shift
            lens.keyframe_insert(data_path='shift_y',frame=frame)
    chosen=[f for k,f in CHECKS.items() if getattr(flags,k)]
    for run in chosen or CHECKS.values():
        run()

if __name__=='__main__':
    try:
        main(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    except Exception as exc:
        print('GT FAILED',type(exc).__name__,str(exc),flush=True)
        sys.exit(1)
