import math

import unreal

from claylab import materials, paths, scene
from claylab.materials import (ANTI_TILE_DEGREES, ANTI_TILE_OFFSET, ANTI_TILE_SCALE, _rotate2, channel_mask, expr,
                               func_call, link, link_output, scalar, tex_object, tex_sample, vector)

levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)

REPEAT_MODES = ("none", "dual", "variation")
PLANES = (("x", "gb"), ("y", "rb"), ("z", "rg"))
F03 = materials.F03
CHAR_UV_TILING = 3.0
MACRO_NOISE_SCALE = 0.004
DUAL_MASK_NOISE_SCALE = 0.02
ENV_FINGERPRINT_STRENGTH = 3.0


def uv_cm_per_unit(skeletal_mesh_path):
    dm = unreal.DynamicMesh()
    unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(
        unreal.load_asset(skeletal_mesh_path), dm, unreal.GeometryScriptCopyMeshFromAssetOptions(),
        unreal.GeometryScriptMeshReadLOD())
    _, mesh_area, uv_area, *_ = unreal.GeometryScript_UVs.get_mesh_uv_size_info(dm, 0, unreal.GeometryScriptMeshSelection())
    return math.sqrt(mesh_area / uv_area)


def fingerprint_tile_cm():
    return uv_cm_per_unit(paths.SKM_DUMBO) / CHAR_UV_TILING


def _world_macro_noise(m, pos, scale, x, y):
    n = expr(m, unreal.MaterialExpressionNoise, x, y, scale=scale, levels=3,
             noise_function=unreal.NoiseFunction.NOISEFUNCTION_GRADIENT_TEX, output_min=-1.0, output_max=1.0)
    link(pos, "", n, "World Position")
    return n


def _triplanar_weights(m, x, y):
    n = expr(m, unreal.MaterialExpressionVertexNormalWS, x, y)
    a = expr(m, unreal.MaterialExpressionAbs, x + 150, y)
    link(n, "", a, "")
    p = expr(m, unreal.MaterialExpressionPower, x + 270, y, const_exponent=4.0)
    link(a, "", p, "Base")
    total = expr(m, unreal.MaterialExpressionDotProduct, x + 400, y + 60)
    link(p, "", total, "A")
    link(expr(m, unreal.MaterialExpressionConstant3Vector, x + 270, y + 120,
              constant=unreal.LinearColor(1, 1, 1, 0)), "", total, "B")
    w = expr(m, unreal.MaterialExpressionDivide, x + 530, y)
    link(p, "", w, "A")
    link(total, "", w, "B")
    return n, w


def _sample_xy(m, tex, uv, x, y):
    s = tex_sample(m, "FingerprintNormal", tex, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, x, y)
    link(uv, "", s, "UVs")
    rg = channel_mask(m, "rg", x + 200, y)
    link(s, "RGB", rg, "")
    return rg


def _plane_xy(m, mode, tex, uv, mask, x, y):
    if mode == "none":
        return _sample_xy(m, tex.normal, uv, x, y)
    if mode == "dual":
        a = _sample_xy(m, tex.normal, uv, x, y)
        rot = _rotate2(m, uv, "", ANTI_TILE_DEGREES, x - 400, y + 120)
        scaled = expr(m, unreal.MaterialExpressionMultiply, x - 200, y + 120, const_b=ANTI_TILE_SCALE)
        link(rot, "", scaled, "A")
        uv2 = expr(m, unreal.MaterialExpressionAdd, x - 100, y + 120)
        link(scaled, "", uv2, "A")
        link(expr(m, unreal.MaterialExpressionConstant2Vector, x - 200, y + 200,
                  r=ANTI_TILE_OFFSET[0], g=ANTI_TILE_OFFSET[1]), "", uv2, "B")
        b = _rotate2(m, _sample_xy(m, tex.normal, uv2, x, y + 120), "", -ANTI_TILE_DEGREES, x + 300, y + 120)
        return materials._lerp(m, a, "", b, "", mask, x + 550, y)
    tv = func_call(m, f"{F03}/Texturing/TextureVariation", x - 250, y)
    link(tex_object(m, "FingerprintHeightObj", tex.height, x - 500, y), "", tv, "Heightmap")
    link(uv, "", tv, "UVs")
    link(scalar(m, "VariationScale", 1.0, x - 500, y + 80, "Repetition"), "", tv, "Variation Scale")
    link(expr(m, unreal.MaterialExpressionConstant4Vector, x - 500, y + 140,
              constant=unreal.LinearColor(1, 0, 0, 0)), "", tv, "Mask Channel")
    for pin in ("Random Rotation and Scale", "Use Dither"):
        link(expr(m, unreal.MaterialExpressionStaticBool, x - 500, y + 200, value=False), "", tv, pin)
    return _sample_variation(m, tex.normal, tv, x, y)


