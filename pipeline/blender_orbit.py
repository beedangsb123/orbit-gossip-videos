"""blender_orbit.py (2027-01-02) - round Jupiter, three real moons on a glowing orbit. b/bin/python orbit.py out.png size samples"""
import bpy,sys,math,os
import numpy as np
from mathutils import Vector
out,S,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); D=os.getcwd()+'/'
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'
s.render.resolution_x=s.render.resolution_y=S; s.render.film_transparent=True; s.view_settings.view_transform='Standard'
s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs[0].default_value=(.05,.06,.10,1)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=8,radius=1); o=bpy.context.object; me=o.data; N=len(me.vertices); c=np.empty(N*3); me.vertices.foreach_get('co',c); c=c.reshape(-1,3)
base=c.copy(); me.vertices.foreach_set('co',c.ravel()); L=me.attributes.new('dir','FLOAT_VECTOR','POINT'); L.data.foreach_set('vector',base.ravel()); me.update(); bpy.ops.object.shade_smooth(); o.scale=(1.36,)*3
M=bpy.data.materials.new('j'); M.use_nodes=True; n,l=M.node_tree.nodes,M.node_tree.links; P=n['Principled BSDF']; P.inputs['Roughness'].default_value=.62; P.inputs['Specular IOR Level'].default_value=.25
at=n.new('ShaderNodeAttribute'); at.attribute_name='dir'; mp=n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(math.radians(12),math.radians(-9),math.radians(-38)); e=n.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(D+'jup2.png'); e.interpolation='Cubic'
l.new(at.outputs['Vector'],mp.inputs['Vector']); l.new(mp.outputs[0],e.inputs[0]); l.new(e.outputs[0],P.inputs['Base Color'])
fr=n.new('ShaderNodeLayerWeight'); fr.inputs[0].default_value=.22; mx=n.new('ShaderNodeMath'); mx.operation='MULTIPLY'; mx.inputs[1].default_value=.55; l.new(fr.outputs['Fresnel'],mx.inputs[0]); l.new(mx.outputs[0],P.inputs['Emission Strength']); P.inputs['Emission Color'].default_value=(1,.55,.28,1); me.materials.append(M)
def moon(x,z,r,img,gain):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=128,ring_count=64,location=(x,-1.62,z)); q=bpy.context.object; bpy.ops.object.shade_smooth()
    m=bpy.data.materials.new('m'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; p=n['Principled BSDF']; p.inputs['Roughness'].default_value=.8; p.inputs['Specular IOR Level'].default_value=.1
    tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(math.radians(-90),0,0); k=.5/r*.955; mp.inputs['Scale'].default_value=(k,k,k); mp.inputs['Location'].default_value=(.5,.5,0)
    t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(D+img); t.extension='EXTEND'; l.new(tc.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],t.inputs[0]); l.new(t.outputs[0],p.inputs['Base Color']); l.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=gain; q.data.materials.append(m)
RZ=float(sys.argv[4]) if len(sys.argv)>4 else -38
mp_=M.node_tree.nodes['Mapping']; mp_.inputs['Rotation'].default_value[2]=math.radians(RZ)
R=1.86; tilt=math.radians(17); roll=math.radians(-15)      # orbit: seen slightly from above, leaning
from mathutils import Matrix
T=Matrix.Rotation(roll,4,'Y')@Matrix.Rotation(tilt,4,'X')
bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=.020,major_segments=256,minor_segments=16); q=bpy.context.object; q.matrix_world=T
g=bpy.data.materials.new('g'); g.use_nodes=True; p=g.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value=(1,.72,.25,1); p.inputs['Emission Strength'].default_value=2.2; p.inputs['Base Color'].default_value=(1,.7,.3,1); q.data.materials.append(g)
def om(deg,r,img,gain):
    v=T@Vector((R*math.sin(math.radians(deg)),-R*math.cos(math.radians(deg)),0)); moon(v.x,v.z,r,img,gain); bpy.context.object.location=v
om(-25,.215,'io_d.png',.8); om(-1,.255,'eu_d.png',1.0); om(25,.30,'ga_d.png',1.0)
def sun(e,c,v,a): L=bpy.data.lights.new('s','SUN'); L.energy=e; L.color=c; L.angle=math.radians(a); q=bpy.data.objects.new('s',L); q.rotation_euler=(-Vector(v)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(q)
sun(2.9,(1,.95,.88),(-1.0,-1.5,1.15),3); sun(1.5,(.35,.55,1),(1.6,.9,-.3),8)
cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=4.0; C=bpy.data.objects.new('c',cd); C.location=(0,-10,0); C.rotation_euler=(math.radians(90),0,0); s.collection.objects.link(C); s.camera=C
s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.render.filepath=out; bpy.ops.render.render(write_still=True)
