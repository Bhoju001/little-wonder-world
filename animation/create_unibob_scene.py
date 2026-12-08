import bpy
import math
import os
import sys
from mathutils import Vector

# Mr. Unibob Kid: original procedural mascot and a short animated garden intro.
# Run: blender -b --python create_unibob_scene.py -- --output output/unibob-preview.mp4

def arg_value(flag, default):
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return args[args.index(flag) + 1] if flag in args else default

out_path = os.path.abspath(arg_value("--output", "output/unibob-preview.mp4"))
os.makedirs(os.path.dirname(out_path), exist_ok=True)
blend_path = os.path.splitext(out_path)[0] + ".blend"

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

def material(name, color, roughness=0.65):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    return mat

yellow = material("Unibob sunshine yellow", (1.0, 0.66, 0.12))
orange = material("Warm orange", (1.0, 0.32, 0.08))
cream = material("Eye whites", (1.0, 0.97, 0.85))
dark = material("Deep cocoa", (0.055, 0.035, 0.06))
blue = material("Little blue overalls", (0.08, 0.42, 0.78))
green = material("Soft grass", (0.22, 0.62, 0.30))
pink = material("Flower pink", (1.0, 0.25, 0.48))
sky = material("Sky backdrop", (0.40, 0.76, 0.98))
white = material("Cloud white", (1.0, 1.0, 1.0))

def smooth(obj):
    if obj.type == "MESH":
        for p in obj.data.polygons:
            p.use_smooth = True
    return obj

def uv(name, loc, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    return smooth(obj)

def cube(name, loc, scale, mat, bevel=0.2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Soft rounded edges", "BEVEL")
        mod.width = bevel
        mod.segments = 4
    return obj

def curve_line(name, points, bevel, mat):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = bevel
    curve.bevel_resolution = 4
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points)-1)
    for bp, point in zip(spline.bezier_points, points):
        bp.co = point
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj

# A friendly, original round mascot with a small tuft, expressive eyes and overalls.
body = uv("UNIBOB - golden soft body", (0, 0, 2.05), (1.05, 0.72, 1.22), yellow)
uv("Overall bib", (0, -0.60, 1.48), (0.62, 0.16, 0.48), blue)
uv("Overall button L", (-0.37, -0.73, 1.78), (0.075, 0.045, 0.075), cream)
uv("Overall button R", (0.37, -0.73, 1.78), (0.075, 0.045, 0.075), cream)
uv("Eye left", (-0.37, -0.655, 2.42), (0.22, 0.12, 0.29), cream)
uv("Eye right", (0.37, -0.655, 2.42), (0.22, 0.12, 0.29), cream)
uv("Pupil left", (-0.33, -0.765, 2.40), (0.105, 0.06, 0.16), dark)
uv("Pupil right", (0.41, -0.765, 2.40), (0.105, 0.06, 0.16), dark)
uv("Eye sparkle left", (-0.36, -0.82, 2.47), (0.035, 0.025, 0.05), white)
uv("Eye sparkle right", (0.38, -0.82, 2.47), (0.035, 0.025, 0.05), white)
smile = curve_line("Unibob happy smile", [(-0.22,-0.735,2.08),(0,-0.79,2.00),(0.22,-0.735,2.08)], 0.035, dark)
tuft = uv("Little orange hair tuft", (0.05, 0.0, 3.23), (0.20,0.18,0.28), orange)
left_arm = uv("Left waving arm", (-1.02,0,2.05), (0.20,0.22,0.58), yellow)
left_arm.rotation_euler[1] = -0.65
right_arm = uv("Right arm", (1.02,0,1.95), (0.20,0.22,0.52), yellow)
uv("Left hand", (-1.28,-0.02,2.42), (0.22,0.20,0.22), yellow)
uv("Right hand", (1.18,-0.02,1.55), (0.22,0.20,0.22), yellow)
uv("Left shoe", (-0.48,-0.03,0.68), (0.34,0.42,0.18), orange)
uv("Right shoe", (0.48,-0.03,0.68), (0.34,0.42,0.18), orange)