def _sample_variation(m, tex, tv, x, y):
    s = tex_sample(m, "FingerprintNormal", tex, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, x, y)
    link(tv, "Shifted UVs", s, "UVs")
    s.set_editor_property("mip_value_mode", unreal.TextureMipValueMode.TMVM_DERIVATIVE)
    link(tv, "DDX", s, "DDX(UVs)")
    link(tv, "DDY", s, "DDY(UVs)")
    rg = channel_mask(m, "rg", x + 200, y)
    link(s, "RGB", rg, "")
    return rg


def _to_world(m, plane, xy, x, y):
    zero = expr(m, unreal.MaterialExpressionConstant, x, y + 60, r=0.0)
    if plane == "x":
        v = expr(m, unreal.MaterialExpressionAppendVector, x + 120, y)
        link(zero, "", v, "A")
        link(xy, "", v, "B")
        return v
    if plane == "z":
        v = expr(m, unreal.MaterialExpressionAppendVector, x + 120, y)
        link(xy, "", v, "A")
        link(zero, "", v, "B")
        return v
    r, g = channel_mask(m, "r", x, y), channel_mask(m, "g", x, y + 120)
    link(xy, "", r, "")
    link(xy, "", g, "")
    rz = expr(m, unreal.MaterialExpressionAppendVector, x + 120, y)
    link(r, "", rz, "A")
    link(zero, "", rz, "B")
    v = expr(m, unreal.MaterialExpressionAppendVector, x + 240, y)
    link(rz, "", v, "A")
    link(g, "", v, "B")
    return v


