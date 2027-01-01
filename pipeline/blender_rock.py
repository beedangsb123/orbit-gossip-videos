"""blender_rock.py (2027-01-01) - free photoreal tumbling asteroid / comet nucleus, Blender Cycles on CPU WITH a denoiser (pip "bpy" 4.5 has OpenImageDenoise, the apt Blender has not).
setup: uv venv -p 3.11 b && uv pip install -p b/bin/python "bpy==4.5.*" numpy ; run: b/bin/python blender_rock.py outdir first last width height samples [seed]
Own 3-D render, commercial use OK. Always tag it "3D illustration" on screen."""
import bpy, sys, math, random
out, f0, f1, w, h, spp = sys.argv[1:7]; f0, f1, w, h, spp = map(int, (f0, f1, w, h, spp)); seed = int(sys.argv[7]) if len(sys.argv) > 7 else 3; random.seed(seed)
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.max_bounces = 3; s.render.use_persistent_data = True
s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.render.resolution_x, s.render.resolution_y = w, h; s.view_settings.view_transform = 'Filmic'; s.view_settings.look = 'High Contrast'
s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.004, .006, .012, 1)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=8, radius=1); o = bpy.context.object; o.scale = (1.35, .95, .88); bpy.ops.object.transform_apply(scale=True); bpy.ops.object.shade_smooth()
def disp(kind, size, strength, **k):
    t = bpy.data.textures.new(kind + str(size), kind); t.noise_scale = size
    for a, v in k.items(): setattr(t, a, v)
    m = o.modifiers.new(kind, 'DISPLACE'); m.texture = t; m.strength = strength; m.mid_level = .5; m.texture_coords = 'LOCAL'
disp('CLOUDS', .95, .55); disp('CLOUDS', .34, .11, noise_depth=5)
for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
import mathutils                                             # real bowl craters with raised rims, cut straight into the mesh
import numpy as np
me = o.data; N = len(me.vertices); co = np.empty(N * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); rn = np.random.default_rng(seed)
P0 = co.copy(); nr = P0 / np.linalg.norm(P0, axis=1, keepdims=True)
for i in range(420):
    c = P0[rn.integers(N)]; r = .022 + .36 * rn.random() ** 7; q = np.linalg.norm(P0 - c, axis=1) / r; k = q < 1.7; z = q[k]; ax = c / np.linalg.norm(c)
    d = np.where(z < 1, .30 * (z * z - 1) + .07 * z ** 6, .07 * np.exp(-((z - 1) / .28) ** 2)); co[k] += ax * (d * r)[:, None]
me.vertices.foreach_set('co', co.ravel()); me.update()
M = bpy.data.materials.new('rock'); M.use_nodes = True; n, l = M.node_tree.nodes, M.node_tree.links; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .12
tc = n.new('ShaderNodeTexCoord'); a = n.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = 3.2; a.inputs['Detail'].default_value = 12; a.inputs['Roughness'].default_value = .68; r = n.new('ShaderNodeValToRGB')
r.color_ramp.elements[0].position = .32; r.color_ramp.elements[0].color = (.045, .038, .033, 1); r.color_ramp.elements[1].position = .72; r.color_ramp.elements[1].color = (.27, .235, .20, 1)
l.new(tc.outputs['Object'], a.inputs['Vector']); l.new(a.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs['Base Color'])
g = n.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value = 26; g.inputs['Detail'].default_value = 13; g.inputs['Roughness'].default_value = .72; bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .55; bp.inputs['Distance'].default_value = .05
l.new(tc.outputs['Object'], g.inputs['Vector']); l.new(g.outputs[0], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal']); o.data.materials.append(M)
def sun(e, c, rot, ang):
    d = bpy.data.lights.new('s', 'SUN'); d.energy = e; d.color = c; d.angle = math.radians(ang); q = bpy.data.objects.new('s', d); q.rotation_euler = [math.radians(v) for v in rot]; s.collection.objects.link(q)
sun(7.5, (1, .95, .87), (58, 0, -62), .5); sun(.22, (.45, .6, 1), (110, 0, 130), 20)
cd = bpy.data.cameras.new('c'); cd.lens = 70; c = bpy.data.objects.new('c', cd); s.collection.objects.link(c); s.camera = c; c.rotation_euler = (math.radians(90), 0, 0)
for f, y, rz, rx in ((0, -11.2, 0, .25), (120, -8.2, 1.15, .55)):
    c.location = (0, y, -.25); c.keyframe_insert('location', frame=f); o.rotation_euler = (rx, .2, rz); o.keyframe_insert('rotation_euler', frame=f)
for ob in (c, o):
    for fc in ob.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
s.frame_start, s.frame_end = f0, f1; s.render.image_settings.file_format = 'PNG'; s.render.filepath = out + '/'; bpy.ops.render.render(animation=True)
