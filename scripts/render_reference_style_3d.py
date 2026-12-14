"""Render a short true-3D low-poly game-style DR Unibob Kid proof-of-style with Blender."""
import bpy, math, os
from mathutils import Vector
from pathlib import Path

OUT=Path("output/cinematic-preview"); OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE_NEXT'
scene.eevee.taa_render_samples=32
scene.render.resolution_x=720; scene.render.resolution_y=1280; scene.render.resolution_percentage=100
scene.render.fps=24
scene.frame_start=1; scene.frame_end=192
scene.world.color=(0.12,0.16,0.22)
scene.view_settings.view_transform='Standard'
scene.view_settings.look='Medium High Contrast'
def mat(name,color,rough=0.82):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.roughness=rough; return m
sand=mat('warm golden desert sand',(0.72,0.48,0.20)); sky=mat('sky blue',(0.22,0.52,0.78))
green=mat('cactus green',(0.08,0.34,0.16)); darkgreen=mat('cactus shadow',(0.04,0.22,0.10))
skin=mat('warm skin',(0.62,0.36,0.23)); hair=mat('dark brown hair',(0.045,0.035,0.03))
white=mat('ivory white shirt',(0.88,0.88,0.80)); blue=mat('deep blue trousers',(0.035,0.10,0.25))
black=mat('glasses and shoes',(0.012,0.015,0.02)); yellow=mat('bright yellow emblem',(1.0,0.65,0.02))
metal=mat('weathered dark steel',(0.12,0.15,0.16)); concrete=mat('pale concrete',(0.60,0.62,0.59))
orange=mat('fox orange',(0.78,0.25,0.045)); cream=mat('fox cream',(0.94,0.75,0.52))
def cube(name,loc,scale,ma,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(ma)
 if bevel:
  mod=o.modifiers.new('soft game bevel','BEVEL'); mod.width=bevel; mod.segments=1
  o.modifiers.new('weighted corner normals','WEIGHTED_NORMAL')
 return o
def ico(name,loc,scale,ma,sub=1):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1,location=loc); o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(ma); return o
def cyl(name,loc,radius,depth,ma,verts=12):
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=radius,depth=depth,location=loc); o=bpy.context.object; o.name=name; o.data.materials.append(ma); return o
# ground, distant dunes and blue sky backdrop
cube('endless sand',(0,0,-0.35),(80,80,0.6),sand)
for x,y,s in [(-9,13,1),(7,15,1.3),(0,19,1.5)]:
 ico('distant low-poly dune',(x,y,0.2),(6,3,1.1),mat('dune'+str(x),(0.55,0.39,0.22)),2)
# chain-link style fence: posts and rails
for x in range(-8,9,2):
 cube('fence post',(x,5,1.7),(0.12,0.12,3.4),metal)
for z in [0.45,1.4,2.35,3.25]: cube('fence rail',(0,5,z),(16,0.08,0.08),metal)
# wire grid
for x in [i/2 for i in range(-16,17)]:
 cube('fence mesh wire',(x,5,1.85),(0.018,0.035,2.8),concrete)
# cacti
for x,y in [(-5,1.5),(5,2.5)]:
 cyl('cactus trunk',(x,y,1.1),0.32,2.2,green,7)
 cube('cactus arm',(x+0.45,y,1.2),(0.8,0.28,0.25),green,0.08)
 cube('cactus arm upright',(x+0.78,y,1.55),(0.25,0.28,0.8),green,0.08)
# concrete road barriers
for x in [-3.4,3.8]:
 cube('road barrier',(x,0.4,0.48),(2.2,0.75,0.95),concrete,0.12)
# manhole
cyl('manhole rim',(0,-1.8,0.03),1.0,0.10,black,32)
cyl('manhole lid',(0,-1.8,0.10),0.86,0.10,metal,32)
for a in range(0,360,45):
 t=math.radians(a); cube('manhole grip',(math.cos(t)*0.48,-1.8+math.sin(t)*0.48,0.17),(0.16,0.05,0.025),concrete,0.01)
# character rooted near foreground
cx,cy=-0.8,-0.1
# legs and shoes
for side in [-1,1]:
 x=cx+side*0.23
 leg=cube('Arin blue trouser leg',(x,cy,0.95),(0.28,0.34,1.35),blue,0.06)
 shoe=cube('Arin dark shoe',(x,cy-0.20,0.20),(0.38,0.58,0.22),black,0.06)
