"""Read-only assembly inspection. All alternate states die with this process."""
import sys
from pathlib import Path
import hashlib
import argparse
from math import pi
import bpy
import numpy as np
from mathutils import Vector,Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
from espresso import studio
from espresso.dimensions import mm,GROUPS,REVISION
from media import ROOT,PRE,VERSION,montage

QA=ROOT/'work/qa'/VERSION

VIEWS=dict(front=(0,-1,0),back=(0,1,0),left=(-1,0,0),right=(1,0,0),
           top=(0,0,1),three_quarter_back=(.72,1,.52))

def products():
    for g in GROUPS[1:]:
        yield from bpy.data.collections[g].objects

def fit(camera,direction,aspect,margin=1.12):
    # Fit the evaluated local boxes after projection to the camera basis.
    camera.data.type='ORTHO'
    camera.data.sensor_fit='HORIZONTAL'
    rot=Vector(direction).to_track_quat('Z','Y')
    if tuple(direction)==(0,0,1):
        rot=Matrix.Identity(3).to_quaternion()
    inv=rot.inverted()
    graph=bpy.context.evaluated_depsgraph_get()
    points=[]
    for part in products():
        if part.hide_render:
            continue
        obj=part.evaluated_get(graph)
        points.extend(inv@(obj.matrix_world@Vector(c)) for c in obj.bound_box)
    lo=Vector(tuple(map(min,zip(*points))))
    hi=Vector(tuple(map(max,zip(*points))))
    camera.location=rot@((lo+hi)*.5+Vector((0,0,3)))
    camera.rotation_euler=rot.to_euler()
    camera.data.ortho_scale=max(hi.x-lo.x,aspect*(hi.y-lo.y))*margin
    bpy.context.scene.camera=camera

TANK=('WaterTank','TankHandle','TankCover','TankLevelScale')
REMOVED=('SideSkin_R','RearVentPanel','HeatShield')

def cutaway():
    s=bpy.context.scene
    s.frame_set(40)
    for name in REMOVED:
        bpy.data.objects[name].hide_render=True
    def bottom():
        graph=bpy.context.evaluated_depsgraph_get()
        tank=bpy.data.objects['WaterTank'].evaluated_get(graph)
        return min((tank.matrix_world @ v.co).z for v in tank.data.vertices)
    delta=Vector((.317,.048,-bottom()))
    for key in TANK:
        bpy.data.objects[key].location+=delta
    bpy.context.view_layer.update()
    print('Tank support plane mm',round(bottom()*1000,5))
    if abs(bottom())>1e-6 or bpy.data.objects['InnerFrame'].hide_render:
        raise AssertionError('Invalid service view support')
    studio.softbox('Service area',(408,548,584),405,430,10,(1,.91,.82))
    studio.softbox('Service fill',(-167,603,204),245,425,3.2,(.84,.935,1))
    # Rake the steam-side bracket and lower motor bed through the open back.
    strip=studio.softbox('Service bracket',(-132,254,185),86,276,.82,(.90,.96,1))
    studio.aim(strip,(-132,254,185),(-88,90,162))
    return delta

