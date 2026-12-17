"""Reference-matched 3D meadow scene for DRUnibobKid. Renders real animated Blender frames."""
import bpy, math, random, sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
out=Path(args[args.index("--out")+1]) if "--out" in args else Path("output/reference-3d")
frames=out/"frames"; frames.mkdir(parents=True,exist_ok=True)
random.seed(21)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
if hasattr(s,"eevee"): s.eevee.taa_render_samples=16
s.render.resolution_x=960; s.render.resolution_y=540; s.render.resolution_percentage=65
s.render.fps=24; s.frame_start=1; s.frame_end=192
s.render.image_settings.file_format="PNG"; s.render.filepath=str(frames/"frame_")
s.view_settings.view_transform="Standard"
try: s.view_settings.look="Medium High Contrast"
except Exception: pass
s.world.color=(.55,.66,.78)
def mat(n,c,r=.8,metal=0):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.roughness=r; m.metallic=metal; return m
def ico(n,p,sc,m,sub=2):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1,location=p); o=bpy.context.object; o.name=n; o.scale=sc; o.data.materials.append(m); return o
def cube(n,p,sc,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p); o=bpy.context.object; o.name=n; o.dimensions=sc; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(m); return o
def cyl(n,p,r,d,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=r,depth=d,location=p); o=bpy.context.object; o.name=n; o.data.materials.append(m); return o
meadow=mat("velvety sage meadow",(.34,.52,.34)); sunmeadow=mat("sunlit meadow",(.53,.66,.42))
far=mat("misty blue mountains",(.61,.72,.75)); mid=mat("blue green mountains",(.43,.61,.70)); pine=mat("pine foothills",(.22,.42,.34))
bark=mat("warm bark",(.25,.19,.14)); leaves=[mat("canopy sage",(.30,.49,.35)),mat("canopy sunlight",(.55,.67,.43)),mat("canopy soft green",(.43,.60,.48))]
water=mat("turquoise stream",(.20,.53,.60),.22,.18); stone=mat("river stones",(.39,.48,.47))
grassm=[mat("grass sage",(.40,.58,.32)),mat("grass gold",(.69,.70,.40)),mat("grass pale",(.62,.70,.49))]
flower=mat("cream wildflowers",(.96,.89,.69))
cube("meadow ground",(0,2,-.45),(48,42,.8),meadow)
for i in range(14):
 x=random.uniform(-13,13); y=random.uniform(0,13)
 ico("rolling meadow hill",(x,y,-.15),(random.uniform(2,5),random.uniform(2,4),random.uniform(.25,.65)),sunmeadow if i%3==0 else meadow,3)
for y,m,sc in [(17,far,(4.5,1,2.7)),(19,mid,(5,1.1,3.4)),(22,pine,(6,1.4,2.6))]:
 for x in [-12,-6,0,6,12]:
  h=ico("layered mountain ridge",(x+random.uniform(-1,1),y,1.2),(sc[0]*random.uniform(.72,1.15),sc[1],sc[2]*random.uniform(.7,1.25)),m,2); h.rotation_euler[1]=random.uniform(-.12,.12)
# Meandering water ribbon
verts=[]; faces=[]; rows=36
for i in range(rows):
 y=-9+i*.62; cx=1.2+1.5*math.sin(i*.17); w=1.15+.35*math.sin(i*.31)
 for side in [-1,1]: verts.append((cx+side*w,y,-.02+.025*math.sin(i*.8+side)))
