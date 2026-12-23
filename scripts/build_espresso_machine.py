"""Rebuild in an isolated factory Blender process."""
from pathlib import Path
import bpy
import sys

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'scripts'))
from espresso import geometry,materials,chassis,boilers,brewgroup,controls
from espresso import water_system,steam_system,kinematics,studio
from espresso.dimensions import REVISION

def build():
    if bpy.app.version!=(4,5,18) or not bpy.app.background:
        raise RuntimeError('Run in background Blender 4.5.18')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC'
    scene.unit_settings.scale_length=1
    scene.unit_settings.length_unit='MILLIMETERS'
    scene['assembly_revision']=REVISION
    bpy.context.preferences.filepaths.save_version=0
    geometry.init()
    materials.make()
    for group in (chassis,boilers,brewgroup,controls,water_system,steam_system,kinematics,studio):
        group.build()
    bpy.context.view_layer.update()
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active
                sp.clip_start=.001
                sp.overlay.show_extras=False
                sp.region_3d.view_distance=.85
                sp.region_3d.view_location=(0,0,.20)
                sp.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion()
                sp.shading.color_type='MATERIAL'
    scene.frame_set(1)
    for item in bpy.data.objects:
        if item.name.startswith('CUT_'):
            item.hide_set(True)

if __name__=='__main__':
    build()
    if '--disable-cutters-viewport' in sys.argv:
        for obj in bpy.data.objects:
            if obj.name.startswith('CUT_'):
                obj.hide_viewport=True
    alt='--disable-cutters-viewport' in sys.argv
    output=ROOT/('work/qa/v03/disabled.blend' if alt else 'gt_espresso_machine.blend')
    output.parent.mkdir(parents=True,exist_ok=True)
    result=bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
    if 'FINISHED' not in result:
        raise RuntimeError('Assembly was not saved')