def explode(delta):
    s=bpy.context.scene
    s.frame_set(1)
    for name in REMOVED:
        bpy.data.objects[name].hide_render=False
    for key in TANK:
        bpy.data.objects[key].location-=delta
    for name in ('Service area','Service fill','Service bracket'):
        bpy.data.objects[name].hide_render=True
    s.cycles.sample_clamp_direct=6
    bpy.data.objects['Hairline'].data.energy=6
    edge=bpy.data.objects['Silver edge']
    studio.aim(edge,(-1160,250,1110),(0,10,330))
    edge.data.size,edge.data.size_y,edge.data.energy=1.05,1.15,9
    edge.visible_diffuse=True
    studio.softbox('Assembly fill',(230,-850,425),860,500,15,(.9,.95,1))
    for vertex in bpy.data.objects['InnerFrame'].data.vertices:
        vertex.co.x+=.092
    # Translate assembly roots and their unparented cutters together.
    sets=[
        ((-338,0,25),'SideSkin_L'),((246,0,25),'SideSkin_R'),
        ((70,357,65),'RearVentPanel CUT_Louvres CUT_Sight'),
        ((-58,105,8),'HeatShield CUT_Inlet'),
        ((466,248,148),'WaterTank TankHandle TankCover TankLevelScale'),
        ((-184,0,129),'DryBeanBin'),
        ((0,33,258),'LidAxisBase LidDamper LidHingePin'),
        ((0,-18,162),'CupWarmerDeck'),
        ((0,-292,153),'FrontFascia CUT_Feedthroughs '+' '.join(bpy.data.collections[GROUPS[3]].objects.keys())),
        ((0,-208,47),'GroupHead'),
        ((0,-208,6),'BayonetCollar CUT_Bayonet'),
        ((0,-208,-47),'ShowerScreen CUT_Distribution GroupGasket'),
        ((0,-208,-90),'PortafilterMount'),
        ((0,-252,-91),'TrayAxisBase TrayRails'),
        ((0,0,-104),'BasePan RubberFeet'),
        ((-232,-215,13),'SteamSocketBase SteamSocket'),
        ((126,-135,-12),'HotWaterSpout'),
        ((0,-128,0),'Splashback'),((0,30,52),'Boiler_Brew Boiler_Steam Probe_Brew Probe_Steam')]
    for obj in list(products()):
        if not obj.parent:
            obj.location.z+=.112
    for obj in list(bpy.context.scene.objects):
        if not obj.parent and (obj.name.startswith('CUT_') or obj.type=='EMPTY'):
            obj.location.z+=.112
    for delta,names in sets:
        for key in names.split():
            bpy.data.objects[key].location+=mm(delta)
    bpy.context.view_layer.update()

def test_mask(cam):
    """Read the saved cutter state as-is, then check rendered holes against solid webs."""
    s=bpy.context.scene
    for part in products():
        part.hide_render=part.name!='RearVentPanel'
    for cut in [o for o in s.objects if o.name.startswith('CUT_')]:
        print(cut.name,'disabled',cut.hide_viewport,'hidden',cut.hide_get())
        if not (cut.hide_render and cut.hide_select and cut.display_type=='WIRE'
                and (cut.hide_get() or cut.hide_viewport)):
            raise AssertionError(cut.name)
    bpy.data.objects['StudioFloor'].hide_render=True
    s.render.film_transparent=True
    s.render.image_settings.color_mode='RGBA'
    s.render.resolution_x,s.render.resolution_y=1344,756
    s.cycles.samples=4
    studio.aim(cam,(0,1450,200),(0,198,200))
    cam.data.type='ORTHO'
    cam.data.ortho_scale=.672
    s.camera=cam
    path=QA/('alpha_'+Path(bpy.data.filepath).stem+'.png')
    s.render.filepath=str(path)
    if 'FINISHED' not in bpy.ops.render.render(write_still=True):
        raise RuntimeError('Mask render failed')
    im=bpy.data.images.load(str(path),check_existing=False)
    rgba=np.empty(1344*756*4,dtype=np.float32)
    im.pixels.foreach_get(rgba)
    alpha=rgba.reshape(756,1344,4)[:,:,3]
    for x in (-121,121):
        for index in range(13):
            row=378+2*(79+16*index-200)
            col=672+2*x
            if alpha[row,col]>.01 or alpha[row+14,col]<.99:
                raise AssertionError(('mask',x,index))
    if alpha[378,672]>.01:
        raise AssertionError('sight glass cutter visible')
    print('26 rendered apertures transparent, 26 webs opaque, sight opening clear')

def inspect_exposure(path):
    """Measure sRGB plate highlights in the saved view before adding labels."""
    im=bpy.data.images.load(str(path),check_existing=False)
    try:
        im.colorspace_settings.name='Non-Color'
        data=np.empty(len(im.pixels),dtype=np.float32)
        im.pixels.foreach_get(data)
        rgb=data.reshape(-1,4)[:,:3]
        white=np.min(rgb,axis=1)
        clipped=(white>=.999).mean()
        bright=(white>=.97).mean()
        print('EXPOSURE',path.stem,'white %',round(clipped*100,5),'bright %',round(bright*100,4))
        if clipped>.00025 or bright>.005:
            raise AssertionError('Clipped highlights in '+path.stem)
    finally:
        bpy.data.images.remove(im)

