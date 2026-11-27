import math
from collections import namedtuple

import unreal

from claylab import paths

eal = unreal.EditorAssetLibrary
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)

RIG_TAGS = (paths.TAG_RIG, paths.TAG_CHAR, paths.TAG_CAPTURE)


def open_clean_map(map_path):
    if eal.does_asset_exist(map_path):
        load_map(map_path)
    else:
        levels.new_level(map_path)
    for a in actors.get_all_level_actors():
        if any(a.actor_has_tag(t) for t in RIG_TAGS) or a.get_actor_label() == paths.ACTOR_CAPTURE:
            actors.destroy_actor(a)


def load_map(map_path):
    if not levels.load_level(map_path):
        raise RuntimeError(f"load_level failed: {map_path}")


def find(label):
    for a in actors.get_all_level_actors():
        if a.get_actor_label() == label:
            return a
    raise LookupError(f"no actor labelled {label!r} in {unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name()}")


def look_at(src, dst):
    return unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*src), unreal.Vector(*dst))


def spawn(cls_or_obj, loc, rot=(0, 0, 0), label=None, tag=paths.TAG_RIG):
    location = unreal.Vector(*loc)
    rotation = unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2])
    if isinstance(cls_or_obj, unreal.Object) and not isinstance(cls_or_obj, unreal.Class):
        a = actors.spawn_actor_from_object(cls_or_obj, location, rotation)
    else:
        a = actors.spawn_actor_from_class(cls_or_obj, location, rotation)
    a.tags = [tag]
    if label:
        a.set_actor_label(label)
    return a


def mesh_actor(mesh_path, loc, scale, mat, label, rot=(0, 0, 0), bounce=True):
    a = spawn(unreal.load_asset(mesh_path), loc, rot, label)
    a.set_actor_scale3d(unreal.Vector(*scale))
    c = a.static_mesh_component
    for i in range(c.get_num_materials()):
        c.set_material(i, mat)
    c.set_lighting_channels(True, bounce, False)
    return a


def rect_light(label, loc, target, intensity, color, w, h):
    r = look_at(loc, target)
    a = spawn(unreal.RectLight, loc, (r.roll, r.pitch, r.yaw), label)
    c = a.rect_light_component
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_intensity(intensity)
    c.set_light_color(unreal.LinearColor(*color, 1.0))
    c.set_editor_property("source_width", w)
    c.set_editor_property("source_height", h)
    c.set_editor_property("attenuation_radius", 2000.0)
    return a


def cine_camera(label, loc, target, tag=paths.TAG_RIG, focal_mm=50.0):
    a = spawn(unreal.CineCameraActor, loc, label=label, tag=tag)
    a.set_actor_rotation(look_at(loc, target), False)
    cc = a.get_cine_camera_component()
    fb = cc.get_editor_property("filmback")
    fb.set_editor_property("sensor_width", 36.0)
    fb.set_editor_property("sensor_height", 20.25)
    cc.set_editor_property("filmback", fb)
    cc.set_editor_property("current_focal_length", focal_mm)
    fs = cc.get_editor_property("focus_settings")
    fs.set_editor_property("focus_method", unreal.CameraFocusMethod.DISABLE)
    cc.set_editor_property("focus_settings", fs)
    return a


def make_game_view(camera_label):
    find(camera_label).set_editor_property("auto_activate_for_player", unreal.AutoReceiveInput.PLAYER0)


def fixed_exposure(bias):
    ppv = spawn(unreal.PostProcessVolume, (0, 0, 0), label="Lab_PostProcess")
    ppv.set_editor_property("unbound", True)
    s = ppv.settings
    for k, v in (("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL),
                 ("auto_exposure_apply_physical_camera_exposure", False),
                 ("auto_exposure_bias", bias)):
        s.set_editor_property(f"override_{k}", True)
        s.set_editor_property(k, v)
    ppv.set_editor_property("settings", s)


def sphere_mesh(path=paths.SM_SPHERE, radius=50.0, steps_phi=96, steps_theta=192):
    if eal.does_asset_exist(path):
        return path
    dm = unreal.DynamicMesh()
    unreal.GeometryScript_Primitives.append_sphere_lat_long(
        dm, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(), radius, steps_phi, steps_theta,
        unreal.GeometryScriptPrimitiveOriginMode.CENTER)
    opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    opts.set_editor_property("enable_recompute_normals", False)
    opts.set_editor_property("enable_recompute_tangents", True)
    unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, opts)
    eal.save_asset(path)
    return path


