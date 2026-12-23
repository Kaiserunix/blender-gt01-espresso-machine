import bpy
from .geometry import collection,mm,rad,BALL,HUB,PIN,PORT
from mathutils import Matrix

def axis(g,name,p=(0,0,0),parent=None,reverse=False):
    o=bpy.data.objects.new(name,None)
    collection(g,'Rig').objects.link(o)
    o.parent=parent
    o.location=mm(p)
    o.empty_display_type='ARROWS'
    o.empty_display_size=.021
    if reverse:
        o.rotation_euler.z=rad(180)
    return o

def mount(parent,*names):
    bpy.context.view_layer.update()
    for name in names:
        part=bpy.data.objects[name]
        part.parent=parent
        part.matrix_parent_inverse=parent.matrix_world.inverted()

def travel(p,rotate,ranges,keys):
    c=p.constraints.new('LIMIT_ROTATION' if rotate else 'LIMIT_LOCATION')
    c.owner_space='LOCAL'
    c.use_transform_limit=True
    for i,a in enumerate('xyz'):
        if rotate:
            setattr(c,'use_limit_'+a,True)
        else:
            setattr(c,'use_min_'+a,True)
            setattr(c,'use_max_'+a,True)
        for bound,value in zip(('min','max'),ranges[i]):
            setattr(c,bound+'_'+a,rad(value) if rotate else value*.001)
    ch='rotation_euler' if rotate else 'location'
    if rotate:
        p.lock_location=(True,)*3
        p.lock_rotation=tuple(a==b for a,b in ranges)
    else:
        p.lock_rotation=(True,)*3
        p.lock_location=tuple(a==b for a,b in ranges)
    for frame,values in keys:
        setattr(p,ch,tuple(map(rad,values)) if rotate else mm(values))
        p.keyframe_insert(data_path=ch,frame=frame)
    for fc in p.animation_data.action.fcurves:
        for key in fc.keyframe_points:
            key.interpolation='BEZIER'
            key.handle_left_type=key.handle_right_type='AUTO_CLAMPED'
    setattr(p,ch,(0,0,0))

def build():
    zero=(0,0,0)
    lock=(0,0)
    def cycle(a,b,c,d,v):
        return [(1,zero),(a,zero),(b,v),(c,v),(d,zero),(120,zero)]
    lid=axis(4,'LidPivot',parent=axis(4,'LidAxisBase',PIN,reverse=True))
    mount(lid,'ServiceLid')
    travel(lid,True,[(0,85),lock,lock],cycle(5,34,97,116,(80,0,0)))
    tray=axis(4,'TraySlide',parent=axis(4,'TrayAxisBase',reverse=True))
    mount(tray,'DripTrayBasin','GrateFrame','GrateSlats')
    travel(tray,False,[lock,(0,120),lock],cycle(44,59,90,112,(0,110,0)))
    drop=axis(2,'PF_Drop',parent=axis(2,'PortafilterMount',HUB))
    twist=axis(2,'PF_Twist',parent=drop)
    mount(twist,'PF_Body','PF_Basket58','PF_SpoutUnion','CUT_SpoutPorts',
          'PF_DualSpout','PF_Ferrule','PF_WalnutGrip','PF_EndCap')
    travel(drop,False,[lock,lock,(-60,0)],cycle(57,73,89,101,(0,0,-58)))
    travel(twist,True,[lock,lock,(0,34)],cycle(44,56,102,114,(0,0,PORT)))
    ball=axis(5,'SteamBallPivot',parent=axis(5,'SteamSocketBase',BALL))
    mount(ball,'SteamBall','SteamTube','SteamSleeve','SteamTip','CUT_Jets')
    travel(ball,True,[(-16,0),(0,28),lock],cycle(14,36,99,115,(-14,25,0)))
    s=bpy.context.scene
    s.frame_start=1
    s.frame_end=120
    s.render.fps=24
    s.render.fps_base=1
    s.frame_set(1)
