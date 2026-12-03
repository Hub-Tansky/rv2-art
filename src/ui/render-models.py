"""Studio helpers and the textured 3D Rig scene used by the static mock-ups."""
import json
from pathlib import Path
import bpy
from mathutils import Vector

here = Path(__file__).resolve().parent
asset_dir = here.parent / 'assets'
project = here.parents[5]
textures = project / 'Assets/new_assets/design/export/game/textures/themes/scrap-deck'


def setup(res_x, res_y, transparent):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 12 if transparent else 20
    scene.cycles.use_denoising = True
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    scene.render.film_transparent = transparent
    scene.view_settings.view_transform = 'AgX'
    scene.world = bpy.data.worlds.new('Studio ambient')
    scene.world.use_nodes = True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value = (.44, .44, .44, 1)
    scene.world.node_tree.nodes.get('Background').inputs[1].default_value = .7
    if transparent:
        scene.view_settings.exposure = -1.35
    return scene


def camera(scene, position, scale, roll=0):
    bpy.ops.object.camera_add(location=position, rotation=(0, 0, roll))
    scene.camera = bpy.context.object
    scene.camera.data.type = 'ORTHO'
    scene.camera.data.ortho_scale = scale


def light(name, location, energy, size, target):
    bpy.ops.object.light_add(type='AREA', location=location)
    obj = bpy.context.object
    obj.name = name
    obj.data.energy = energy
    obj.data.shape = 'DISK'
    obj.data.size = size
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()


def render(scene, path):
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def solid(name, rgb, metal=.15):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*rgb, 1)
    material.use_nodes = True
    node = material.node_tree.nodes.get('Principled BSDF')
    node.inputs['Base Color'].default_value = (*rgb, 1)
    node.inputs['Metallic'].default_value = metal
    node.inputs['Roughness'].default_value = .55
    return material, node


def box(name, location, dimensions, material):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    mesh = bpy.context.object
    mesh.name = name
    mesh.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mesh.data.materials.append(material)
    return mesh


def textured(name, filename, repeated=1):
    material, node = solid(name, (.19,.19,.19), .28)
    tree = material.node_tree
    image = tree.nodes.new('ShaderNodeTexImage')
    image.image = bpy.data.images.load(str(textures / filename))
    uv = tree.nodes.new('ShaderNodeTexCoord')
    scale = tree.nodes.new('ShaderNodeVectorMath')
    scale.operation = 'MULTIPLY'
    scale.inputs[1].default_value = (repeated, repeated, 1)
    tree.links.new(uv.outputs['UV'], scale.inputs[0])
    tree.links.new(scale.outputs[0], image.inputs['Vector'])
    tree.links.new(image.outputs['Color'], node.inputs['Base Color'])
    return material


def editor_scene():
    scene = setup(1920,1080,False)
    rig = json.loads((here / 'rig.json').read_text())
    w, h = rig['width'], rig['height']
    floor_width, floor_height = w+16, h+6
    floor = textured('Scrap Deck floor', 'tex_floor.png', floor_width/4)
    walls = textured('Scrap Deck walls', 'tex_wall_center.png')
    slab = box('Floor', (w/2,h/2,-.26), (floor_width,floor_height,.45), floor)
    for face in slab.data.polygons:
        if face.normal.z > .9:
            for i in face.loop_indices:
                vertex = slab.data.vertices[slab.data.loops[i].vertex_index].co
                slab.data.uv_layers.active.data[i].uv = (vertex.x/floor_width+.5, (vertex.y/floor_height+.5)*floor_height/floor_width)
    for y in range(h):
        for x in range(w):
            value = rig['cells'][y*w+x]
            if value:
                height = [.0,.48,.64,.86][min(value,3)]
                wall = box('Terrain tile', (x+.5,h-y-.5,height/2), (.965,.965,height), walls)
                bevel = wall.modifiers.new('Baked geometry edge','BEVEL')
                bevel.width = .05
                bevel.segments = 2
    camera(scene, (w*.64,h/2,36), w+5)
    light('Work light', (w*.28,h*.7,15), 2800, 11, (w/2,h/2,0))
    light('Inspection fill', (w*.67,h*.2,13), 950, 10, (w/2,h/2,0))
    render(scene, asset_dir / 'maps' / 'editor-rig.png')


if __name__ == '__main__':
    editor_scene()