def build_clay_env_lite(tex, mode, tile_cm):
    if mode not in REPEAT_MODES:
        raise ValueError(f"mode must be one of {REPEAT_MODES}")
    m = materials._fresh_material(paths.env_material(mode))
    m.set_editor_property("tangent_space_normal", False)
    slab = expr(m, unreal.MaterialExpressionSubstrateSlabBSDF, -300, 0)

    world = expr(m, unreal.MaterialExpressionWorldPosition, -3200, 300)
    p = expr(m, unreal.MaterialExpressionDivide, -3000, 300)
    link(world, "", p, "A")
    link(scalar(m, "FingerprintTileCm", tile_cm, -3200, 400, "Fingerprint"), "", p, "B")
    vertex_normal, weights = _triplanar_weights(m, -3200, 1600)

    macro = _world_macro_noise(m, world, MACRO_NOISE_SCALE, -2800, -400)
    mask = None
    if mode == "dual":
        sharp = expr(m, unreal.MaterialExpressionMultiply, -2600, 900)
        link(_world_macro_noise(m, world, DUAL_MASK_NOISE_SCALE, -2800, 900), "", sharp, "A")
        link(scalar(m, "AntiTileContrast", 3.0, -2800, 1000, "Repetition"), "", sharp, "B")
        centred = expr(m, unreal.MaterialExpressionAdd, -2450, 900, const_b=0.5)
        link(sharp, "", centred, "A")
        mask = expr(m, unreal.MaterialExpressionSaturate, -2350, 900)
        link(centred, "", mask, "")

    detail = None
    for i, (plane, swizzle) in enumerate(PLANES):
        y = 200 + 500 * i
        uv = channel_mask(m, swizzle, -2700, y)
        link(p, "", uv, "")
        xy = _plane_xy(m, mode, tex, uv, mask, -1900, y)
        w = channel_mask(m, "rgb"[i], -1400, y + 200)
        link(weights, "", w, "")
        contrib = expr(m, unreal.MaterialExpressionMultiply, -1100, y)
        link(_to_world(m, plane, xy, -1350, y), "", contrib, "A")
        link(w, "", contrib, "B")
        if detail is None:
            detail = contrib
        else:
            s = expr(m, unreal.MaterialExpressionAdd, -950, y)
            link(detail, "", s, "A")
            link(contrib, "", s, "B")
            detail = s

    strength = scalar(m, "FingerprintStrength", ENV_FINGERPRINT_STRENGTH, -1100, 1700, "Fingerprint")
    scaled = expr(m, unreal.MaterialExpressionMultiply, -850, 1500)
    link(detail, "", scaled, "A")
    link(strength, "", scaled, "B")
    bent = expr(m, unreal.MaterialExpressionAdd, -700, 1500)
    link(vertex_normal, "", bent, "A")
    link(scaled, "", bent, "B")
    nrm = expr(m, unreal.MaterialExpressionNormalize, -550, 1500)
    link(bent, "", nrm, "")
    link(nrm, "", slab, "Normal")

    tint = expr(m, unreal.MaterialExpressionLinearInterpolate, -1100, -500)
    link(vector(m, "BaseColor", (0.50, 0.30, 0.17), -1400, -600), "", tint, "A")
    link(vector(m, "MacroTint", (0.42, 0.27, 0.18), -1400, -520), "", tint, "B")
    tint_alpha = expr(m, unreal.MaterialExpressionMultiply, -1300, -420, const_b=0.5)
    link(macro, "", tint_alpha, "A")
    tint_a01 = expr(m, unreal.MaterialExpressionAdd, -1200, -420, const_b=0.5)
    link(tint_alpha, "", tint_a01, "A")
    tint_amt = expr(m, unreal.MaterialExpressionMultiply, -1150, -360)
    link(tint_a01, "", tint_amt, "A")
    link(scalar(m, "MacroTintAmount", 0.8, -1400, -360, "Macro"), "", tint_amt, "B")
    link(tint_amt, "", tint, "Alpha")
    link(tint, "", slab, "Diffuse Albedo")

    cavity = expr(m, unreal.MaterialExpressionLength, -900, 300)
    link(detail, "", cavity, "")
    boost = expr(m, unreal.MaterialExpressionMultiply, -750, 300)
    link(cavity, "", boost, "A")
    link(scalar(m, "RoughnessCavityBoost", 0.3, -900, 380, "Roughness"), "", boost, "B")
    r_lerp = expr(m, unreal.MaterialExpressionLinearInterpolate, -750, 100)
    link(scalar(m, "RoughnessMin", 0.52, -1000, 50, "Roughness"), "", r_lerp, "A")
    link(scalar(m, "RoughnessMax", 0.72, -1000, 130, "Roughness"), "", r_lerp, "B")
    link(tint_a01, "", r_lerp, "Alpha")
    r_sum = expr(m, unreal.MaterialExpressionAdd, -600, 150)
    link(r_lerp, "", r_sum, "A")
    link(boost, "", r_sum, "B")
    r_sat = expr(m, unreal.MaterialExpressionSaturate, -480, 150)
    link(r_sum, "", r_sat, "")
    link(r_sat, "", slab, "Roughness")
    link(scalar(m, "F0", 0.04, -600, -60, "Roughness"), "", slab, "F0")

    link_output(slab, unreal.MaterialProperty.MP_FRONT_MATERIAL)
    unreal.MaterialEditingLibrary.layout_material_expressions(m)
    return materials._finish(m)


