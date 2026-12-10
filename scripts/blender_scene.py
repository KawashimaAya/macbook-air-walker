"""Build an original detailed Air-inspired visual rig and replay MuJoCo poses.

Run with Blender, not the project Python. No Blender rigid body simulation is
used: every robot pose comes directly from outputs/replay/trajectory.json.
"""

import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]


def material(name, color, metallic=0.0, roughness=0.4):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    node = m.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value = (*color, 1)
    node.inputs["Metallic"].default_value = metallic
    node.inputs["Roughness"].default_value = roughness
    return m


def rounded_box(name, location, size, radius, mat, parent=None, bevel=0.0003):
    hx, hy, hz = [v / 2 for v in size]
    radius = min(radius, hx - 0.00001, hy - 0.00001)
    outline = []
    for cx, cy, start in [
        (hx - radius, hy - radius, 0),
        (-hx + radius, hy - radius, 90),
        (-hx + radius, -hy + radius, 180),
        (hx - radius, -hy + radius, 270),
    ]:
        for i in range(9):
            a = math.radians(start + i * 90 / 8)
            outline.append((cx + radius * math.cos(a), cy + radius * math.sin(a)))
    n = len(outline)
    vertices = [(x, y, z) for z in [-hz, hz] for x, y in outline]
    faces = [tuple(reversed(range(n))), tuple(range(n, n * 2))]
    faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = location
    obj.data.materials.append(mat)
    for p in mesh.polygons:
        p.use_smooth = len(p.vertices) == 4
    if bevel:
        mod = obj.modifiers.new("Machined edge fillet", "BEVEL")
        mod.width = min(bevel, hz * 0.8)
        mod.segments = 3
        obj.modifiers.new("Weighted surface normals", "WEIGHTED_NORMAL")
    return obj


def cylinder(name, location, radius, depth, mat, parent=None, rotation=(0, 0, 0), vertices=48):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices, radius=radius, depth=depth, location=(0, 0, 0)
    )
    obj = bpy.context.object
    obj.name = name
    obj.parent = parent
    obj.location = location
    obj.rotation_euler = rotation
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth = len(p.vertices) == 4
    mod = obj.modifiers.new("Edge fillet", "BEVEL")
    mod.width = min(0.0003, depth / 4)
    mod.segments = 3
    obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return obj


def text(name, body, location, size, mat, parent=None, rotation=(0, 0, math.pi / 2)):
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = body
    curve.size = size
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.resolution_u = 4
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = location
    obj.rotation_euler = rotation
    obj.data.materials.append(mat)
    return obj


def empty(name):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.rotation_mode = "QUATERNION"
    return obj


