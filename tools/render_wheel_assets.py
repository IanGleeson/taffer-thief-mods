"""Blender batch script for the Weapon Wheel art (run by build_wheel_art.py).

blender -b --factory-startup -P render_wheel_assets.py -- manifest.json

Writes (all RGBA PNG, transparent background) under manifest["out"]:
  items/<key>_still.png, items/<key>_spinNN.png   ITEM_SIZE px, SPIN_FRAMES frames
  text/name_<key>.png, text/desc_<key>.png         white text, TEXT_H / DESC_H px tall
  text/digit_<0-9>.png                             white digits for counts
  pointer/ptrNN.png                                gold arrowhead, POINTER_STEPS angles
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

ITEM_SIZE = 512
SPIN_FRAMES = 48
TEXT_H = 96
DESC_H = 64
POINTER_SIZE = 256
POINTER_STEPS = 36

man = json.load(open(sys.argv[sys.argv.index('--') + 1]))
OUT = man['out']
for sub in ('items', 'text', 'pointer'):
    os.makedirs(os.path.join(OUT, sub), exist_ok=True)


def engine_id():
    ids = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
    return 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in ids else 'BLENDER_EEVEE'


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = engine_id()
    s.render.film_transparent = True
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGBA'
    s.view_settings.view_transform = 'Standard'
    try:
        s.eevee.taa_render_samples = 32
    except Exception:
        pass
    return s


def add_camera(scene, ortho_scale, loc=(0, -10, 0)):
    cd = bpy.data.cameras.new('cam'); cd.type = 'ORTHO'; cd.ortho_scale = ortho_scale
    cam = bpy.data.objects.new('cam', cd); scene.collection.objects.link(cam)
    cam.location = loc; cam.rotation_euler = (math.radians(90), 0, 0)
    scene.camera = cam
    return cam


def add_light(scene, name, energy, loc, size):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size
    lo = bpy.data.objects.new(name, ld); scene.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


def standard_lights(scene, strength=1.0):
    add_light(scene, 'key', 600 * strength, (-4, -6, 5), 4)
    add_light(scene, 'fill', 220 * strength, (5, -5, 1), 5)
    add_light(scene, 'rim', 350 * strength, (0, 6, 4), 3)
    w = bpy.data.worlds.new('w'); scene.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.35


def import_model(obj_path):
    bpy.ops.wm.obj_import(filepath=obj_path, forward_axis='Y', up_axis='Z')
    parts = [o for o in bpy.context.selected_objects if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    m = bpy.context.view_layer.objects.active
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    return m


def textured_material(tex_path, tint=None, tint_x=None, gold=False):
    mat = bpy.data.materials.new('m'); mat.use_nodes = True
    nt = mat.node_tree; n = nt.nodes; L = nt.links
    bsdf = n['Principled BSDF']
    tex = n.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(tex_path)
    color = tex.outputs['Color']
    if tint is not None:
        # tint a band of the model (object-space X range) - e.g. a dart's shaft
        coords = n.new('ShaderNodeTexCoord')
        sep = n.new('ShaderNodeSeparateXYZ'); L.new(coords.outputs['Object'], sep.inputs[0])
        gt = n.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = tint_x[0]
        lt = n.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = tint_x[1]
        L.new(sep.outputs['X'], gt.inputs[0]); L.new(sep.outputs['X'], lt.inputs[0])
        band = n.new('ShaderNodeMath'); band.operation = 'MULTIPLY'
        L.new(gt.outputs[0], band.inputs[0]); L.new(lt.outputs[0], band.inputs[1])
        fac = n.new('ShaderNodeMath'); fac.operation = 'MULTIPLY'; fac.inputs[1].default_value = 0.85
        L.new(band.outputs[0], fac.inputs[0])
        mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'
        L.new(fac.outputs[0], mix.inputs['Factor'])
        L.new(color, mix.inputs['A'])
        mix.inputs['B'].default_value = (tint[0], tint[1], tint[2], 1.0)
        color = mix.outputs['Result']
    if gold:
        bsdf.inputs['Base Color'].default_value = (1.0, 0.72, 0.25, 1.0)
        bsdf.inputs['Metallic'].default_value = 1.0
        bsdf.inputs['Roughness'].default_value = 0.3
        bsdf.inputs['Emission Color'].default_value = (1.0, 0.65, 0.2, 1.0)
        bsdf.inputs['Emission Strength'].default_value = 0.35
    else:
        L.new(color, bsdf.inputs['Base Color'])
        bsdf.inputs['Roughness'].default_value = 0.55
        bsdf.inputs['Metallic'].default_value = 0.2
        spec = os.path.splitext(tex_path)[0] + '_s.png'
        if os.path.exists(spec):
            # our models' shininess map (the in-game .mtl uses it): shiny = smoother + more metallic
            st = n.new('ShaderNodeTexImage'); st.image = bpy.data.images.load(spec)
            st.image.colorspace_settings.name = 'Non-Color'
            rough = n.new('ShaderNodeMapRange')
            rough.inputs['To Min'].default_value = 0.8; rough.inputs['To Max'].default_value = 0.22
            L.new(st.outputs['Color'], rough.inputs['Value']); L.new(rough.outputs['Result'], bsdf.inputs['Roughness'])
            metal = n.new('ShaderNodeMapRange')
            metal.inputs['To Min'].default_value = 0.0; metal.inputs['To Max'].default_value = 0.75
            L.new(st.outputs['Color'], metal.inputs['Value']); L.new(metal.outputs['Result'], bsdf.inputs['Metallic'])
    return mat


def add_rope_coil(scene, mdl, holder, ax, thick, span):
    """A few turns of rope wound round the shaft (the Rope Arrow uses the plain arrow model, so its
    wheel picture needs something of its own). span = (from, to): fractions of the length, from the
    model's lowest end along its length axis. Parented to the holder, so it poses and turns with it."""
    lo = min(c[ax] for c in mdl.bound_box); hi = max(c[ax] for c in mdl.bound_box)
    others = [i for i in range(3) if i != ax]
    # the shaft's radius: the widest point of the model's middle half (head and fletching are at the ends)
    mids = [math.hypot(v.co[others[0]], v.co[others[1]]) for v in mdl.data.vertices
            if lo + (hi - lo) * 0.25 < v.co[ax] < lo + (hi - lo) * 0.75]
    shaft = (max(mids) if mids else 0.04) * thick
    rr = shaft * 0.55                                       # the rope's own thickness
    R = shaft + rr * 0.9                                    # wound tight against the shaft
    x0, x1 = lo + (hi - lo) * span[0], lo + (hi - lo) * span[1]
    turns = max(3, int((x1 - x0) / (rr * 2.1)))
    cu = bpy.data.curves.new('rope', 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = rr; cu.bevel_resolution = 4
    sp = cu.splines.new('POLY'); steps = turns * 24
    sp.points.add(steps)
    for i in range(steps + 1):
        t = i / steps; a = 2 * math.pi * turns * t
        p = [0.0, 0.0, 0.0]
        p[ax] = x0 + (x1 - x0) * t
        p[others[0]] = R * math.cos(a); p[others[1]] = R * math.sin(a)
        sp.points[i].co = (p[0], p[1], p[2], 1.0)
    ob = bpy.data.objects.new('rope', cu); scene.collection.objects.link(ob)
    ob.parent = holder                                      # holder space = the model's own, scaled
    mat = bpy.data.materials.new('rope'); mat.use_nodes = True
    nt = mat.node_tree; b = nt.nodes['Principled BSDF']
    # hemp: tan, with a twist of darker strands along the rope
    wave = nt.nodes.new('ShaderNodeTexWave'); wave.inputs['Scale'].default_value = 40.0
    wave.inputs['Distortion'].default_value = 2.0
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.22, 0.14, 0.07, 1.0)
    ramp.color_ramp.elements[1].color = (0.46, 0.33, 0.18, 1.0)
    nt.links.new(wave.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.85
    cu.materials.append(mat)
    return ob


def render(scene, path, w, h):
    scene.render.resolution_x = w; scene.render.resolution_y = h
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- items
for it in man['items']:
    scene = reset()
    mdl = import_model(it['obj'])
    # one textured material per material slot (models can have e.g. glass + liquid)
    texs = it.get('texs') or {}
    slots = [sl for sl in mdl.material_slots]
    if not slots or not texs:
        mdl.data.materials.clear()
        mdl.data.materials.append(textured_material(it['tex'], it.get('tint'), it.get('tint_x')))
    else:
        made = {}
        for sl in slots:
            nm = sl.material.name if sl.material else ''
            base = nm.rsplit('.', 1)[0] if nm[-4:-3] == '.' and nm[-3:].isdigit() else nm
            tex = texs.get(base) or texs.get(nm) or it['tex']
            if tex not in made:
                made[tex] = textured_material(tex, it.get('tint'), it.get('tint_x'))
            sl.material = made[tex]
    # centre the mesh on its bounds, keeping object-space coordinates for the tint band
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
    mdl.location = (0, 0, 0)
    pivot = bpy.data.objects.new('pivot', None); scene.collection.objects.link(pivot)
    holder = bpy.data.objects.new('pose', None); scene.collection.objects.link(holder)
    holder.parent = pivot; mdl.parent = holder
    # thick: widen the model across its length (thin arrows and darts read as lines at wheel size)
    thick = it.get('thick', 1.0)
    dims = mdl.dimensions
    ax = max(range(3), key=lambda i: dims[i])           # the length axis
    if thick != 1.0:
        sc = [thick] * 3; sc[ax] = 1.0; mdl.scale = sc
        # round_tip: the last this many model units at the +end are stretched along the length by the
        # same amount, so a round tip (the Marking Dart's wax ball) stays round instead of a flat disc
        rt = it.get('round_tip')
        if rt:
            start = max(v.co[ax] for v in mdl.data.vertices) - rt
            for v in mdl.data.vertices:
                if v.co[ax] > start:
                    v.co[ax] = start + (v.co[ax] - start) * thick
    if it.get('rope'):
        add_rope_coil(scene, mdl, holder, ax, thick, it['rope'])
    # pose: yaw about Z (flip), tilt in the screen plane (about Y), pitch tips the top towards the camera (about X)
    holder.rotation_euler = (math.radians(it.get('pitch', 0)), math.radians(it.get('tilt', 0)), math.radians(it.get('yaw', 0)))
    bpy.context.view_layer.update()
    radius = max((mdl.matrix_world @ Vector(c)).length for c in mdl.bound_box)
    # zoom > 1 frames tighter: fine for a diagonal pose, whose turning never reaches the corners
    add_camera(scene, radius * 2.05 / it.get('zoom', 1.0))
    standard_lights(scene)
    base = os.path.join(OUT, 'items', it['key'])
    render(scene, base + '_still.png', ITEM_SIZE, ITEM_SIZE)
    for f in range(SPIN_FRAMES):
        pivot.rotation_euler = (0, 0, 2 * math.pi * f / SPIN_FRAMES)
        render(scene, base + '_spin%02d.png' % f, ITEM_SIZE, ITEM_SIZE)
    print('ASSET item', it['key'])

# ---------------------------------------------------------------- text
def render_text(body, path, height_px):
    scene = reset()
    font = bpy.data.fonts.load(man['font'])
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.font = font
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.size = 1.0
    ob = bpy.data.objects.new('t', cu); scene.collection.objects.link(ob)
    ob.rotation_euler = (math.radians(90), 0, 0)        # face the camera (looking along +Y)
    mat = bpy.data.materials.new('w'); mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1, 1, 1, 1)
    nt.links.new(em.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    cu.materials.append(mat)
    bpy.context.view_layer.update()
    w, h = ob.dimensions.x, max(ob.dimensions.y, 1e-3)
    line_h = 1.25                                         # constant line box so all labels share a baseline
    aspect = (w + 0.3) / line_h
    add_camera(scene, max(w + 0.3, line_h))
    scene.camera.data.sensor_fit = 'AUTO'
    px_h = height_px
    px_w = max(8, int(round(px_h * aspect)))
    if px_w < px_h:                                       # ortho_scale applies to the larger side
        scene.camera.data.ortho_scale = line_h
    render(scene, path, px_w, px_h)


for it in man['items']:
    if it.get('notext'):
        continue
    render_text(it['label'], os.path.join(OUT, 'text', 'name_%s.png' % it['key']), TEXT_H)
    render_text(it['description'], os.path.join(OUT, 'text', 'desc_%s.png' % it['key']), DESC_H)
    print('ASSET text', it['key'])
for dgt in '0123456789':
    render_text(dgt, os.path.join(OUT, 'text', 'digit_%s.png' % dgt), TEXT_H)
print('ASSET digits')

# ---------------------------------------------------------------- pointer
if man.get('pointer'):
    scene = reset()
    mdl = import_model(man['pointer']['obj'])
    mdl.data.materials.clear()
    mdl.data.materials.append(textured_material(man['pointer']['tex'], gold=True))
    bpy.context.view_layer.update()
    xs = [v.co.x for v in mdl.data.vertices]
    head_start = max(xs) - 0.55                            # the whole arrowhead (~0.5 units long)
    holder = bpy.data.objects.new('ptr', None); scene.collection.objects.link(holder)
    mdl.parent = holder
    mdl.location = (-(max(xs) + head_start) / 2, 0, 0)     # centre the head on the pivot
    standard_lights(scene, 1.3)
    add_camera(scene, 0.85)
    for k in range(POINTER_STEPS):
        # step 0 points straight up, then clockwise
        holder.rotation_euler = (0, math.radians(-90 + 360.0 * k / POINTER_STEPS), 0)
        render(scene, os.path.join(OUT, 'pointer', 'ptr%02d.png' % k), POINTER_SIZE, POINTER_SIZE)
    print('ASSET pointer')
print('DONE')
