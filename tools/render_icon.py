"""Blender script: render a converted Dark Engine model as transparent PNG frames.

usage:
  blender -b --factory-startup -P render_icon.py -- model.obj texture.dds out_prefix
          [--size 256] [--frames 1] [--tilt DEG] [--roll DEG] [--yaw DEG] [--light 1.0]

Writes out_prefix.png (frames=1) or out_prefix00.png .. (one per frame of a full
turn about the screen's vertical axis - a revolving model, like the remaster's
weapon wheel).
"""
import math
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
obj_path, tex_path, out_prefix = argv[:3]
opts = {'--size': 256, '--frames': 1, '--tilt': 0.0, '--roll': 0.0, '--yaw': 0.0, '--light': 1.0}
i = 3
while i < len(argv):
    opts[argv[i]] = type(opts[argv[i]])(argv[i + 1]); i += 2

# ---- clean scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---- import (Dark: x forward, y left, z up - keep as-is: forward=X, up=Z)
bpy.ops.wm.obj_import(filepath=obj_path, forward_axis='Y', up_axis='Z')
parts = [o for o in bpy.context.selected_objects if o.type == 'MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
if len(parts) > 1:
    bpy.ops.object.join()
mdl = bpy.context.view_layer.objects.active
bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
mdl.location = (0, 0, 0)
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))

# ---- material: the model's diffuse texture
img = bpy.data.images.load(tex_path)
mat = bpy.data.materials.new('icon')
mat.use_nodes = True
nt = mat.node_tree
bsdf = nt.nodes['Principled BSDF']
tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img
nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.55
bsdf.inputs['Metallic'].default_value = 0.2
mdl.data.materials.clear()
mdl.data.materials.append(mat)

# ---- pivot for posing/turning
pivot = bpy.data.objects.new('pivot', None)
scene.collection.objects.link(pivot)
mdl.parent = pivot
mdl.rotation_euler = (math.radians(opts['--roll']), math.radians(opts['--tilt']), math.radians(opts['--yaw']))

# ---- camera: orthographic, looking along -Y at the model, framed to its size
bpy.context.view_layer.update()
corners = [mdl.matrix_world @ Vector(c) for c in mdl.bound_box]
span = max(max(c[k] for c in corners) - min(c[k] for c in corners) for k in range(3))
cam_data = bpy.data.cameras.new('cam'); cam_data.type = 'ORTHO'; cam_data.ortho_scale = span * 1.08
cam = bpy.data.objects.new('cam', cam_data); scene.collection.objects.link(cam)
cam.location = (0, -10, 0); cam.rotation_euler = (math.radians(90), 0, 0)
scene.camera = cam

# ---- lights: soft key + fill + rim, similar to an inventory render
def light(name, kind, energy, loc, size=1.0):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy * opts['--light']
    if kind == 'AREA':
        ld.size = size
    lo = bpy.data.objects.new(name, ld); scene.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
light('key', 'AREA', 600, (-4, -6, 5), 4)
light('fill', 'AREA', 220, (5, -5, 1), 5)
light('rim', 'AREA', 350, (0, 6, 4), 3)
world = bpy.data.worlds.new('w'); scene.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.35

# ---- render settings
scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = opts['--size']
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.view_settings.view_transform = 'Standard'

n = opts['--frames']
for f in range(n):
    pivot.rotation_euler = (0, 0, 2 * math.pi * f / n)
    scene.render.filepath = out_prefix + ('%02d.png' % f if n > 1 else '.png')
    bpy.ops.render.render(write_still=True)
print('RENDERED', n, 'frame(s) ->', out_prefix)
