import bpy
from math import sin,cos,pi
from .geometry import mm,Part,collection,Vector

def gpu(scene):
    scene.render.engine='CYCLES'
    prefs=bpy.context.preferences.addons['cycles'].preferences
    for backend in ('OPTIX','CUDA'):
        try:
            prefs.compute_device_type=backend
            devices=prefs.get_devices_for_type(backend)
            names=[d.name for d in devices if d.type==backend]
            if not names:
                continue
            for d in devices:
                d.use=d.type==backend
            scene.cycles.device='GPU'
            print('Cycles',backend,names)
            return backend
        except (RuntimeError,TypeError,ValueError) as exc:
            print(backend,'unavailable',str(exc))
    scene.cycles.device='CPU'
    print('Cycles CPU',[d.name for d in prefs.devices if d.type=='CPU'])
    return 'CPU'

def aim(obj,eye,target):
    obj.location=mm(eye)
    obj.rotation_euler=(mm(target)-obj.location).to_track_quat('-Z','Y').to_euler()

def camera(name,eye,target,lens):
    cam=bpy.data.cameras.new(name)
    cam.lens=lens
    cam.clip_start=.008
    cam.clip_end=40
    o=bpy.data.objects.new(name,cam)
    collection(0).objects.link(o)
    aim(o,eye,target)
    return o

def softbox(name,eye,w,h,watts,color=(1,1,1)):
    data=bpy.data.lights.new(name,'AREA')
    data.shape='RECTANGLE'
    data.size=w*.001
    data.size_y=h*.001
    data.energy=watts
    data.color=color
    o=bpy.data.objects.new(name,data)
    collection(0).objects.link(o)
    aim(o,eye,(0,30,180))
    return o

def move(cam,shots):
    """Key the lens and transform together, with zero velocity at each hold."""
    for frame,eye,target,lens in shots:
        aim(cam,eye,target)
        cam.data.lens=lens
        for key in ('location','rotation_euler'):
            cam.keyframe_insert(data_path=key,frame=frame)
        cam.data.keyframe_insert(data_path='lens',frame=frame)
    for owner in (cam,cam.data):
        for curve in owner.animation_data.action.fcurves:
            for key in curve.keyframe_points:
                key.handle_left_type=key.handle_right_type='AUTO_CLAMPED'

def audit_lighting(scene):
    """Isolate orthographic inspection lighting from the beauty rig."""
    original=[o for o in scene.objects if o.type=='LIGHT']
    for light in original:
        light.hide_render=True
    bg=scene.world.node_tree.nodes.get('Background').inputs[1]
    old=bg.default_value
    bg.default_value=.62
    inspection=[
        softbox('Audit key',(-966,-430,1150),710,860,20,(1,.952,.92)),
        softbox('Audit return',(831,-577,593),660,880,17,(.85,.935,1)),
        softbox('Audit back',(-520,950,725),670,580,20),
        softbox('Audit rim',(635,615,808),350,715,15)]
    def reset():
        bg.default_value=old
        for light in inspection:
            light.hide_render=True
        for light in original:
            light.hide_render=False
    return reset