def build_rig(mats):
    mesh_actor(paths.SM_PLANE, (-300, 0, 0), (24, 24, 1), mats.backdrop, "Lab_Floor", bounce=False)
    mesh_actor(paths.SM_PLANE, (300, 0, 300), (6, 12, 1), mats.backdrop, "Lab_Wall", rot=(0, 90, 0), bounce=False)
    rect_light("Light_Key", (-160, -420, 210), (0, 0, 40), 60.0, (1.0, 0.95, 0.88), 80, 80)
    rect_light("Light_Fill", (-380, 360, 140), (0, 0, 40), 8.0, (0.85, 0.9, 1.0), 200, 200)
    bounce = rect_light("Light_Bounce", (-260, 0, 5), (0, 0, 50), 4.0, (1.0, 0.8, 0.6), 300, 60)
    bounce.rect_light_component.set_lighting_channels(False, True, False)
    fixed_exposure(1.0)
    cine_camera(paths.CAM_LAB, (-760, 0, 170), (0, 0, 45))
    cine_camera(paths.CAM_LAB_CLOSE, (-200, -20, 80), (0, -170, 60))


def build_sphere_lab(mats, map_path=paths.MAP_SPHERE_LAB):
    open_clean_map(map_path)
    build_rig(mats)
    sphere = sphere_mesh()
    mesh_actor(sphere, (0, -170, 60), (1.2, 1.2, 1.2), mats.terracotta, paths.ACTOR_SPHERE)
    mesh_actor(sphere, (0, 0, 33), (1.3, 1.3, 0.66), mats.beige, "Clay_Squashed")
    mesh_actor(sphere, (0, 170, 70), (0.18, 0.75, 1.4), mats.green, "Clay_ThinEar", rot=(0, 0, 20))
    make_game_view(paths.CAM_LAB)
    levels.save_current_level()


CharacterSetup = namedtuple("CharacterSetup", "map_path mesh yaw pose_anim wide close")

MANNY = CharacterSetup(paths.MAP_CHAR_LAB, paths.SKM_MANNY, 45, paths.ANIM_WALK,
                       ((-520, 0, 110), (0, 0, 95)), ((-170, -60, 100), (0, 0, 85)))
DUMBO = CharacterSetup(paths.MAP_DUMBO_LAB, paths.SKM_DUMBO, 60, paths.ANIM_DUMBO_EAR_FLAP,
                       ((-620, 0, 140), (0, 0, 60)), ((-230, -90, 110), (0, 0, 70)))


def build_char_lab(mats, setup=MANNY):
    open_clean_map(setup.map_path)
    build_rig(mats)
    ch = spawn(unreal.SkeletalMeshActor, (0, 0, 0), (0, 0, setup.yaw), paths.ACTOR_CHAR, tag=paths.TAG_CHAR)
    c = ch.skeletal_mesh_component
    c.set_skeletal_mesh_asset(unreal.load_asset(setup.mesh))
    for i in range(c.get_num_materials()):
        c.set_material(i, mats.char_uv)
    c.set_lighting_channels(True, True, False)
    set_pose(setup.pose_anim, 0.0)
    cine_camera(paths.CAM_CHAR, *setup.wide, tag=paths.TAG_CHAR)
    cine_camera(paths.CAM_CHAR_CLOSE, *setup.close, tag=paths.TAG_CHAR)
    make_game_view(paths.CAM_CHAR)
    levels.save_current_level()


RENDER_LAGS_ONE_POSE_EVALUATION = 2