# torso/head
cube('Arin white T-shirt',(cx,cy,2.05),(1.0,0.48,1.15),white,0.12)
ico('Arin neck',(cx,cy,2.68),(0.18,0.18,0.18),skin,2)
ico('Arin head',(cx,cy-0.02,3.05),(0.48,0.42,0.57),skin,2)
# hair cap and side locks
ico('Arin dark hair',(cx,cy+0.02,3.42),(0.50,0.43,0.28),hair,2)
for side in [-1,1]: ico('hair side',(cx+side*0.39,cy,3.22),(0.12,0.35,0.27),hair,1)
# black rectangular glasses frames
for side in [-1,1]:
 cube('glasses lens frame',(cx+side*0.19,cy-0.405,3.08),(0.30,0.06,0.20),black,0.025)
cube('glasses bridge',(cx,cy-0.44,3.08),(0.12,0.05,0.05),black)
# emblem on front of shirt (facing camera at -Y)
ico('yellow shirt emblem',(cx,cy-0.253,2.18),(0.22,0.035,0.22),yellow,2)
# radiation-like black tri-spoke mark
for a in [0,120,240]:
 t=math.radians(a); bar=cube('black emblem spoke',(cx+math.cos(t)*0.06,cy-0.292,2.18+math.sin(t)*0.06),(0.20,0.025,0.045),black,0.01); bar.rotation_euler[1]= -t
# arms and gloves
for side in [-1,1]:
 arm=cube('Arin sleeve and arm',(cx+side*0.62,cy,2.13),(0.28,0.34,0.82),skin,0.08); arm.rotation_euler[1]=side*0.18
 ico('Arin black glove',(cx+side*0.67,cy-0.02,1.68),(0.16,0.16,0.18),black,1)
# fox beside manhole, animated tail and bob
fox=ico('little orange fox',(1.55,-1.1,0.48),(0.48,0.30,0.34),orange,2)
ico('fox head',(1.88,-1.13,0.72),(0.27,0.25,0.27),orange,2)
for side in [-1,1]:
 ear=ico('fox pointed ear',(1.88+side*0.17,-1.1,0.99),(0.11,0.12,0.25),orange,1); ear.rotation_euler[1]=side*0.22
 ico('fox cream muzzle',(1.9,-1.36,0.65),(0.14,0.08,0.10),cream,1)
tail=ico('fox fluffy tail',(1.1,-0.95,0.55),(0.38,0.18,0.18),orange,1); tail.rotation_euler[1]=0.5
# fox tail wag
for f,rot in [(1,0.35),(48,-0.35),(96,0.35),(144,-0.35),(192,0.35)]:
 tail.rotation_euler[1]=rot; tail.keyframe_insert(data_path='rotation_euler',frame=f)
# character walking/looking motion with subtle body sway
body=bpy.data.objects.get('Arin white T-shirt')
for f,z in [(1,2.05),(48,2.12),(96,2.05),(144,2.12),(192,2.05)]:
 body.location.z=z; body.keyframe_insert(data_path='location',frame=f)
# camera target and animated cinematic dolly/orbit
target=Vector((0.1,0.3,1.7))
def point(obj,p): obj.rotation_euler=(Vector(p)-obj.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(7,-13,7))
cam=bpy.context.object; scene.camera=cam; cam.data.lens=42
for f,loc in [(1,(7,-13,7)),(72,(4,-11,5.8)),(144,(1.5,-9,4.8)),(192,(-1,-8,4.5))]:
 cam.location=loc; point(cam,target); cam.keyframe_insert(data_path='location',frame=f); cam.keyframe_insert(data_path='rotation_euler',frame=f)
# sun + soft fill
bpy.ops.object.light_add(type='SUN',location=(0,-5,10)); sun=bpy.context.object; sun.data.energy=2.2; sun.rotation_euler=(math.radians(25),math.radians(-25),math.radians(-25))
bpy.ops.object.light_add(type='AREA',location=(-4,-6,7)); fill=bpy.context.object; fill.data.energy=650; fill.data.shape='DISK'; fill.data.size=7; point(fill,(0,0,1.5))
scene.camera.data.dof.use_dof=True; scene.camera.data.dof.focus_distance=13; scene.camera.data.dof.aperture_fstop=8
scene.render.image_settings.file_format='PNG'
scene.render.filepath=str(OUT/'frame_')
scene.render.resolution_percentage=70
# render frames as PNG sequence; FFmpeg assembles MP4 in workflow
bpy.ops.render.render(animation=True)
print('Rendered frames to',OUT)