# Parent every mascot part to one invisible root so the whole character moves together.
character_parts = list(bpy.context.scene.objects)
bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0,0,0))
character_root = bpy.context.object
character_root.name = "UNIBOB - animation root"
for part in character_parts:
    world_matrix = part.matrix_world.copy()
    part.parent = character_root
    part.matrix_world = world_matrix

# Garden stage.
cube("Garden floor", (0,0,-0.05), (200,200,0.1), green, 0)
cube("Blue sky background", (0,5,5), (200,0.1,200), sky, 0)
for x in [-3.1, 3.0]:
    uv("Garden bush", (x,0.45,0.65), (0.9,0.6,0.75), green)
for x in [-3.5, 3.4, -2.5, 2.5]:
    stem = cube("Flower stem", (x,-0.1,0.75), (0.07,0.07,1.0), green, 0.03)
    uv("Flower centre", (x,-0.18,1.28), (0.16,0.12,0.16), orange)
    for i in range(5):
        a = i*2*math.pi/5
        uv("Flower petal", (x+0.22*math.cos(a),-0.18,1.28+0.22*math.sin(a)), (0.16,0.10,0.16), pink)
# Soft clouds in the distance.
for x,z in [(-3.4,4.6),(3.3,4.9)]:
    for dx,dz,s in [(-0.35,0,0.34),(0,0.15,0.42),(0.38,0,0.32)]:
        uv("Cloud puff", (x+dx,1.2,z+dz), (s,s*0.35,s*0.55), white)

# Camera and lighting.
bpy.ops.object.camera_add(location=(0,-10,3.1))
cam = bpy.context.object
cam.name = "Camera - Unibob intro"
target = Vector((0,0,1.9))
cam.rotation_euler = (target-cam.location).to_track_quat("-Z","Y").to_euler()
cam.data.type = "ORTHO"
cam.data.ortho_scale = 8.0
bpy.context.scene.camera = cam

bpy.ops.object.light_add(type="AREA", location=(-4,-5,8))
key = bpy.context.object
key.name = "Large softbox"
key.data.energy = 950
key.data.shape = "DISK"
key.data.size = 6
key.rotation_euler = (Vector((0,0,1.5))-key.location).to_track_quat("-Z","Y").to_euler()
bpy.ops.object.light_add(type="AREA", location=(4,1,5))
fill = bpy.context.object
fill.name = "Warm fill"
fill.data.energy = 500
fill.data.size = 5
fill.rotation_euler = (Vector((0,0,1.8))-fill.location).to_track_quat("-Z","Y").to_euler()

scene = bpy.context.scene
# Ubuntu Blender 5.0.1 exposes the Eevee engine as BLENDER_EEVEE.
# Fast headless preview mode uses Blender Workbench to avoid the very slow
# software-Eevee rendering observed on GitHub-hosted CPU runners. Set
# UNIBOB_FAST_PREVIEW=false only when a suitable GPU renderer is available.
if os.getenv("UNIBOB_FAST_PREVIEW", "true").lower() == "true":
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_shadows = True
    scene.display.shading.show_cavity = True
    scene.display.shading.cavity_type = "WORLD"
else:
    scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 96
scene.world.color = (0.35,0.35,0.35)
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "Medium High Contrast"
# Blender 5 no longer exposes video containers through ImageFormatSettings.
# Render numbered PNG frames; the workflow encodes them with FFmpeg.
frames_dir = os.path.splitext(out_path)[0] + "_frames"
os.makedirs(frames_dir, exist_ok=True)
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.filepath = os.path.join(frames_dir, "frame_")
scene.camera.data.lens = 50

# Friendly bob and waving motion.
for frame, z in [(1,0.0),(24,0.13),(48,0.0),(72,0.13),(96,0.0)]:
    character_root.location.z = z
    character_root.keyframe_insert(data_path="location", frame=frame)
for frame, angle in [(1,-0.65),(12,0.35),(24,-0.65),(36,0.35),(48,-0.65),(60,0.35),(72,-0.65),(84,0.35),(96,-0.65)]:
    left_arm.rotation_euler[1] = angle
    left_arm.keyframe_insert(data_path="rotation_euler", frame=frame)
scene.frame_set(1)

# Save editable scene and render a short 4-second preview.
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
bpy.ops.render.render(animation=True)
print("UNIBOB_RENDER_COMPLETE", out_path, blend_path)