def set_pose(anim_path, t):
    c = find(paths.ACTOR_CHAR).skeletal_mesh_component
    c.set_update_animation_in_editor(True)
    anim = unreal.load_asset(anim_path)
    for _ in range(RENDER_LAGS_ONE_POSE_EVALUATION):
        c.override_animation_data(anim, True, False, t, 1.0)
        c.set_position(t, False)


def set_walk_pose(t):
    set_pose(paths.ANIM_WALK, t)


def bone_location(bone):
    return find(paths.ACTOR_CHAR).skeletal_mesh_component.get_socket_location(bone)


def joint_bend_degrees(parent, joint, child):
    a, b, c = (bone_location(n) for n in (parent, joint, child))
    u, v = b - a, c - b
    cos = u.dot(v) / max(u.length() * v.length(), 1e-6)
    return math.degrees(math.acos(max(-1.0, min(1.0, cos))))


def set_char_material(mi):
    c = find(paths.ACTOR_CHAR).skeletal_mesh_component
    for i in range(c.get_num_materials()):
        c.set_material(i, mi)


def translate_rig(dy):
    for a in actors.get_all_level_actors():
        if a.actor_has_tag(paths.TAG_RIG) or a.actor_has_tag(paths.TAG_CHAR):
            a.add_actor_world_offset(unreal.Vector(0, dy, 0), False, False)


def bake_clay_mesh(src_path, dst_path, tessellation=2, bulge=0.012, waves=2.5, nanite=False):
    gs = unreal
    src = unreal.load_asset(src_path)
    extent = src.get_bounds().box_extent
    size = max(extent.x, extent.y, extent.z)
    dm = unreal.DynamicMesh()
    dm, outcome = gs.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(
        src, dm, gs.GeometryScriptCopyMeshFromAssetOptions(), gs.GeometryScriptMeshReadLOD())
    if tessellation:
        gs.GeometryScript_MeshSubdivide.apply_pn_tessellation(dm, gs.GeometryScriptPNTessellateOptions(), tessellation)
    opts = gs.GeometryScriptPerlinNoiseOptions()
    layer = opts.base_layer
    layer.set_editor_property("magnitude", bulge * size)
    layer.set_editor_property("frequency", waves / size)
    opts.set_editor_property("base_layer", layer)
    opts.set_editor_property("apply_along_normal", True)
    gs.GeometryScript_MeshDeformers.apply_perlin_noise_to_mesh2(dm, gs.GeometryScriptMeshSelection(), opts)
    gs.GeometryScript_Normals.recompute_normals(dm, gs.GeometryScriptCalculateNormalsOptions())
    return save_static_mesh(dm, dst_path, nanite)


def save_static_mesh(dm, dst_path, nanite=False):
    if eal.does_asset_exist(dst_path):
        eal.delete_asset(dst_path)
    create = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    create.set_editor_property("enable_recompute_normals", False)
    create.set_editor_property("enable_recompute_tangents", True)
    unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, dst_path, create)
    if nanite:
        mesh = unreal.load_asset(dst_path)
        settings = mesh.get_editor_property("nanite_settings")
        settings.set_editor_property("enabled", True)
        settings.set_editor_property("fallback_target", unreal.NaniteFallbackTarget.PERCENT_TRIANGLES)
        settings.set_editor_property("fallback_percent_triangles", 1.0)
        unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).set_nanite_settings(mesh, settings, True)
    eal.save_asset(dst_path)
    return dst_path


P2_APPROACHES = ("A", "B", "C")
P2_CAMERAS = {"P2_Near": ((-110, -10, 85), (0, 10, 70)),
              "P2_Mid": ((-650, 0, 150), (40, 0, 60)),
              "P2_Far": ((-1500, 0, 260), (40, 0, 60))}
P2_PROPS = ((paths.SM_ROCK, (40, -185, 0), (3, 3, 3), "P2_Rock"),
            (paths.SM_SPHERE, (170, -60, 45), (0.9, 0.9, 0.9), "P2_Sphere"),
            (paths.SM_COLUMN, (60, 190, 0), (0.3, 0.3, 0.3), "P2_Column"))


def p2_map(approach):
    return f"{paths.ROOT}/Maps/L_P2_{approach}"