for i in range(rows-1): a=i*2; faces.append((a,a+1,a+3,a+2))
mesh=bpy.data.meshes.new("stream mesh"); mesh.from_pydata(verts,[],faces); mesh.materials.append(water)
stream=bpy.data.objects.new("winding clear stream",mesh); s.collection.objects.link(stream)
stream.modifiers.new("water thickness","SOLIDIFY").thickness=.06
water.use_nodes=True; nt=water.node_tree; bs=nt.nodes.get("Principled BSDF")
noise=nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value=5
bump=nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=.12; bump.inputs["Distance"].default_value=.08
nt.links.new(noise.outputs["Fac"],bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"],bs.inputs["Normal"])
mapping=nt.nodes.new("ShaderNodeVectorMath"); mapping.operation="ADD"; tc=nt.nodes.new("ShaderNodeTexCoord")
nt.links.new(tc.outputs["Generated"],mapping.inputs[0]); nt.links.new(mapping.outputs["Vector"],noise.inputs["Vector"])
for f,v in [(1,0),(96,1.2),(192,2.4)]: mapping.inputs[1].default_value=(0,v,0); mapping.inputs[1].keyframe_insert(data_path="default_value",frame=f)
for i in range(62):
 y=random.uniform(-8,13); cx=1.2+1.5*math.sin(((y+9)/.62)*.17); x=cx+random.choice([-1,1])*random.uniform(1.1,2)
 p=ico("smooth stream pebble",(x,y,.02),(random.uniform(.12,.35),random.uniform(.16,.42),random.uniform(.07,.16)),stone)
 p.rotation_euler[2]=random.random()*math.tau
# Framing trees with clustered 3D foliage
for x,y,h in [(-8,4,5),(-10,10,6),(8,5,5.5),(10,11,6.5),(-6,15,5),(7,16,5)]:
 cyl("tree trunk",(x,y,h*.42),.22,h*.84,bark)
 for j in range(6): ico("rounded leafy canopy",(x+random.uniform(-.9,.9),y+random.uniform(-.5,.5),h+random.uniform(-.2,1.1)),(random.uniform(.9,1.5),random.uniform(.8,1.25),random.uniform(.8,1.35)),random.choice(leaves))
# Animated grass blades with swaying keyframes
for i in range(190):
 x=random.uniform(-12,13); y=random.uniform(-8,10); cx=1.2+1.5*math.sin(((y+9)/.62)*.17)
 if abs(x-cx)<1.65: continue
 h=random.uniform(.22,.75); w=random.uniform(.035,.075)
 bpy.ops.mesh.primitive_cone_add(vertices=5,radius1=w,radius2=0,depth=h,location=(x,y,h/2-.02))
 o=bpy.context.object; o.name="individual wind-swayed grass blade"; o.data.materials.append(random.choice(grassm))
 for f,a in [(1,-.04),(48,.07),(96,-.06),(144,.06),(192,-.04)]:
  o.rotation_euler[1]=a+random.uniform(-.01,.01); o.keyframe_insert(data_path="rotation_euler",frame=f)
for i in range(34):
 x=random.uniform(-11,12); y=random.uniform(-7,9); cx=1.2+1.5*math.sin(((y+9)/.62)*.17)
 if abs(x-cx)>2: ico("tiny meadow flower",(x,y,.16),(.07,.07,.045),flower,1)
# Drifting low morning mist
mist=mat("pale morning mist",(.78,.86,.85))
for x,y in [(-4,13),(4,15),(-8,18)]:
 o=ico("soft mist bank",(x,y,1.5),(3.5,.45,.35),mist)
 for f,dx in [(1,-.35),(96,.25),(192,-.35)]: o.location.x=x+dx; o.keyframe_insert(data_path="location",frame=f)
# Sun and large fill for soft cinematic light
bpy.ops.object.light_add(type="SUN",location=(-5,-4,12)); sun=bpy.context.object; sun.data.energy=1.6; sun.rotation_euler=(math.radians(25),math.radians(-28),math.radians(-25))
bpy.ops.object.light_add(type="AREA",location=(0,-5,8)); fill=bpy.context.object; fill.data.energy=850; fill.data.shape="DISK"; fill.data.size=9
# Slow landscape dolly camera
bpy.ops.object.camera_add(location=(10,-19,7)); cam=bpy.context.object; s.camera=cam; cam.data.lens=42
target=Vector((0,5,2.1))
def aim(o,p): o.rotation_euler=(Vector(p)-o.location).to_track_quat("-Z","Y").to_euler()
for f,loc in [(1,(10,-19,7)),(64,(8.8,-17.5,6.5)),(128,(7.5,-16,6)),(192,(6.5,-14.8,5.7))]:
 cam.location=loc; aim(cam,target); cam.keyframe_insert(data_path="location",frame=f); cam.keyframe_insert(data_path="rotation_euler",frame=f)
cam.data.dof.use_dof=True; cam.data.dof.focus_distance=22; cam.data.dof.aperture_fstop=9
for o in s.objects:
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for k in fc.keyframe_points: k.interpolation="BEZIER"
bpy.ops.wm.save_as_mainfile(filepath=str(out/"reference-meadow.blend"))
bpy.ops.render.render(animation=True)
print("REFERENCE_3D_RENDER_COMPLETE",str(frames))
