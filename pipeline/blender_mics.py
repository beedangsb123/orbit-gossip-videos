"""blender_mics.py (2027-01-02) - photoreal press-conference microphones with a transparent background (no logos). run: b/bin/python blender_mics.py out.png w h samples"""
import bpy, sys, math, random
from mathutils import Vector
out, w, h, spp = sys.argv[1], *map(int, sys.argv[2:5])
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.max_bounces = 5
s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.render.resolution_x, s.render.resolution_y = w, h; s.render.film_transparent = True; s.view_settings.view_transform = 'Filmic'; s.view_settings.look = 'High Contrast'
s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.03, .035, .05, 1)
def mat(name, col, rough, metal=0, bump=None):
    M = bpy.data.materials.new(name); M.use_nodes = True; n, l = M.node_tree.nodes, M.node_tree.links; b = n['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if bump:
        kind, sc, st, di = bump; tc = n.new('ShaderNodeTexCoord'); t = n.new('ShaderNodeTexVoronoi' if kind == 'v' else 'ShaderNodeTexNoise'); t.inputs['Scale'].default_value = sc
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = st; bp.inputs['Distance'].default_value = di; l.new(tc.outputs['Object'], t.inputs['Vector']); l.new(t.outputs[0], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    return M
black = mat('black', (.012, .012, .014), .38); metal = mat('metal', (.55, .55, .57), .28, 1); mesh = mat('mesh', (.45, .45, .47), .35, 1, ('v', 62, 1, .03)); chrome = mat('ring', (.7, .7, .72), .15, 1)
foams = [mat('f%d' % i, c, .95, 0, ('n', 70, .9, .03)) for i, c in enumerate(((.02, .02, .022), (.5, .02, .02), (.02, .05, .32), (.02, .02, .022), (.55, .3, .02)))]
cubes = [mat('c%d' % i, c, .45) for i, c in enumerate(((.62, .03, .03), (.9, .9, .9), (.03, .1, .5), (.02, .02, .02), (.8, .45, .03)))]
def add(o, m, par, bev=0):
    o.data.materials.append(m); o.parent = par; bpy.ops.object.shade_smooth()
    if bev: q = o.modifiers.new('b', 'BEVEL'); q.width = bev; q.segments = 4; q.limit_method = 'ANGLE'
    return o
def mic(x, y, z, lean, rot, kind, fi, ci, k=1.0):
    """a handheld mic pointing up at the speaker; z = head height; lean: degrees sideways, rot: degrees back"""
    e = bpy.data.objects.new('e', None); s.collection.objects.link(e); O = bpy.ops.mesh
    if kind == 'foam': O.primitive_uv_sphere_add(radius=.30, segments=96, ring_count=48); o = bpy.context.object; o.scale = (1, 1, 1.18); add(o, foams[fi], e)
    else:
        O.primitive_uv_sphere_add(radius=.255, segments=96, ring_count=48); add(bpy.context.object, mesh, e); O.primitive_torus_add(major_radius=.25, minor_radius=.03, major_segments=96, location=(0, 0, -.03)); add(bpy.context.object, chrome, e)
        O.primitive_cone_add(vertices=96, radius1=.155, radius2=.25, depth=.34, location=(0, 0, -.22)); add(bpy.context.object, metal, e)
    O.primitive_cylinder_add(vertices=96, radius=.15, depth=3.6, location=(0, 0, -2.0)); add(bpy.context.object, black, e, .02)
    if ci is not None:
        O.primitive_cube_add(size=.62, location=(0, 0, -.86)); o = bpy.context.object; o.scale = (1, 1, .86); o.rotation_euler = (0, 0, math.radians(18 * (1 if ci % 2 else -1))); add(o, cubes[ci], e, .05)
    e.location = (x, y, z); e.rotation_euler = (math.radians(rot), math.radians(lean), 0); e.scale = (k, k, k)
mic(-1.52, .5, -.35, 20, -14, 'foam', 0, 0, 1.0); mic(-.78, -.1, -.12, 9, -16, 'mesh', 0, 1, 1.0); mic(0, .35, .12, -2, -14, 'foam', 1, 3, 1.06); mic(.74, -.2, -.20, -9, -16, 'mesh', 0, 2, 1.0); mic(1.5, .45, -.30, -19, -14, 'foam', 2, 4, 1.02)
mic(-1.15, 1.3, .22, 12, -12, 'foam', 3, None, .9); mic(1.1, 1.3, .18, -12, -12, 'mesh', 0, None, .9)
def area(loc, e, size, col):
    d = bpy.data.lights.new('a', 'AREA'); d.energy = e; d.size = size; d.color = col; q = bpy.data.objects.new('a', d); q.location = loc; q.rotation_euler = (Vector((0, 0, -.6)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(q)
area((-4, -4.5, 4), 420, 1.6, (1, .95, .88)); area((4.5, 3, 3.2), 520, 1.4, (.75, .85, 1)); area((-4.5, 3.5, 2.5), 330, 1.2, (1, .8, .65)); area((2, -5, .5), 60, 3, (.8, .88, 1))
cd = bpy.data.cameras.new('c'); cd.lens = 62; cd.dof.use_dof = True; cd.dof.focus_distance = 8.2; cd.dof.aperture_fstop = 1.1; c = bpy.data.objects.new('c', cd); s.collection.objects.link(c); s.camera = c
c.location = (0, -8.2, .25); c.rotation_euler = (math.radians(86), 0, 0)
s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.filepath = out; bpy.ops.render.render(write_still=True)