def render(args):
    p=argparse.ArgumentParser()
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--fast',action='store_true')
    mode.add_argument('--final',action='store_true')
    mode.add_argument('--check-cutters',action='store_true')
    mode.add_argument('--pilot',action='store_true',help='Only the service and exploded plates at 16 spp')
    p.add_argument('--pilot-dir',type=Path,default=QA.with_name(VERSION+'_pilot'))
    flags=p.parse_args(args)
    s=bpy.context.scene
    if s.get('assembly_revision')!=REVISION:
        raise RuntimeError('Use the rebuilt V3 assembly')
    s.frame_set(1)
    s.timeline_markers.clear()
    studio.gpu(s)
    s.cycles.samples=16 if flags.pilot else 256 if flags.final else 36
    s.render.image_settings.file_format='PNG'
    s.render.resolution_percentage=100
    s.render.resolution_x,s.render.resolution_y=1280,1015
    cam=studio.camera('Inspection',(0,-1200,350),(0,0,180),65)
    QA.mkdir(exist_ok=True,parents=True)
    out=flags.pilot_dir.resolve() if flags.pilot else PRE
    out.mkdir(exist_ok=True,parents=True)
    def still(path):
        s.camera=cam
        s.render.filepath=str(path)
        if 'FINISHED' not in bpy.ops.render.render(write_still=True):
            raise RuntimeError(path.name)
        # Reject a camera blocked by the cyclorama even if exposure is valid.
        image=bpy.data.images.load(str(path),check_existing=False)
        try:
            data=np.empty(len(image.pixels),dtype=np.float32)
            image.pixels.foreach_get(data)
            luminance=data.reshape(image.size[1],image.size[0],4)[:,:,1]
            if (np.abs(np.diff(luminance,axis=1))>.035).mean()<.001:
                raise AssertionError('Missing product edges in '+path.name)
        finally:
            bpy.data.images.remove(image)
    if flags.check_cutters:
        return test_mask(cam)
    sweep=bpy.data.objects['StudioFloor']
    original=sweep.matrix_world.copy()
    if not flags.pilot:
        render_exterior(s,cam,sweep,original,still)
    s.render.resolution_x,s.render.resolution_y=(1280,720) if flags.pilot else (1920,1080)
    sweep.matrix_world=Matrix.Rotation(pi,4,'Z')@original
    for key in ('Screen return','Under group','Vent return'):
        if key in bpy.data.objects:
            bpy.data.objects[key].hide_render=True
    delta=cutaway()
    fit(cam,(-.17,1,.34),16/9,1.1)
    still(out/'open_interior_cutaway.png')
    sweep.matrix_world=original
    explode(delta)
    fit(cam,(.66,-1,.53),16/9,1.12)
    still(out/'exploded_assembly.png')

def render_exterior(s,cam,sweep,original,still):
    shots=[]
    sweep.hide_render=True
    reset=studio.audit_lighting(s)
    look=s.view_settings.look
    clamp=s.cycles.sample_clamp_direct
    s.cycles.sample_clamp_direct=5
    s.view_settings.look='None'
    for key,direction in VIEWS.items():
        fit(cam,direction,1280/1015)
        path=QA/(key+'.png')
        still(path)
        inspect_exposure(path)
        shots.append((key,path))
    reset()
    s.view_settings.look=look
    s.cycles.sample_clamp_direct=clamp
    montage(shots)
    sweep.hide_render=False
    s.render.resolution_x,s.render.resolution_y=1920,1080
    cam.data.type='PERSP'
    for key,eye in [('hero_front',(-794,-1550,783)),('rear_vents',(711,1630,717))]:
        sweep.matrix_world=Matrix.Rotation(pi if eye[1]>0 else 0,4,'Z')@original
        if key=='rear_vents':
            studio.softbox('Vent return',(320,850,235),595,470,7,(.88,.95,1))
        studio.aim(cam,eye,(0,24,195))
        still(PRE/(key+'.png'))

def digest(file):
    with file.open('rb') as fp:
        return hashlib.file_digest(fp,'sha256').hexdigest()

if __name__=='__main__':
    if not bpy.app.background or not bpy.data.filepath:
        raise RuntimeError('Pass the saved assembly to a separate background Blender process')
    src=Path(bpy.data.filepath)
    original=digest(src)
    try:
        render(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    finally:
        current=digest(src)
        print('SHA256 before',original,'after',current)
        if original!=current:
            raise RuntimeError('Master file changed')
