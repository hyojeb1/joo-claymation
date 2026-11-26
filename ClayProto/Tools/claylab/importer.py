import os

import unreal

from claylab import paths

eal = unreal.EditorAssetLibrary
asset_tools = unreal.AssetToolsHelpers.get_asset_tools()


def _legacy_fbx_task(source, dest_dir, options):
    task = unreal.AssetImportTask()
    task.filename = source
    task.destination_path = dest_dir
    task.replace_existing = True
    task.automated = True
    task.save = True
    task.options = options
    return task


def _import(tasks):
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    unreal.SystemLibrary.execute_console_command(world, "Interchange.FeatureFlags.Import.FBX 0")
    try:
        asset_tools.import_asset_tasks(tasks)
    finally:
        unreal.SystemLibrary.execute_console_command(world, "Interchange.FeatureFlags.Import.FBX 1")
    return [p for t in tasks for p in t.imported_object_paths]


def import_dumbo():
    src = paths.DUMBO_SOURCE_DIR
    mesh_ui = unreal.FbxImportUI()
    mesh_ui.import_mesh = True
    mesh_ui.import_as_skeletal = True
    mesh_ui.import_animations = False
    mesh_ui.import_materials = False
    mesh_ui.import_textures = False
    mesh_ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_SKELETAL_MESH
    imported = _import([_legacy_fbx_task(os.path.join(src, "Dumbo.fbx"), paths.DUMBO_DIR, mesh_ui)])
    mesh = unreal.load_asset(paths.SKM_DUMBO)
    if mesh is None:
        raise RuntimeError(f"skeletal mesh not at {paths.SKM_DUMBO}; imported: {imported}")

    anim_ui = unreal.FbxImportUI()
    anim_ui.import_mesh = False
    anim_ui.import_animations = True
    anim_ui.import_materials = False
    anim_ui.import_textures = False
    anim_ui.mesh_type_to_import = unreal.FBXImportType.FBXIT_ANIMATION
    anim_ui.skeleton = mesh.skeleton
    if eal.does_asset_exist(paths.ANIM_DUMBO_EAR_FLAP):
        eal.delete_asset(paths.ANIM_DUMBO_EAR_FLAP)
    imported += _import([_legacy_fbx_task(os.path.join(src, "Dumbo_EarFlap.fbx"), paths.DUMBO_DIR, anim_ui)])
    eal.save_directory(paths.DUMBO_DIR, only_if_is_dirty=False, recursive=True)
    if not unreal.load_asset(paths.SKM_DUMBO).skeleton:
        raise RuntimeError("Dumbo skeleton missing after import")
    if not unreal.load_asset(paths.ANIM_DUMBO_EAR_FLAP).get_editor_property("skeleton"):
        raise RuntimeError("Dumbo_EarFlap imported without a skeleton")
    return imported


def import_static(source, dest_dir, name):
    task = unreal.AssetImportTask()
    task.filename = source
    task.destination_path = dest_dir
    task.destination_name = name
    task.replace_existing = True
    task.automated = True
    task.save = True
    asset_tools.import_asset_tasks([task])
    meshes = [p for p in task.imported_object_paths if isinstance(unreal.load_asset(p), unreal.StaticMesh)]
    if not meshes:
        raise RuntimeError(f"no static mesh imported from {source}: {list(task.imported_object_paths)}")
    return meshes


def import_props():
    out = {}
    for key, rel, dest, name in (("rock", ("Rock_07", "rock_07_1k.fbx"), paths.PROPS_DIR, "SM_Rock07"),
                                 ("column", ("Column", "column.glb"), paths.PROPS_DIR, "SM_Column")):
        out[key] = import_static(os.path.join(paths.MODELS_SOURCE_DIR, *rel), dest, name)
    return out
