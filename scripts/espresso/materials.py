import bpy

def make():
    # linear RGB, metallic weight, roughness
    palette={
        'Satin':((.43,.47,.49),1,.335),
        'Chrome':((.60,.65,.69),1,.16),
        'Graphite':((.029,.036,.039),.34,.33),
        'Walnut':((.074,.027,.012),0,.37),
        'Silicone':((.011,.013,.014),0,.52),
        'PMMA':((.89,.975,.98),0,.088),
        'Crystal':((.98,.99,1),0,.038),
        'Copper':((.79,.301,.134),1,.25),
        'Brass':((.75,.472,.19),1,.24),
        'Enamel':((.88,.826,.68),0,.315),
        'Amber':((.94,.42,.063),0,.29),
        'Smoke':((.009,.012,.014),.16,.135)}
    for name,(color,metal,rough) in palette.items():
        m=bpy.data.materials.new(name)
        m.diffuse_color=(*color,1)
        m.use_nodes=True
        tree=m.node_tree
        bs=tree.nodes.get('Principled BSDF')
        def node(kind,x,y):
            n=tree.nodes.new('ShaderNode'+kind)
            n.location=(x,y)
            return n
        def connect(a,out,b,inp):
            tree.links.new(a.outputs[out],b.inputs[inp])
        def put(key,value):
            bs.inputs[key].default_value=value
        put('Base Color',(*color,1))
        put('Metallic',metal)
        put('Roughness',rough)
        if name in ('PMMA','Crystal'):
            put('Transmission Weight',1)
            put('IOR',1.49 if name=='PMMA' else 1.51)
            if name=='Crystal':
                # Approximate an anti-reflection coating on the instrument lens.
                put('Specular IOR Level',.085)
                transparent=node('BsdfTransparent',280,-210)
                layer=node('MixShader',490,220)
                layer.inputs[0].default_value=.91
                connect(bs,0,layer,1)
                connect(transparent,0,layer,2)
                output=tree.nodes.get('Material Output')
                output.location=(725,220)
                connect(layer,0,output,'Surface')
        if name=='Amber':
            put('Emission Color',(1,.42,.093,1))
            put('Emission Strength',3.8)
        if name=='Smoke':
            put('Coat Weight',.43)
        if name=='Enamel':
            put('Specular IOR Level',.12)
            ink=node('Attribute',-380,300)
            ink.attribute_name='Vitreous ink'
            mix=node('MixRGB',-145,300)
            mix.inputs[1].default_value=(*color,1)
            connect(ink,'Alpha',mix,0)
            connect(ink,'Color',mix,2)
            connect(mix,0,bs,'Base Color')
        if name not in ('Satin','Walnut','Graphite','Copper','Silicone'):
            continue
        wood=name=='Walnut'
        steel=name=='Satin'
        coord=node('TexCoord',-1860,100)
        mp=node('Mapping',-1120,100)
        if steel:
            upright=node('Attribute',-2110,-230)
            upright.attribute_type='OBJECT'
            upright.attribute_name='vertical_grain'
            axis=node('MixRGB',-1860,-255)
            axis.inputs[1].default_value=(1,0,0,1)
            axis.inputs[2].default_value=(0,0,1,1)
            connect(upright,'Fac',axis,0)
            perp=node('VectorMath',-1580,60)
            perp.operation='CROSS_PRODUCT'
            connect(coord,'Object',perp,0)
            connect(axis,0,perp,1)
            track=node('VectorMath',-1360,120)
            track.operation='SCALE'
            track.inputs['Scale'].default_value=.008
            connect(coord,'Object',track,0)
            add=node('VectorMath',-1360,-115)
            add.operation='ADD'
            connect(perp,0,add,0)
            connect(track,0,add,1)
            connect(add,0,mp,'Vector')
            tangent=node('VectorTransform',-930,-535)
            tangent.vector_type='VECTOR'
            tangent.convert_from='OBJECT'
            tangent.convert_to='WORLD'
            connect(axis,0,tangent,'Vector')
            connect(tangent,'Vector',bs,'Tangent')
            put('Anisotropic',.42)
        elif wood:
            stock=node('Attribute',-1600,190)
            stock.attribute_name='Wood stock'
            connect(stock,'Vector',mp,'Vector')
        else:
            connect(coord,'Object',mp,'Vector')
        mp.inputs['Scale'].default_value=(55,3.2,65) if wood else (
            (480,480,480) if steel else (265,265,265))
        noise=node('TexNoise',-870,90)
        connect(mp,'Vector',noise,'Vector')
        noise.inputs['Scale'].default_value=3.8
        noise.inputs['Detail'].default_value=2.4
        noise.inputs['Distortion'].default_value=.23 if wood else .035
        bump=node('Bump',-235,-230)
        bump.inputs['Strength'].default_value=.12 if wood else .095
        bump.inputs['Distance'].default_value=.000029 if wood else .000009
        connect(noise,'Fac',bump,'Height')
        connect(bump,'Normal',bs,'Normal')
        if wood:
            put('Coat Weight',.13)
            put('Coat Roughness',.30)
            # Off-centre growth rings in sawn stock, cut across the knob ends.
            mp.inputs['Location'].default_value=(.51,.23,1.42)
            ring=node('TexWave',-860,640)
            ring.wave_type='RINGS'
            ring.rings_direction='Y'
            ring.inputs['Scale'].default_value=2.1
            ring.inputs['Distortion'].default_value=3.1
            ring.inputs['Detail'].default_value=2
            ring.inputs['Detail Scale'].default_value=1.25
            connect(mp,'Vector',ring,'Vector')
            blend=node('MixRGB',-591,410)
            blend.inputs[0].default_value=.205
            connect(noise,'Fac',blend,1)
            connect(ring,'Fac',blend,2)
            ramp=node('ValToRGB',-348,470)
            cr=ramp.color_ramp
            cr.interpolation='EASE'
            cr.elements[0].position=.2
            cr.elements[0].color=(.016,.005,.0025,1)
            cr.elements[1].position=.81
            cr.elements[1].color=(.145,.058,.028,1)
            for t,c in ((.41,(.042,.014,.0065)),(.56,(.081,.031,.015)),(.61,(.063,.022,.009))):
                cr.elements.new(t).color=(*c,1)
            connect(blend,0,ramp,'Fac')
            connect(ramp,'Color',bs,'Base Color')
        if steel:
            gloss=node('MapRange',-510,250)
            gloss.inputs['To Min'].default_value=.24
            gloss.inputs['To Max'].default_value=.445
            connect(noise,'Fac',gloss,'Value')
            connect(gloss,0,bs,'Roughness')