def build_phase2_lab(mats, approach):
    if approach not in P2_APPROACHES:
        raise ValueError(f"approach must be one of {P2_APPROACHES}")
    prop_mat = mats.p2_b if approach == "B" else mats.p2_a
    char_mat = {"A": mats.p2_a, "B": mats.p2_b, "C": mats.p2_c_char}[approach]
    open_clean_map(p2_map(approach))
    build_rig(mats)
    for mesh, loc, scale, label in P2_PROPS:
        mesh_actor(paths.baked(mesh) if approach == "C" else mesh, loc, scale, prop_mat, label)
    ch = spawn(unreal.SkeletalMeshActor, (0, 30, 0), (0, 0, DUMBO.yaw), paths.ACTOR_CHAR, tag=paths.TAG_CHAR)
    c = ch.skeletal_mesh_component
    c.set_skeletal_mesh_asset(unreal.load_asset(paths.SKM_DUMBO))
    for i in range(c.get_num_materials()):
        c.set_material(i, char_mat)
    c.set_lighting_channels(True, True, False)
    set_pose(paths.ANIM_DUMBO_EAR_FLAP, 0.5)
    for label, (loc, target) in P2_CAMERAS.items():
        cine_camera(label, loc, target, tag=paths.TAG_CHAR)
    make_game_view("P2_Mid")
    levels.save_current_level()


def _fly_set(mats):
    build_rig(mats)
    actors.destroy_actor(find("Lab_Wall"))
    sun = spawn(unreal.DirectionalLight, (0, 0, 500), (0, -40, 30), "Fly_Sun")
    sun.light_component.set_intensity(4.0)
    sun.light_component.set_light_color(unreal.LinearColor(1.0, 0.95, 0.88, 1.0))
    for i, x in enumerate(range(-900, 1201, 300)):
        for side in (-1, 1):
            mesh_actor(paths.baked(paths.SM_COLUMN), (x, side * 260, 0), (0.25, 0.25, 0.25), mats.p2_a,
                       f"Fly_Column_{i}_{'L' if side < 0 else 'R'}")


def build_fly_lab(mats, map_path=paths.MAP_DUMBO_FLY):
    open_clean_map(map_path)
    _fly_set(mats)
    flyer = spawn(unreal.ClayFlyerCharacter, (-600, 0, 150), label=paths.ACTOR_FLYER, tag=paths.TAG_CHAR)
    flyer.tags = [paths.TAG_CHAR, "StopMotion"]
    mesh = flyer.get_editor_property("mesh")
    mesh.set_skeletal_mesh_asset(unreal.load_asset(paths.SKM_DUMBO))
    for i in range(mesh.get_num_materials()):
        mesh.set_material(i, mats.p2_c_char)
    mesh.set_lighting_channels(True, True, False)
    flyer.set_editor_property("loop_animation", unreal.load_asset(paths.ANIM_DUMBO_EAR_FLAP))
    levels.save_current_level()


def build_cutscene_lab(mats, map_path=paths.MAP_DUMBO_CUTSCENE):
    open_clean_map(map_path)
    _fly_set(mats)
    dumbo = spawn(unreal.SkeletalMeshActor, (-600, 0, 90), (0, 0, -90), paths.ACTOR_CUT_DUMBO, tag=paths.TAG_CHAR)
    dumbo.tags = [paths.TAG_CHAR, "StopMotion"]
    c = dumbo.skeletal_mesh_component
    c.set_skeletal_mesh_asset(unreal.load_asset(paths.SKM_DUMBO))
    for i in range(c.get_num_materials()):
        c.set_material(i, mats.p2_c_char)
    c.set_lighting_channels(True, True, False)
    c.override_animation_data(unreal.load_asset(paths.ANIM_DUMBO_EAR_FLAP), True, True, 0.0, 1.0)
    cine_camera(paths.CAM_CUT, (-600, -520, 200), (-600, 0, 120), tag=paths.TAG_CHAR)
    levels.save_current_level()
    return dumbo, find(paths.CAM_CUT)
