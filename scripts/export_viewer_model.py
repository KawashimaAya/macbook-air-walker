"""Blender exporter: the detailed black-screen rig as a Z-up glTF asset."""

import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blender_scene import make_model

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
base, lid = make_model()
base.name = "base"
lid.name = "lid"
base["physics_body"] = "base"
lid["physics_body"] = "lid"
bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if obj.type == "FONT":
        obj.select_set(True)
if bpy.context.selected_objects:
    bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]
    bpy.ops.object.convert(target="MESH")
out = Path(__file__).resolve().parents[1] / "viewer/assets/macbook_black.glb"
bpy.ops.export_scene.gltf(
    filepath=str(out),
    export_format="GLB",
    export_yup=False,
    export_animations=False,
    export_extras=True,
    export_apply=True,
)
print("Exported black-screen visual rig:", out)
