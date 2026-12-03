"""Render exact shipped DKO models and diffuse PNGs as 112 px inventory silhouettes.

Usage: Blender -b --python-exit-code 1 --python render-icons.py -- /path/to/pack/main/models
"""
import argparse
import hashlib
import importlib.util
import json
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Quaternion, Vector

HERE = Path(__file__).resolve().parent
asset_dir = HERE.parent / 'assets' / 'icons'

def local_module(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

reader = local_module('round7_dko_reader', 'dko-reader.py')
studio = local_module('round7_studio', 'render-models.py')
CATALOG = {
    'weapon-smg': 'SMG', 'weapon-shotgun': 'ShotGun', 'weapon-sniper': 'Sniper',
    'weapon-dual': 'DualMachineGun', 'weapon-chain': 'ChainGun', 'weapon-bazooka': 'Bazooka',
    'weapon-photon': 'PhotonRifle', 'weapon-flame': 'FlameThrower', 'weapon-knives': 'Knifes',
    'weapon-nuclear': 'Nuclear', 'weapon-shield': 'ShieldMagnet', 'counter-grenade': 'Grenade',
    'counter-molotov': 'CocktailMolotov', 'counter-shell': 'Douille', 'weapon-minibot': None,
}
ANGLES = {
    'weapon-dual': ((1,-.23,.69),0), 'weapon-knives': ((.82,-.38,.86),0),
    'weapon-shield': ((.96,-.38,.68),0), 'weapon-nuclear': ((1,-.32,.42),0),
    'counter-grenade': ((1,-.32,.36),0), 'counter-molotov': ((1,-.25,.25),32),
    'counter-shell': ((1,-.25,.35),-21), 'weapon-minibot': ((1,-.58,.36),0),
}

def material(source, model_dir, files):
    name = source.get('name', 'Shipped material')
    mat, node = studio.solid(name, source['color'][:3], .07)
    if texture := source.get('texture'):
        path = model_dir / texture
        files.append(path)
        tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image = bpy.data.images.load(str(path))
        mat.node_tree.links.new(tex.outputs['Color'], node.inputs['Base Color'])
    return mat


def project(point, basis):
    return tuple(point.dot(axis) for axis in basis)


def extent(positions, basis):
    coords = list(zip(*(project(point, basis) for point in positions)))
    return [(min(axis), max(axis)) for axis in coords]


def dko_scene(model_dir, name, basis, files):
    source = model_dir / f'{name}.DKO'
    files.append(source)
    source_mats, surfaces, frames = reader.read_dko(source)
    mats = [material(value, model_dir, files) for value in source_mats]
    vertices = [[Vector(pt)/200 for surface in surfaces for pt in surface.vertices[f]] for f in range(frames)]
    frame_bounds = [extent(frame, basis) for frame in vertices]
    frame = max(range(frames), key=lambda f: (frame_bounds[f][0][1] - frame_bounds[f][0][0]) * (frame_bounds[f][1][1] - frame_bounds[f][1][0]))
    for i, surface in enumerate(surfaces):
        points = [Vector(v)/200 for v in surface.vertices[frame]]
        mesh = bpy.data.meshes.new(f'{name} {i}')
        mesh.from_pydata(points, [], [(i,i+1,i+2) for i in range(0,len(points),3)])
        mesh.update()
        normals = surface.normals[frame]
        for face in mesh.polygons:
            face.use_smooth = True
        mesh.normals_split_custom_set_from_vertices(normals)
        uv_layer = mesh.uv_layers.new(name='Packed UVs')
        for loop in mesh.loops:
            uv_layer.uv[loop.index].vector = surface.uv[loop.vertex_index]
        mesh.materials.append(mats[surface.material])
        obj = bpy.data.objects.new(f'{name} surface {i}', mesh)
        bpy.context.collection.objects.link(obj)
    return vertices[frame], frame


def minibot():
    shell,_=studio.solid('Matte steel',(.16,.18,.19),.39)
    inset,_=studio.solid('Inset visor',(.007,.009,.010),.18)
    face,_=studio.solid('Warm white indicators',(.79,.76,.66),.22)
    bolt,_=studio.solid('Machined steel',(.40,.39,.33),.30)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=18,radius=.157,location=(0,0,.014))
    ball=bpy.context.object
    ball.data.materials.append(shell)
    for polygon in ball.data.polygons:
        polygon.use_smooth=True
    bpy.ops.mesh.primitive_torus_add(major_radius=.152,minor_radius=.004,major_segments=32,minor_segments=8)
    bpy.context.object.data.materials.append(bolt)
    for i, yy in enumerate((-.051,.028)):
        obj=studio.box(f'Visor insert {i}',(.136,yy,.045),(.032,.050,.038),inset)
        bevel=obj.modifiers.new('Metal edge','BEVEL'); bevel.width=.004; bevel.segments=2
        studio.box(f'Indicator {i}',(.153,yy,.045),(.010,.025,.014),face)
    for y in (-.106,.102):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.017,location=(.088,y,.103))
        bpy.context.object.data.materials.append(bolt)
    return [obj.matrix_world @ Vector(v) for obj in bpy.context.scene.objects for v in obj.bound_box if obj.type=='MESH']