def build():
    scene=bpy.context.scene
    scene.world=bpy.data.worlds.new('Soft daylight')
    scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.53,.565,.60,1)
    bg.inputs[1].default_value=.42
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.render.engine='CYCLES'
    scene.cycles.samples=48
    scene.cycles.max_bounces=10
    scene.cycles.transmission_bounces=7
    scene.cycles.use_denoising=True
    scene.render.use_persistent_data=True
    scene.render.resolution_x=1920
    scene.render.resolution_y=1080
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.filepath='//previews/'
    scene.render.use_stamp=False
    scene.render.use_file_extension=True
    sweep_mesh=Part('Graphite')
    radius=1550
    profile=[(-12000,0)]+[(650+radius*sin(j*pi/160),radius*(1-cos(j*pi/160)))
                           for j in range(81)]+[(650+radius,8500)]
    rows=[sweep_mesh.ring([Vector((x,y,z)) for x in (-12000,12000)]) for y,z in profile]
    for a,b in zip(rows,rows[1:]):
        sweep_mesh.face([a[0],a[1],b[1],b[0]],None)
    floor=sweep_mesh.make(0,'StudioFloor')
    sweep=bpy.data.materials['Graphite'].copy()
    sweep.name='Studio sweep'
    surface=sweep.node_tree.nodes.get('Principled BSDF')
    surface.inputs['Roughness'].default_value=.91
    surface.inputs['Metallic'].default_value=0
    surface.inputs['Specular IOR Level'].default_value=.045
    # Fade in a dim, cool return across the distant sweep. Leave the contact
    # shadows under the feet and tray entirely under the studio lights.
    nodes=sweep.node_tree.nodes
    pos=nodes.new('ShaderNodeNewGeometry')
    pos.location=(-1030,-635)
    distance=nodes.new('ShaderNodeVectorMath')
    distance.operation='LENGTH'
    distance.location=(-795,-635)
    fade=nodes.new('ShaderNodeMapRange')
    fade.location=(-515,-635)
    fade.interpolation_type='SMOOTHSTEP'
    fade.inputs['From Min'].default_value=.28
    fade.inputs['From Max'].default_value=1.75
    # Keep the lower wall a little brighter than the top at grazing angles.
    axes=nodes.new('ShaderNodeSeparateXYZ')
    axes.location=(-1050,-910)
    rolloff=nodes.new('ShaderNodeMapRange')
    rolloff.location=(-795,-910)
    rolloff.interpolation_type='SMOOTHSTEP'
    rolloff.inputs['From Max'].default_value=2.45
    rolloff.inputs['To Min'].default_value=.055
    rolloff.inputs['To Max'].default_value=.031
    surface.inputs['Emission Color'].default_value=(.72,.86,.91,1)
    link=sweep.node_tree.links.new
    link(pos.outputs['Position'],axes.inputs[0])
    link(axes.outputs['Z'],rolloff.inputs['Value'])
    link(rolloff.outputs['Result'],fade.inputs['To Max'])
    link(pos.outputs['Position'],distance.inputs[0])
    link(distance.outputs['Value'],fade.inputs['Value'])
    link(fade.outputs['Result'],surface.inputs['Emission Strength'])
    floor.data.materials[0]=sweep
    softbox('Key',(-852,-595,1148),645,875,32,(1,.917,.84))
    softbox('Soft return',(750,-320,620),510,830,18,(.79,.895,1))
    # Reflection strips shape the chrome without lighting a patch of floor.
    softbox('Hairline',(-425,810,903),685,280,19).visible_diffuse=False
    softbox('Silver edge',(-910,310,770),455,935,11).visible_diffuse=False
    softbox('Top silk',(-464,150,1250),610,540,12)
    softbox('Under group',(30,-270,90),159,64,.32)
    bounce=softbox('Screen return',(-32,-4,96),53,40,.11)
    bounce.data.shape='DISK'
    bounce.data.spread=1.12
    aim(bounce,(-32,-4,96),(0,-30,230))
    a=camera('Camera_A',(-830,-1580,784),(0,5,231),57)
    hero=((-830,-1580,784),(0,5,213),58)
    service=((-748,-1460,1260),(-15,25,235),54)
    opened=((-940,-1500,1000),(-18,0,230),55)
    move(a,[(1,*hero),(40,*service),(44,*service),(82,*opened),(89,*opened),(120,*hero)])
    # Hold the elevated view until the tray stops. Intermediate aim points
    # follow the changing perspective through level pitch without lens shift.
    track=((138,-783,369),(-20,-103,213),24.35)
    release=((130,-464,16),(-18,-110,163),19.5)
    b=camera('Camera_B',*track)
    move(b,[(44,*track),(59,*track),
            (64,(136,-716,295),(-20,-104,199),23.25),
            (68,(134,-609,177),(-19,-107,179),21.5),
            (72,(131,-510,66),(-18,-109,167),19.85),
            (76,*release),(82,*release)])
    for f,cam in ((1,a),(44,b),(83,a)):
        scene.timeline_markers.new('Full' if cam==a else 'Release',frame=f).camera=cam
    scene.camera=a
    scene.frame_set(1)
