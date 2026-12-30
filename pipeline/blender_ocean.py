"""Real-looking water in Blender Cycles (CPU). blender -b --python ocean.py -- out_prefix first last width height samples"""
import bpy, sys, math
out,f0,f1,w,h,spp=sys.argv[sys.argv.index('--')+1:]; f0,f1,w,h,spp=map(int,(f0,f1,w,h,spp))
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=spp; s.cycles.use_adaptive_sampling=True; s.cycles.max_bounces=5; s.render.use_persistent_data=True
try: s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'
except Exception as e: print('NO DENOISER',e); s.cycles.use_denoising=False
s.render.resolution_x=w; s.render.resolution_y=h; s.render.fps=30; s.view_settings.view_transform='Filmic'; s.view_settings.look='Medium High Contrast'; s.view_settings.exposure=-2.7
W=bpy.data.worlds.new('w'); s.world=W; W.use_nodes=True; sk=W.node_tree.nodes.new('ShaderNodeTexSky'); sk.sky_type='NISHITA'; sk.sun_elevation=math.radians(4); sk.sun_rotation=math.radians(8); sk.sun_size=math.radians(1.2); sk.dust_density=3.5
W.node_tree.links.new(sk.outputs[0],W.node_tree.nodes['Background'].inputs[0]); W.node_tree.nodes['Background'].inputs[1].default_value=.35
bpy.ops.mesh.primitive_plane_add(size=1); o=bpy.context.object; m=o.modifiers.new('o','OCEAN'); m.geometry_mode='GENERATE'; m.repeat_x=m.repeat_y=5; m.resolution=m.viewport_resolution=17; m.spatial_size=70; m.wave_scale=1.9; m.choppiness=1.15; m.wind_velocity=11; m.wave_alignment=.35; m.random_seed=4; m.use_foam=True; m.foam_layer_name='foam'; m.foam_coverage=-.35
o.location=(-150,-60,0)
m.time=0; m.keyframe_insert('time',frame=0); m.time=8; m.keyframe_insert('time',frame=240)
for c in o.animation_data.action.fcurves:
    for k in c.keyframe_points: k.interpolation='LINEAR'
M=bpy.data.materials.new('water'); M.use_nodes=True; n=M.node_tree.nodes; l=M.node_tree.links; b=n['Principled BSDF']; b.inputs['Base Color'].default_value=(.003,.03,.045,1); b.inputs['Roughness'].default_value=.06; b.inputs['IOR'].default_value=1.33
fa=n.new('ShaderNodeAttribute'); fa.attribute_name='foam'; fm=n.new('ShaderNodeBsdfDiffuse'); fm.inputs[0].default_value=(.75,.8,.82,1); no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=3; no.inputs['Detail'].default_value=8; mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mx=n.new('ShaderNodeMixShader')
tc=n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Object'],no.inputs['Vector']); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.05; l.new(no.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
l.new(fa.outputs['Fac'],mu.inputs[0]); l.new(no.outputs[0],mu.inputs[1]); l.new(mu.outputs[0],mx.inputs[0]); l.new(b.outputs[0],mx.inputs[1]); l.new(fm.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],n['Material Output'].inputs[0]); o.data.materials.append(M)
cd=bpy.data.cameras.new('c'); cd.lens=30; cd.clip_end=5000; c=bpy.data.objects.new('c',cd); s.collection.objects.link(c); s.camera=c
for f,y,z in ((0,-40,3.4),(240,-22,2.6)): c.location=(0,y,z); c.rotation_euler=(math.radians(88),0,0); c.keyframe_insert('location',frame=f); c.keyframe_insert('rotation_euler',frame=f)
s.frame_start=f0; s.frame_end=f1; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95; s.render.filepath=out; bpy.ops.render.render(animation=True)