GROUND_SIZE_CM = 6000.0
GROUND_STEPS = 240
GROUND_NOISE = ((70.0, 2200.0, 11), (9.0, 240.0, 23))
ENV_MI = {
    "MI_Env_Ground": {"BaseColor": (0.46, 0.30, 0.19), "MacroTint": (0.34, 0.24, 0.16)},
    "MI_Env_Rock": {"BaseColor": (0.36, 0.33, 0.28), "MacroTint": (0.28, 0.27, 0.24)},
    "MI_Env_Column": {"BaseColor": (0.62, 0.50, 0.36), "MacroTint": (0.52, 0.40, 0.29)},
}
ROCKS = ((250, -260, 3.0, 20), (430, 330, 10.0, 75), (1400, -800, 30.0, 140), (-300, 700, 6.0, 300),
         (900, 900, 14.0, 210), (2200, 400, 22.0, 30), (-900, -1100, 18.0, 160), (1800, -1800, 40.0, 95))
COLUMNS = tuple((x, 650, 0.5, f"Env_Column_{i}") for i, x in enumerate(range(-600, 1201, 360))) +     tuple((2300, y, 1.0, f"Env_ColumnTall_{i}") for i, y in enumerate((-900, -300, 300, 900)))
LANTERNS = tuple((x - 120, 560, 130) for x in range(-600, 1201, 360)) +     tuple((x, -500, 90) for x in range(-400, 1601, 400)) + ((2150, -600, 160), (2150, 600, 160))
ENV_CAMERAS = {
    "Env_Wide": ((-2300, -1300, 650), (300, 0, 60)),
    "Env_Mid": ((-650, -420, 190), (150, 0, 70)),
    "Env_Close": ((140, -470, 110), (430, 330, 70)),
    "Env_Field": ((-500, -1700, 650), (500, 100, 0)),
}
ENV_KINDS = REPEAT_MODES + ("uv",)
SUN_LUX = 3.0
EXPOSURE_BIAS = 0.0
LANTERN_CD = 4.0
FAR_FLOOR_SCALE = 1000.0


def bake_ground(path=paths.SM_ENV_GROUND):
    dm = unreal.DynamicMesh()
    unreal.GeometryScript_Primitives.append_rectangle_xy(
        dm, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(), GROUND_SIZE_CM, GROUND_SIZE_CM,
        GROUND_STEPS, GROUND_STEPS)
    for magnitude, wavelength, seed in GROUND_NOISE:
        opts = unreal.GeometryScriptPerlinNoiseOptions()
        layer = opts.base_layer
        layer.set_editor_property("magnitude", magnitude)
        layer.set_editor_property("frequency", 1.0 / wavelength)
        layer.set_editor_property("random_seed", seed)
        opts.set_editor_property("base_layer", layer)
        opts.set_editor_property("apply_along_normal", True)
        unreal.GeometryScript_MeshDeformers.apply_perlin_noise_to_mesh2(dm, unreal.GeometryScriptMeshSelection(), opts)
    unreal.GeometryScript_Normals.recompute_normals(dm, unreal.GeometryScriptCalculateNormalsOptions())
    return scene.save_static_mesh(dm, path, nanite=True)


def bake_env_meshes():
    out = [bake_ground()]
    for src, tessellation in ((paths.SM_ROCK, 1), (paths.SM_COLUMN, 2)):
        out.append(scene.bake_clay_mesh(src, paths.baked_nanite(src), tessellation=tessellation, nanite=True))
    return out


def build_env_materials(mode="none"):
    tex = materials.import_fingerprint_textures("ambientcg")
    tile = fingerprint_tile_cm()
    built = {k: build_clay_env_lite(tex, k, tile) for k in REPEAT_MODES}
    env_instances(mode)
    return built, tile


def env_instances(kind):
    parent = unreal.load_asset(paths.material("MI_P2_A") if kind == "uv" else paths.env_material(kind))
    return {name: materials.make_mi(name, parent, values) for name, values in ENV_MI.items()}