def aim(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()


def area(name, position, power, size, color):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = power
    data.shape = "DISK"
    data.size = size
    data.color = color
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = position
    aim(obj, (0, 0, 0.05))
    return obj


def make_model():
    silver = material("Anodized aluminium / satin silver", (0.57, 0.61, 0.67), 0.88, 0.28)
    edge = material("Polished chamfer", (0.69, 0.73, 0.79), 0.93, 0.21)
    glass = material("Black display glass", (0.006, 0.009, 0.015), 0.12, 0.15)
    rubber = material("Rubber feet", (0.018, 0.021, 0.027), 0.0, 0.83)
    keymat = material("Keycap / graphite polymer", (0.018, 0.021, 0.026), 0.0, 0.42)
    lettering = material("Laser key legends", (0.72, 0.75, 0.79), 0.0, 0.7)
    seam = material("Recesses / seams", (0.038, 0.044, 0.054), 0.25, 0.4)
    pad = material("Glass trackpad", (0.50, 0.54, 0.60), 0.6, 0.33)
    camera_glass = material("Camera lens", (0.013, 0.030, 0.060), 0.4, 0.09)
    base, lid = empty("PHYSICS / BASE"), empty("PHYSICS / LID")
    rounded_box(
        "CNC aluminium unibody", (0, 0, 0), (0.215, 0.3041, 0.009), 0.011, silver, base, 0.00075
    )
    rounded_box(
        "Lower-case perimeter seam",
        (0, 0, -0.00435),
        (0.2138, 0.3028, 0.00038),
        0.0106,
        seam,
        base,
        0.00006,
    )
    rounded_box(
        "Bottom aluminium panel",
        (0, 0, -0.0046),
        (0.2128, 0.3018, 0.0005),
        0.0103,
        silver,
        base,
        0.00012,
    )
    rounded_box(
        "Precision keyboard recess",
        (-0.034, 0, 0.00455),
        (0.108, 0.272, 0.00045),
        0.004,
        seam,
        base,
        0.0001,
    )
    # ANSI-inspired staggered layout. Labels are original geometry, not decals.
    layouts = [
        ["esc"] + [f"F{i}" for i in range(1, 13)] + [""],
        ["`", "1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "-", "=", "delete"],
        ["tab", "Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P", "[", "]", "\\"],
        ["caps", "A", "S", "D", "F", "G", "H", "J", "K", "L", ";", "'", "return"],
        ["shift", "Z", "X", "C", "V", "B", "N", "M", ",", ".", "/", "shift"],
        ["fn", "ctrl", "opt", "cmd", "", "cmd", "opt", "<", "v", ">"],
    ]
    for row, labels in enumerate(layouts):
        x = -0.078 + row * 0.017
        weights = [1.0] * len(labels)
        if row == 1:
            weights[-1] = 1.7
        if row == 2:
            weights[0] = 1.5
            weights[-1] = 1.2
        if row == 3:
            weights[0] = 1.8
            weights[-1] = 1.9
        if row == 4:
            weights[0] = 2.3
            weights[-1] = 2.7
        if row == 5:
            weights = [1, 1, 1, 1.3, 5.3, 1.3, 1, 1, 1, 1]
        unit = 0.264 / sum(weights)
        cursor = -0.132
        for col, (label, weight) in enumerate(zip(labels, weights)):
            w = weight * unit - 0.0017
            y = cursor + weight * unit / 2
            cursor += weight * unit
            depth = 0.010 if row == 0 else 0.0146
            rounded_box(
                f"Key {row:02d}.{col:02d} {label}",
                (x, y, 0.00515),
                (depth, w, 0.0010),
                0.0014,
                keymat,
                base,
                0.00015,
            )
            if label:
                text(
                    f"Legend {row}.{col}",
                    label,
                    (x, y, 0.00569),
                    0.0020 if len(label) > 2 else 0.0026,
                    lettering,
                    base,
                )
    cylinder("Touch ID button", (-0.078, 0.123, 0.0058), 0.0042, 0.0002, keymat, base)
    rounded_box(
        "Trackpad precision seam",
        (0.063, 0, 0.00455),
        (0.0588, 0.1208, 0.00025),
        0.003,
        seam,
        base,
        0.00005,
    )
    rounded_box(
        "Glass Force Touch trackpad",
        (0.063, 0, 0.00475),
        (0.058, 0.120, 0.00028),
        0.0028,
        pad,
        base,
        0.00006,
    )
    rounded_box(
        "Front opening lip",
        (0.10742, 0, 0.0011),
        (0.0006, 0.035, 0.0022),
        0.0002,
        seam,
        base,
        0.00006,
    )
    # The ports are visual insets, not Boolean holes in the collision surrogate.
    for i, x in enumerate([-0.071, -0.048]):
        port = rounded_box(
            f"USB-C port {i + 1}",
            (x, -0.15205, 0.0001),
            (0.0088, 0.0029, 0.0003),
            0.0012,
            seam,
            base,
            0.00005,
        )
        port.rotation_euler = (math.pi / 2, 0, 0)
        pin = rounded_box(
            f"USB-C tongue {i + 1}",
            (x, -0.15225, 0.0001),
            (0.0065, 0.0007, 0.00012),
            0.0002,
            edge,
            base,
            0.00003,
        )
        pin.rotation_euler = (math.pi / 2, 0, 0)
    mag = rounded_box(
        "Magnetic charge port",
        (-0.094, -0.15205, 0),
        (0.0145, 0.0034, 0.0003),
        0.0015,
        seam,
        base,
        0.00005,
    )
    mag.rotation_euler = (math.pi / 2, 0, 0)
    for i in range(5):
        cylinder(
            "Charge contact",
            (-0.098 + i * 0.002, -0.15232, 0),
            0.00033,
            0.00012,
            edge,
            base,
            (math.pi / 2, 0, 0),
            16,
        )
    cylinder(
        "Headphone port", (-0.075, 0.15210, 0), 0.0018, 0.0003, seam, base, (math.pi / 2, 0, 0)
    )
    rounded_box(
        "Hinge vent recess", (-0.103, 0, 0.003), (0.0045, 0.238, 0.003), 0.0015, seam, base, 0.0002
    )
    for side in [-1, 1]:
        cylinder(
            "Hinge barrel",
            (-0.103, side * 0.110, 0.0059),
            0.0041,
            0.029,
            seam,
            base,
            (math.pi / 2, 0, 0),
        )
        cylinder(
            "Hinge end cap",
            (-0.103, side * 0.125, 0.0059),
            0.00415,
            0.0011,
            edge,
            base,
            (math.pi / 2, 0, 0),
        )
    for i, (x, y) in enumerate(
        [(-0.088, -0.131), (-0.088, 0.131), (0.088, -0.131), (0.088, 0.131)]
    ):
        cylinder(f"Rubber foot {i + 1}", (x, y, -0.005), 0.006, 0.003, rubber, base)
        cylinder(f"Foot inset {i + 1}", (x, y, -0.00651), 0.0038, 0.00003, seam, base)
    for i, (x, y) in enumerate(
        [
            (-0.096, -0.132),
            (-0.096, 0.132),
            (0.096, -0.132),
            (0.096, 0.132),
            (-0.096, -0.07),
            (-0.096, 0.07),
            (0.096, -0.07),
            (0.096, 0.07),
        ]
    ):
        cylinder(f"Pentalobe screw {i}", (x, y, -0.00491), 0.0011, 0.00008, seam, base, vertices=24)
        text(f"Screw slot {i}", "+", (x, y, -0.00496), 0.0014, edge, base, (math.pi, 0, 0))
    rounded_box(
        "Display aluminium enclosure",
        (0.104, 0, 0),
        (0.208, 0.3041, 0.004),
        0.009,
        silver,
        lid,
        0.00065,
    )
    rounded_box(
        "Display polished rim",
        (0.104, 0, -0.00205),
        (0.2055, 0.3015, 0.0003),
        0.0085,
        edge,
        lid,
        0.00008,
    )
    rounded_box(
        "Display black glass",
        (0.104, 0, -0.00225),
        (0.203, 0.299, 0.0003),
        0.008,
        glass,
        lid,
        0.00007,
    )
    screen_mat = material("Powered-off black glass", (0.002, 0.003, 0.005), 0.12, 0.14)
    # UV orientation: top of image is the display edge farthest from the hinge.
    verts = [
        (0.010, -0.144, -0.00244),
        (0.010, 0.144, -0.00244),
        (0.197, 0.144, -0.00244),
        (0.197, -0.144, -0.00244),
    ]
    mesh = bpy.data.meshes.new("LCD panel")
    mesh.from_pydata(verts, [], [(3, 2, 1, 0)])
    mesh.update()
    uv = mesh.uv_layers.new(name="Screen UV")
    mapping = {0: (0, 0), 1: (1, 0), 2: (1, 1), 3: (0, 1)}
    for loop in mesh.loops:
        uv.data[loop.index].uv = mapping[loop.vertex_index]
    obj = bpy.data.objects.new("Liquid Retina-inspired display", mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = lid
    obj.data.materials.append(screen_mat)
    rounded_box(
        "Camera notch", (0.1945, 0, -0.00262), (0.009, 0.032, 0.0002), 0.0025, glass, lid, 0.00005
    )
    cylinder("1080p camera lens", (0.195, 0, -0.00285), 0.0010, 0.00012, camera_glass, lid)
    cylinder(
        "Camera lens reflection",
        (0.1952, 0.00025, -0.00293),
        0.00029,
        0.00002,
        edge,
        lid,
        vertices=20,
    )
    return base, lid


def axis_line(name, a, b, mat, radius=0.0008):
    delta = Vector(b) - Vector(a)
    obj = cylinder(name, (Vector(a) + Vector(b)) / 2, radius, delta.length, mat)
    obj.rotation_euler = delta.to_track_quat("Z", "Y").to_euler()
    return obj


def setup_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "METERS"
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.resolution_percentage = 100
    scene.render.fps = 25
    scene.render.film_transparent = False
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.58, 0.66, 0.77, 1)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.22
    scene.view_settings.view_transform = "AgX"
    floor = material("Laboratory floor", (0.64, 0.67, 0.70), 0.05, 0.58)
    grid = material("Metrology grid", (0.37, 0.43, 0.49), 0.0, 0.68)
    bpy.ops.mesh.primitive_plane_add(size=200)
    bpy.context.object.name = "Stationary laboratory ground"
    bpy.context.object.data.materials.append(floor)
    for i in range(-8, 49):
        x = i * 0.125
        rounded_box("Floor x grid", (x, 0, 0.00006), (0.00024, 2, 0.00008), 0.00001, grid, bevel=0)
    for j in range(-7, 8):
        rounded_box(
            "Floor y grid", (2, j * 0.125, 0.00006), (8, 0.00024, 0.00008), 0.00001, grid, bevel=0
        )
    for i in range(0, 9):
        text(
            "World distance mark",
            f"{i * 0.5:.1f} m",
            (i * 0.5, -0.42, 0.00016),
            0.018,
            grid,
            rotation=(0, 0, math.pi / 2),
        )
    xmat = material("X axis / oxide red", (0.43, 0.12, 0.07), 0.1, 0.6)
    ymat = material("Y axis / sage green", (0.12, 0.32, 0.13), 0.1, 0.6)
    zmat = material("Z axis / steel blue", (0.10, 0.23, 0.44), 0.1, 0.6)
    axis_line("World X / metres", (-0.28, -0.36, 0.002), (4.2, -0.36, 0.002), xmat)
    axis_line("World Y / metres", (-0.28, -0.60, 0.002), (-0.28, 0.65, 0.002), ymat)
    axis_line("World Z / metres", (-0.28, -0.36, 0.002), (-0.28, -0.36, 0.60), zmat)
    for i in range(17):
        x = i * 0.25
        axis_line("X ruler tick", (x, -0.38, 0.002), (x, -0.34, 0.002), xmat, 0.0006)
        text("X ruler label", f"{x:.2f}", (x, -0.405, 0.001), 0.015, xmat, rotation=(0, 0, 0))
    for i in range(1, 7):
        z = i * 0.1
        axis_line("Z ruler tick", (-0.293, -0.36, z), (-0.267, -0.36, z), zmat, 0.0006)
    text("X axis title", "X / m", (4.25, -0.36, 0.015), 0.027, xmat, rotation=(0, 0, 0))
    text("Y axis title", "Y / m", (-0.28, 0.70, 0.015), 0.025, ymat, rotation=(0, 0, 0))
    text("Z axis title", "Z / m", (-0.28, -0.36, 0.65), 0.025, zmat, rotation=(math.pi / 2, 0, 0))
    area("Key softbox", (0.5, -0.5, 1.2), 48, 0.85, (0.89, 0.94, 1))
    area("Rim softbox", (-0.5, 0.25, 0.8), 55, 0.65, (1, 0.86, 0.69))
    area("Fill softbox", (0.3, 0.8, 0.6), 25, 0.8, (0.78, 0.86, 1))
    cam_data = bpy.data.cameras.new("Research camera")
    cam = bpy.data.objects.new("Research camera", cam_data)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    cam.data.lens = 42
    cam.data.clip_start = 0.005
    cam.data.clip_end = 300
    return scene, cam


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["build", "still", "animation"], default="still")
    p.add_argument("--width", type=int, default=1600)
    p.add_argument("--height", type=int, default=1000)
    p.add_argument("--samples", type=int, default=32)
    p.add_argument("--engine", choices=["CYCLES", "BLENDER_EEVEE_NEXT"], default="CYCLES")
    p.add_argument("--frames", type=int, default=400)
    args = p.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    scene, cam = setup_scene()
    base, lid = make_model()
    scene.cycles.samples = args.samples
    scene.render.engine = args.engine
    trajectory = json.loads((ROOT / "outputs/replay/trajectory.json").read_text())
    for frame, row in enumerate(trajectory[::2], 1):
        base.location = row["base_pos"]
        base.rotation_quaternion = row["base_quat"]
        lid.location = row["lid_pos"]
        lid.rotation_quaternion = row["lid_quat"]
        for obj in [base, lid]:
            obj.keyframe_insert(data_path="location", frame=frame)
            obj.keyframe_insert(data_path="rotation_quaternion", frame=frame)
        center = Vector((row["com"][0], row["com"][1], 0.10))
        cam.location = center + Vector((0.62, -0.82, 0.52))
        aim(cam, center)
        cam.keyframe_insert(data_path="location", frame=frame)
        cam.keyframe_insert(data_path="rotation_euler", frame=frame)
    for obj in [base, lid, cam]:
        if obj.animation_data:
            for fc in obj.animation_data.action.fcurves:
                for key in fc.keyframe_points:
                    key.interpolation = "LINEAR"
    scene.frame_start = 1
    scene.frame_end = min(args.frames, len(trajectory[::2]))
    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.height
    scene.frame_set(1)
    # Pack texture into the editable scene; no external absolute texture link.
    bpy.ops.file.pack_all()
    blend = ROOT / "models/macbook_air_detailed.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    manifest = {
        "blender": bpy.app.version_string,
        "objects": len(bpy.data.objects),
        "mesh_objects": sum(o.type == "MESH" for o in bpy.data.objects),
        "render_engine": args.engine,
        "samples": args.samples,
        "physics_source": "outputs/replay/trajectory.json",
        "frame_stride": 2,
        "fps": 25,
        "visual_only": True,
    }
    (ROOT / "models/visual_model_manifest.json").write_text(json.dumps(manifest, indent=2))
    if args.mode == "still":
        scene.render.filepath = str(ROOT / "media/detailed_model_hero.png")
        bpy.ops.render.render(write_still=True)
    elif args.mode == "animation":
        path = ROOT / "outputs/tmp/blender_frames"
        path.mkdir(parents=True, exist_ok=True)
        scene.render.filepath = str(path / "frame_")
        bpy.ops.render.render(animation=True)
    print(json.dumps(manifest), flush=True)


if __name__ == "__main__":
    main()
