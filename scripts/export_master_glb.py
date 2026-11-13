import bpy

bpy.ops.wm.open_mainfile(filepath="public/models/astra_concept_master.blend")

print("Exporting production GLB with Draco compression...")
bpy.ops.export_scene.gltf(
    filepath="public/models/astra_concept_master.glb",
    export_format='GLB',
    use_selection=False,
    export_apply=True,
    export_draco_mesh_compression_enable=True,
    export_draco_mesh_compression_level=7,
    export_vertex_color='MATERIAL',
    export_yup=True
)
print(">>> EXPORT astra_concept_master.glb COMPLETE <<<")

# Also copy to astra_floating_world.glb
import shutil
shutil.copyfile("public/models/astra_concept_master.glb", "public/models/astra_floating_world.glb")
print(">>> SYNCED TO astra_floating_world.glb <<<")