def _ground_z(x, y):
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 2000), unreal.Vector(x, y, -2000),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                                 unreal.DrawDebugTrace.NONE, True)
    if hit is None:
        raise RuntimeError(f"ground trace missed at ({x}, {y})")
    return hit.to_tuple()[4].z


def _outdoor_lighting():
    sun = scene.spawn(unreal.DirectionalLight, (0, 0, 800), (0, -32, 40), "Env_Sun")
    sun.light_component.set_intensity(SUN_LUX)
    sun.light_component.set_light_color(unreal.LinearColor(1.0, 0.93, 0.84, 1.0))
    sun.light_component.set_editor_property("atmosphere_sun_light", True)
    scene.spawn(unreal.SkyAtmosphere, (0, 0, 0), label="Env_Atmosphere")
    sky = scene.spawn(unreal.SkyLight, (0, 0, 300), label="Env_SkyLight")
    sky.light_component.set_editor_property("real_time_capture", True)
    sky.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    scene.fixed_exposure(EXPOSURE_BIAS)
    fog = scene.spawn(unreal.ExponentialHeightFog, (0, 0, -100), label="Env_Fog")
    fog.component.set_editor_property("fog_density", 0.004)
    fog.component.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.55, 0.62, 0.72, 1.0))
    for i, (x, y, h) in enumerate(LANTERNS):
        lamp = scene.spawn(unreal.PointLight, (x, y, _ground_z(x, y) + h), label=f"Env_Lantern_{i}")
        c = lamp.point_light_component
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        c.set_intensity(LANTERN_CD)
        c.set_light_color(unreal.LinearColor(1.0, 0.72, 0.45, 1.0))
        c.set_editor_property("attenuation_radius", 700.0)
        c.set_editor_property("source_radius", 6.0)


def build_env_lab(kind="none", map_path=paths.MAP_ENV_LAB):
    scene.open_clean_map(map_path)
    mis = env_instances(kind)
    ground = scene.mesh_actor(paths.SM_ENV_GROUND, (0, 0, 0), (1, 1, 1), mis["MI_Env_Ground"], "Env_Ground")
    ground.static_mesh_component.set_lighting_channels(True, False, False)
    scene.mesh_actor(paths.SM_PLANE, (0, 0, -120), (FAR_FLOOR_SCALE, FAR_FLOOR_SCALE, 1), mis["MI_Env_Ground"],
                     "Env_FarFloor", bounce=False)
    rock = paths.baked_nanite(paths.SM_ROCK)
    for i, (x, y, s, yaw) in enumerate(ROCKS):
        scene.mesh_actor(rock, (x, y, _ground_z(x, y) - 2.0 * s), (s, s, s), mis["MI_Env_Rock"], f"Env_Rock_{i}",
                         rot=(0, 0, yaw))
    column = paths.baked_nanite(paths.SM_COLUMN)
    for x, y, s, label in COLUMNS:
        scene.mesh_actor(column, (x, y, _ground_z(x, y) - 15.0 * s), (s, s, s), mis["MI_Env_Column"], label)
    _outdoor_lighting()
    dumbo = scene.spawn(unreal.SkeletalMeshActor, (0, 0, _ground_z(0, 0)), (0, 0, scene.DUMBO.yaw),
                        paths.ACTOR_CHAR, tag=paths.TAG_CHAR)
    c = dumbo.skeletal_mesh_component
    c.set_skeletal_mesh_asset(unreal.load_asset(paths.SKM_DUMBO))
    for i in range(c.get_num_materials()):
        c.set_material(i, unreal.load_asset(paths.material("MI_P2_C_Char")))
    scene.set_pose(paths.ANIM_DUMBO_EAR_FLAP, 0.5)
    for label, (loc, target) in ENV_CAMERAS.items():
        scene.cine_camera(label, loc, target, tag=paths.TAG_CHAR)
    scene.make_game_view("Env_Mid")
    levels.save_current_level()