def digest(path):
    return {'file':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}


def render_catalog(model_dir):
    manifest={}
    for icon, name in CATALOG.items():
        scene=studio.setup(112,112,True)
        scene.cycles.samples=32
        scene.cycles.use_denoising=False
        scene.view_settings.view_transform='Standard'
        scene.view_settings.exposure=-.25
        scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.38,.38,.38,1)
        scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.72
        direction, roll=ANGLES.get(icon, ((1,-.14,.24),0))
        facing=Vector(direction).normalized()
        quat=(-facing).to_track_quat('-Z','Y') @ Quaternion((0,0,1),radians(roll))
        basis=tuple(quat @ Vector(axis) for axis in ((1,0,0),(0,1,0),(0,0,1)))
        files=[]
        if name:
            points, frame=dko_scene(model_dir,name,basis,files)
        else:
            points=minibot(); frame=None
        bounds=extent(points,basis)
        center=sum((axis*(lo+hi)/2 for axis,(lo,hi) in zip(basis,bounds)),Vector())
        x,y,_=(hi-lo for lo,hi in bounds)
        span=max(x,y)
        camera_data=bpy.data.cameras.new('Orthographic icon camera')
        camera_data.type='ORTHO'; camera_data.ortho_scale=max(x/.80,y/.82)
        camera=bpy.data.objects.new(camera_data.name,camera_data)
        bpy.context.collection.objects.link(camera); scene.camera=camera
        camera.rotation_mode='QUATERNION'; camera.rotation_quaternion=quat
        camera.location=center+facing*2
        x_axis,y_axis,z_axis=basis
        studio.light('Neutral key',center+span*(-x_axis+y_axis+z_axis)*1.8,span**2*65,span*1.65,center)
        studio.light('Neutral fill',center+span*(x_axis+y_axis*.35+z_axis)*1.9,span**2*28,span*1.5,center)
        studio.light('Neutral rim',center+span*(x_axis+y_axis-z_axis*.45)*1.55,span**2*23,span*1.4,center)
        studio.render(scene,asset_dir/f'{icon}.png')
        manifest[f'{icon}.png']={'source':'DKO v2' if name else 'Round 7 generic ball robot', 'frame':frame, 'files':[digest(p) for p in dict.fromkeys(files)], 'projected_width_fraction':round(x/camera_data.ortho_scale,3)}
    (HERE.parent/'ICON-SOURCES.json').write_text(json.dumps(manifest,indent=2)+'\n')


if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('model_dir',type=Path)
    options=arg.parse_args(sys.argv[sys.argv.index('--')+1:])
    render_catalog(options.model_dir)
