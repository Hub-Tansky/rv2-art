"""Render only the rolling shell from the two approved Carbide team models."""
import bpy
from pathlib import Path
from mathutils import Vector

root=Path(__file__).resolve().parents[1]
for team in ['blue','red']:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=str(root.parents[1]/'20261230-ball-bodies-v2'/'source'/team/'carbide.glb'))
    for ob in scene.objects:
        if ob.type=='MESH' and ob.name!='Roll': ob.hide_render=True
    ball=bpy.data.objects['Roll']
    center=ball.matrix_world.translation.copy()
    bpy.ops.object.camera_add(location=center+Vector((0,0,2)))
    scene.camera=bpy.context.object
    scene.camera.data.type='ORTHO'
    scene.camera.data.ortho_scale=max(ball.dimensions)*1.045
    for pos,power,size in [((-.6,.85,1),30,0.72),((.6,-.6,.4),6,.75),((.35,.4,-.35),13,.65)]:
        bpy.ops.object.light_add(type='AREA',location=center+Vector(pos))
        light=bpy.context.object
        light.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
        light.data.energy=power
        light.data.shape='DISK'
        light.data.size=size
    scene.world=bpy.data.worlds.new('Studio')
    scene.world.color=(.42,.42,.42)
    scene.render.engine='CYCLES'
    scene.cycles.samples=24
    scene.cycles.use_denoising=False
    scene.view_settings.view_transform='Standard'
    scene.render.film_transparent=True
    scene.render.resolution_x=scene.render.resolution_y=128
    scene.render.resolution_percentage=100
    scene.render.image_settings.color_mode='RGBA'
    scene.render.filepath=str(root/'icons'/('join-'+team+'.png'))
    bpy.ops.render.render(write_still=True)
