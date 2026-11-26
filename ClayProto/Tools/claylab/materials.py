import math
import os
from collections import namedtuple

import unreal

from claylab import paths

mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
asset_tools = unreal.AssetToolsHelpers.get_asset_tools()

F01 = "/Engine/Functions/Engine_MaterialFunctions01"
F03 = "/Engine/Functions/Engine_MaterialFunctions03"

ANTI_TILE_DEGREES = 37.0
ANTI_TILE_SCALE = 0.73
ANTI_TILE_OFFSET = (0.37, 0.61)
LAB_SPHERE_TILE_CM = 377.0 / 3.0
TRIPLANAR_TILE_CM = 125.7

NORMAL_MODES = ("bc5_uv", "nfh_uv", "phq_uv", "plq_uv", "tri_bc5")
WORLD_SPACE_MODES = ("phq_uv", "plq_uv", "tri_bc5")

FingerprintTextures = namedtuple("FingerprintTextures", "normal height px height_range_px")
MaterialStats = namedtuple("MaterialStats", "ps vs samplers ps_texture_samples interpolators")


def _import_texture(source_dir, file_name, asset_name, normal):
    task = unreal.AssetImportTask()
    task.filename = os.path.join(source_dir, file_name)
    task.destination_path = paths.TEXTURES
    task.destination_name = asset_name
    task.replace_existing = True
    task.automated = True
    task.save = False
    asset_tools.import_asset_tasks([task])
    tex = unreal.load_asset(f"{paths.TEXTURES}/{asset_name}")
    tex.set_editor_property("srgb", False)
    tex.set_editor_property("never_stream", True)
    if normal:
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
        tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP)
    else:
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_GRAYSCALE)
    eal.save_loaded_asset(tex)
    return tex


def import_fingerprint_textures(texture_set):
    spec = paths.TEXTURE_SETS[texture_set]
    return FingerprintTextures(
        normal=_import_texture(spec["dir"], "T_ClayFingerprint_N.png", "T_ClayFingerprint_N", True),
        height=_import_texture(spec["dir"], "T_ClayFingerprint_H.png", "T_ClayFingerprint_H", False),
        px=spec["px"], height_range_px=spec["height_range_px"],
    )


def _fresh_material(path):
    if eal.does_asset_exist(path):
        m = unreal.load_asset(path)
        mel.delete_all_material_expressions(m)
        return m
    folder, name = path.rsplit("/", 1)
    return asset_tools.create_asset(name, folder, unreal.Material, unreal.MaterialFactoryNew())


def expr(m, cls, x, y, **props):
    e = mel.create_material_expression(m, cls, x, y)
    for k, v in props.items():
        e.set_editor_property(k, v)
    return e


def scalar(m, name, value, x, y, group="Clay"):
    return expr(m, unreal.MaterialExpressionScalarParameter, x, y,
                parameter_name=name, default_value=value, group=group)


def vector(m, name, rgb, x, y, group="Clay"):
    return expr(m, unreal.MaterialExpressionVectorParameter, x, y,
                parameter_name=name, default_value=unreal.LinearColor(*rgb, 1.0), group=group)


def func_call(m, func_path, x, y):
    return expr(m, unreal.MaterialExpressionMaterialFunctionCall, x, y,
                material_function=unreal.load_asset(func_path))


def tex_object(m, name, tex, x, y):
    return expr(m, unreal.MaterialExpressionTextureObjectParameter, x, y,
                parameter_name=name, texture=tex, group="Fingerprint")


def tex_sample(m, name, tex, sampler, x, y):
    return expr(m, unreal.MaterialExpressionTextureSampleParameter2D, x, y,
                parameter_name=name, texture=tex, sampler_type=sampler, group="Fingerprint")


def channel_mask(m, channels, x, y):
    return expr(m, unreal.MaterialExpressionComponentMask, x, y, **{c: c in channels for c in "rgba"})


def link(a, a_out, b, b_in):
    if not mel.connect_material_expressions(a, a_out, b, b_in):
        raise RuntimeError(f"link failed: {a.get_name()}[{a_out}] -> {b.get_name()}[{b_in}]")


def link_output(node, prop):
    if not mel.connect_material_property(node, "", prop):
        raise RuntimeError(f"material output link failed: {node.get_name()} -> {prop}")


def _finish(m):
    mel.recompile_material(m)
    errors = unreal.ClayLabLibrary.get_material_compile_errors(m)
    if errors:
        raise RuntimeError(f"{m.get_path_name()} failed to compile: " + " | ".join(errors))
    eal.save_loaded_asset(m)
    return m


def stats(m):
    s = mel.get_statistics(m)
    return MaterialStats(s.num_pixel_shader_instructions, s.num_vertex_shader_instructions,
                         s.num_samplers, s.num_pixel_texture_samples, s.num_interpolator_scalars)


def _rotate2(m, src, src_pin, degrees, x, y):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    out = []
    for i, (a, b) in enumerate(((c, -s), (s, c))):
        k = expr(m, unreal.MaterialExpressionConstant2Vector, x - 150, y + 60 * i, r=a, g=b)
        d = expr(m, unreal.MaterialExpressionDotProduct, x, y + 60 * i)
        link(src, src_pin, d, "A")
        link(k, "", d, "B")
        out.append(d)
    xy = expr(m, unreal.MaterialExpressionAppendVector, x + 120, y)
    link(out[0], "", xy, "A")
    link(out[1], "", xy, "B")
    return xy


def _anti_tile(m, uv_t, noise):
    rot = _rotate2(m, uv_t, "", ANTI_TILE_DEGREES, -1650, 1000)
    scaled = expr(m, unreal.MaterialExpressionMultiply, -1450, 1000, const_b=ANTI_TILE_SCALE)
    link(rot, "", scaled, "A")
    offset = expr(m, unreal.MaterialExpressionConstant2Vector, -1450, 1080, r=ANTI_TILE_OFFSET[0], g=ANTI_TILE_OFFSET[1])
    uv2 = expr(m, unreal.MaterialExpressionAdd, -1350, 1000)
    link(scaled, "", uv2, "A")
    link(offset, "", uv2, "B")
    contrast = scalar(m, "AntiTileContrast", 3.0, -1650, 1150, "Fingerprint")
    sharp = expr(m, unreal.MaterialExpressionMultiply, -1450, 1150)
    link(noise, "", sharp, "A")
    link(contrast, "", sharp, "B")
    centred = expr(m, unreal.MaterialExpressionAdd, -1350, 1150, const_b=0.5)
    link(sharp, "", centred, "A")
    mask = expr(m, unreal.MaterialExpressionSaturate, -1250, 1150)
    link(centred, "", mask, "")
    return uv2, mask


def _lerp(m, a, a_pin, b, b_pin, alpha, x, y):
    e = expr(m, unreal.MaterialExpressionLinearInterpolate, x, y)
    link(a, a_pin, e, "A")
    link(b, b_pin, e, "B")
    link(alpha, "", e, "Alpha")
    return e


def _rotate_normal_xy(m, sample, degrees, x, y):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    ch = {k: channel_mask(m, k, x, y + 60 * i) for i, k in enumerate("rgb")}
    for node in ch.values():
        link(sample, "RGB", node, "")

    def combine(kx, ky, yy):
        ax = expr(m, unreal.MaterialExpressionMultiply, x + 150, yy, const_b=kx)
        ay = expr(m, unreal.MaterialExpressionMultiply, x + 150, yy + 40, const_b=ky)
        link(ch["r"], "", ax, "A")
        link(ch["g"], "", ay, "A")
        out = expr(m, unreal.MaterialExpressionAdd, x + 280, yy)
        link(ax, "", out, "A")
        link(ay, "", out, "B")
        return out

    nx, ny = combine(c, -s, y), combine(s, c, y + 100)
    xy = expr(m, unreal.MaterialExpressionAppendVector, x + 400, y)
    link(nx, "", xy, "A")
    link(ny, "", xy, "B")
    xyz = expr(m, unreal.MaterialExpressionAppendVector, x + 520, y)
    link(xy, "", xyz, "A")
    link(ch["b"], "", xyz, "B")
    return xyz


def _normal_bc5_uv(m, tex, uv_t, strength, slab, anti):
    sampler = unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL
    tn = tex_sample(m, "FingerprintNormal", tex.normal, sampler, -1500, 300)
    link(uv_t, "", tn, "UVs")
    uv2, mask = anti
    tn2 = tex_sample(m, "FingerprintNormal", tex.normal, sampler, -1500, 420)
    link(uv2, "", tn2, "UVs")
    n2 = _rotate_normal_xy(m, tn2, -ANTI_TILE_DEGREES, -1400, 420)
    tn = _lerp(m, tn, "RGB", n2, "", mask, -1150, 300)
    flat = expr(m, unreal.MaterialExpressionOneMinus, -1300, 520)
    link(strength, "", flat, "")
    flatten = func_call(m, f"{F01}/Texturing/FlattenNormal", -1050, 350)
    link(tn, "", flatten, "Normal")
    link(flat, "", flatten, "Flatness")
    link(flatten, "", slab, "Normal")


def _normal_nfh_uv(m, tex, uv_t, strength, slab):
    nfh = func_call(m, f"{F03}/Procedurals/NormalFromHeightmap", -1050, 350)
    link(tex_object(m, "FingerprintHeightObj", tex.height, -1400, 250), "", nfh, "Height Map")
    link(uv_t, "", nfh, "Coordinates")
    texel = expr(m, unreal.MaterialExpressionConstant, -1400, 420, r=1.0 / tex.px)
    link(texel, "", nfh, "Height Map UV Offset")
    k = scalar(m, "NFHIntensity", tex.height_range_px, -1500, 600, "Fingerprint")
    ki = expr(m, unreal.MaterialExpressionMultiply, -1300, 600)
    link(k, "", ki, "A")
    link(strength, "", ki, "B")
    link(ki, "", nfh, "Normal Map Intensity")
    link(nfh, "Result", slab, "Normal")


def _normal_perturb(m, tex, height, strength, slab, hq):
    hc = expr(m, unreal.MaterialExpressionSubtract, -1150, 700, const_b=0.5)
    link(*height, hc, "A")
    rng_cm = scalar(m, "FingerprintHeightCm", tex.height_range_px * LAB_SPHERE_TILE_CM / tex.px, -1150, 820, "Fingerprint")
    hs = expr(m, unreal.MaterialExpressionMultiply, -1000, 720)
    link(hc, "", hs, "A")
    link(rng_cm, "", hs, "B")
    hs2 = expr(m, unreal.MaterialExpressionMultiply, -880, 720)
    link(hs, "", hs2, "A")
    link(strength, "", hs2, "B")
    if hq:
        prep = func_call(m, f"{F03}/Procedurals/PreparePerturbNormalHQ", -750, 450)
        link(hs2, "", prep, "Value")
        pert = func_call(m, f"{F03}/Procedurals/PerturbNormalHQ", -550, 400)
        link(prep, "Value one pixel right", pert, "Bump one pixel right")
        link(prep, "Value", pert, "Bump center")
        link(prep, "Value one pixel down", pert, "Bump one pixel down")
    else:
        pert = func_call(m, f"{F03}/Procedurals/PerturbNormalLQ", -550, 400)
        link(hs2, "", pert, "Bump")
    link(pert, "WS Normal", slab, "Normal")


def _normal_tri_bc5(m, tex, tile, strength, slab):
    wan = func_call(m, f"{F01}/Texturing/WorldAlignedNormal", -1100, 300)
    link(tex_object(m, "FingerprintNormalObj", tex.normal, -1400, 250), "", wan, "TextureObject")
    link(tile, "", wan, "TextureSize")
    world_space = expr(m, unreal.MaterialExpressionStaticBool, -1400, 420, value=True)
    link(world_space, "", wan, "WorldSpace")
    vn = expr(m, unreal.MaterialExpressionVertexNormalWS, -1100, 500)
    lerp = expr(m, unreal.MaterialExpressionLinearInterpolate, -850, 380)
    link(vn, "", lerp, "A")
    link(wan, "XYZ Texture", lerp, "B")
    link(strength, "", lerp, "Alpha")
    nrm = expr(m, unreal.MaterialExpressionNormalize, -700, 380)
    link(lerp, "", nrm, "")
    link(nrm, "", slab, "Normal")


def _height(m, tex, uv_t, normal_mode, anti=None):
    if normal_mode == "tri_bc5":
        tile = scalar(m, "TriplanarTileCm", TRIPLANAR_TILE_CM, -1900, 900, "Fingerprint")
        wat = func_call(m, f"{F01}/Texturing/WorldAlignedTexture", -1500, 700)
        link(tex_object(m, "FingerprintHeightObj", tex.height, -1800, 760), "", wat, "TextureObject")
        link(tile, "", wat, "TextureSize")
        r = channel_mask(m, "r", -1300, 700)
        link(wat, "XYZ Texture", r, "")
        return (r, ""), tile
    th = tex_sample(m, "FingerprintHeight", tex.height,
                    unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, -1500, 700)
    link(uv_t, "", th, "UVs")
    if anti is None:
        return (th, "R"), None
    uv2, mask = anti
    th2 = tex_sample(m, "FingerprintHeight", tex.height,
                     unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, -1500, 820)
    link(uv2, "", th2, "UVs")
    return (_lerp(m, th, "R", th2, "R", mask, -1300, 760), ""), None


def _mesh_anchored_noise(m):
    noise = expr(m, unreal.MaterialExpressionNoise, -1500, -200,
                 scale=0.05, levels=3, noise_function=unreal.NoiseFunction.NOISEFUNCTION_GRADIENT_TEX,
                 output_min=-1.0, output_max=1.0)
    pre = expr(m, unreal.MaterialExpressionPreSkinnedPosition, -1900, -200)
    vi = expr(m, unreal.MaterialExpressionVertexInterpolator, -1700, -200)
    link(pre, "", vi, "VS")
    link(vi, "PS", noise, "World Position")
    return noise


def stop_motion_collection():
    if eal.does_asset_exist(paths.MPC_STOP_MOTION):
        mpc = unreal.load_asset(paths.MPC_STOP_MOTION)
    else:
        folder, name = paths.MPC_STOP_MOTION.rsplit("/", 1)
        mpc = asset_tools.create_asset(name, folder, unreal.MaterialParameterCollection,
                                       unreal.MaterialParameterCollectionFactoryNew())
    existing = [str(q.get_editor_property("parameter_name")) for q in mpc.get_editor_property("scalar_parameters")]
    if existing == [paths.STOP_MOTION_STEP]:
        return mpc
    p = unreal.CollectionScalarParameter()
    p.set_editor_property("parameter_name", paths.STOP_MOTION_STEP)
    p.set_editor_property("default_value", 0.0)
    mpc.set_editor_property("scalar_parameters", [p])
    eal.save_loaded_asset(mpc)
    return mpc


def _boil_uv(m, uv_t, mpc):
    step = expr(m, unreal.MaterialExpressionCollectionParameter, -2300, 120,
                collection=mpc, parameter_name=paths.STOP_MOTION_STEP)
    a = expr(m, unreal.MaterialExpressionMultiply, -2150, 80, const_b=12.9898)
    b = expr(m, unreal.MaterialExpressionMultiply, -2150, 160, const_b=78.233)
    link(step, "", a, "A")
    link(step, "", b, "A")
    ab = expr(m, unreal.MaterialExpressionAppendVector, -2000, 120)
    link(a, "", ab, "A")
    link(b, "", ab, "B")
    sin = expr(m, unreal.MaterialExpressionSine, -1880, 120, period=6.283185307)
    link(ab, "", sin, "")
    big = expr(m, unreal.MaterialExpressionMultiply, -1760, 120, const_b=43758.5453)
    link(sin, "", big, "A")
    fr = expr(m, unreal.MaterialExpressionFrac, -1640, 120)
    link(big, "", fr, "")
    centered = expr(m, unreal.MaterialExpressionSubtract, -1520, 120, const_b=0.5)
    link(fr, "", centered, "A")
    amp = scalar(m, "BoilJitterTiles", 0.02, -1640, 220, "Boiling")
    jitter = expr(m, unreal.MaterialExpressionMultiply, -1400, 160)
    link(centered, "", jitter, "A")
    link(amp, "", jitter, "B")
    boiled = expr(m, unreal.MaterialExpressionAdd, -1300, 300)
    link(uv_t, "", boiled, "A")
    link(jitter, "", boiled, "B")
    return boiled


def _step_shifted_local_position(m, mpc, shift_cm, x, y):
    pre = expr(m, unreal.MaterialExpressionPreSkinnedPosition, x, y)
    step = expr(m, unreal.MaterialExpressionCollectionParameter, x, y + 80,
                collection=mpc, parameter_name=paths.STOP_MOTION_STEP)
    shift = expr(m, unreal.MaterialExpressionMultiply, x + 150, y + 80)
    link(step, "", shift, "A")
    link(vector(m, "BoilShiftCm", shift_cm, x, y + 160, "Boiling"), "", shift, "B")
    shifted = expr(m, unreal.MaterialExpressionAdd, x + 300, y)
    link(pre, "", shifted, "A")
    link(shift, "", shifted, "B")
    return shifted


def _noise(m, pos, pos_pin, scale, levels, fn, lo, hi, x, y):
    n = expr(m, unreal.MaterialExpressionNoise, x, y, scale=scale, levels=levels, noise_function=fn,
             output_min=lo, output_max=hi)
    link(pos, pos_pin, n, "World Position")
    return n


def _wpo_along_normal(m, noise, amp_name, amp_cm):
    amp = scalar(m, amp_name, amp_cm, -700, 900, "Deformation")
    k = expr(m, unreal.MaterialExpressionMultiply, -550, 860)
    link(noise, "", k, "A")
    link(amp, "", k, "B")
    nrm = expr(m, unreal.MaterialExpressionVertexNormalWS, -550, 960)
    off = expr(m, unreal.MaterialExpressionMultiply, -400, 900)
    link(nrm, "", off, "A")
    link(k, "", off, "B")
    m.set_editor_property("max_world_position_offset_displacement", amp_cm)
    link_output(off, unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)


def build_clay_procedural(path=paths.M_CLAY_PROCEDURAL):
    m = _fresh_material(path)
    m.set_editor_property("tangent_space_normal", False)
    m.set_editor_property("used_with_skeletal_mesh", True)
    m.set_editor_property("has_pixel_animation", True)
    mpc = stop_motion_collection()
    slab = expr(m, unreal.MaterialExpressionSubstrateSlabBSDF, -300, 0)
    gradient = unreal.NoiseFunction.NOISEFUNCTION_GRADIENT_ALU

    pos_vs = _step_shifted_local_position(m, mpc, (0.7, 0.45, 0.3), -2400, 300)
    vi = expr(m, unreal.MaterialExpressionVertexInterpolator, -2000, 300)
    link(pos_vs, "", vi, "VS")

    dent = _noise(m, vi, "PS", 0.08, 4, gradient, 0.0, 1.0, -1800, 300)
    fine = _noise(m, vi, "PS", 1.2, 2, gradient, -1.0, 1.0, -1800, 500)
    dent_cm = expr(m, unreal.MaterialExpressionMultiply, -1600, 300)
    link(dent, "", dent_cm, "A")
    link(scalar(m, "ProcDentDepthCm", 0.35, -1800, 420, "Procedural"), "", dent_cm, "B")
    fine_cm = expr(m, unreal.MaterialExpressionMultiply, -1600, 500)
    link(fine, "", fine_cm, "A")
    link(scalar(m, "ProcFineDepthCm", 0.03, -1800, 620, "Procedural"), "", fine_cm, "B")
    height = expr(m, unreal.MaterialExpressionAdd, -1450, 400)
    link(dent_cm, "", height, "A")
    link(fine_cm, "", height, "B")
    prep = func_call(m, f"{F03}/Procedurals/PreparePerturbNormalHQ", -1250, 400)
    link(height, "", prep, "Value")
    pert = func_call(m, f"{F03}/Procedurals/PerturbNormalHQ", -1000, 400)
    link(prep, "Value one pixel right", pert, "Bump one pixel right")
    link(prep, "Value", pert, "Bump center")
    link(prep, "Value one pixel down", pert, "Bump one pixel down")
    link(pert, "WS Normal", slab, "Normal")

    color_noise = _noise(m, vi, "PS", 0.05, 3, unreal.NoiseFunction.NOISEFUNCTION_GRADIENT_TEX, -1.0, 1.0, -1800, -200)
    base = vector(m, "BaseColor", (0.50, 0.30, 0.17), -1500, -400)
    var = expr(m, unreal.MaterialExpressionMultiply, -1250, -150)
    link(color_noise, "", var, "A")
    link(scalar(m, "ColorVariation", 0.06, -1500, -60), "", var, "B")
    var1 = expr(m, unreal.MaterialExpressionAdd, -1050, -150, const_a=1.0)
    link(var, "", var1, "B")
    col = expr(m, unreal.MaterialExpressionMultiply, -800, -300)
    link(base, "", col, "A")
    link(var1, "", col, "B")
    link(col, "", slab, "Diffuse Albedo")

    rough = expr(m, unreal.MaterialExpressionLinearInterpolate, -750, 60)
    link(scalar(m, "RoughnessMin", 0.48, -1000, 0, "Roughness"), "", rough, "A")
    link(scalar(m, "RoughnessMax", 0.68, -1000, 80, "Roughness"), "", rough, "B")
    link(dent, "", rough, "Alpha")
    link(rough, "", slab, "Roughness")
    link(scalar(m, "F0", 0.04, -600, -60, "Roughness"), "", slab, "F0")

    bend = _noise(m, pos_vs, "", 0.02, 2, gradient, -1.0, 1.0, -900, 900)
    _wpo_along_normal(m, bend, "ProcWpoCm", 1.0)
    link_output(slab, unreal.MaterialProperty.MP_FRONT_MATERIAL)
    mel.layout_material_expressions(m)
    return _finish(m)


def build_clay_master(tex, path=paths.M_CLAY_MASTER, normal_mode="bc5_uv", character_wpo=False):
    if normal_mode not in NORMAL_MODES:
        raise ValueError(f"normal_mode must be one of {NORMAL_MODES}, got {normal_mode!r}")
    m = _fresh_material(path)
    m.set_editor_property("tangent_space_normal", normal_mode not in WORLD_SPACE_MODES)
    m.set_editor_property("used_with_skeletal_mesh", True)
    slab = expr(m, unreal.MaterialExpressionSubstrateSlabBSDF, -300, 0)

    uv = expr(m, unreal.MaterialExpressionTextureCoordinate, -1900, 300)
    tiling = vector(m, "FingerprintTilingUV", (3.0, 1.5, 0.0), -1900, 420, "Fingerprint")
    tiling_rg = channel_mask(m, "rg", -1750, 420)
    link(tiling, "", tiling_rg, "")
    uv_t = expr(m, unreal.MaterialExpressionMultiply, -1700, 340)
    link(uv, "", uv_t, "A")
    link(tiling_rg, "", uv_t, "B")
    m.set_editor_property("has_pixel_animation", True)
    uv_t = _boil_uv(m, uv_t, stop_motion_collection())
    strength = scalar(m, "FingerprintStrength", 0.7, -1500, 520, "Fingerprint")

    noise = _mesh_anchored_noise(m)
    anti = _anti_tile(m, uv_t, noise) if normal_mode == "bc5_uv" else None
    height, tile = _height(m, tex, uv_t, normal_mode, anti)
    if normal_mode == "bc5_uv":
        _normal_bc5_uv(m, tex, uv_t, strength, slab, anti)
    elif normal_mode == "nfh_uv":
        _normal_nfh_uv(m, tex, uv_t, strength, slab)
    elif normal_mode in ("phq_uv", "plq_uv"):
        _normal_perturb(m, tex, height, strength, slab, hq=normal_mode == "phq_uv")
    else:
        _normal_tri_bc5(m, tex, tile, strength, slab)

    base = vector(m, "BaseColor", (0.50, 0.30, 0.17), -1500, -400)
    var_amt = scalar(m, "ColorVariation", 0.06, -1500, -60)
    var_mul = expr(m, unreal.MaterialExpressionMultiply, -1250, -150)
    link(noise, "", var_mul, "A")
    link(var_amt, "", var_mul, "B")
    var_add = expr(m, unreal.MaterialExpressionAdd, -1050, -150, const_a=1.0)
    link(var_mul, "", var_add, "B")
    col = expr(m, unreal.MaterialExpressionMultiply, -800, -300)
    link(base, "", col, "A")
    link(var_add, "", col, "B")
    link(col, "", slab, "Diffuse Albedo")

    r_min = scalar(m, "RoughnessMin", 0.48, -1250, 50, "Roughness")
    r_max = scalar(m, "RoughnessMax", 0.68, -1250, 130, "Roughness")
    n01 = expr(m, unreal.MaterialExpressionMultiply, -1050, 0, const_b=0.5)
    link(noise, "", n01, "A")
    n01b = expr(m, unreal.MaterialExpressionAdd, -900, 0, const_b=0.5)
    link(n01, "", n01b, "A")
    r_lerp = expr(m, unreal.MaterialExpressionLinearInterpolate, -750, 60)
    link(r_min, "", r_lerp, "A")
    link(r_max, "", r_lerp, "B")
    link(n01b, "", r_lerp, "Alpha")
    valley = expr(m, unreal.MaterialExpressionSubtract, -1250, 720, const_a=0.5)
    link(*height, valley, "B")
    v_amt = scalar(m, "RoughnessValleyBoost", 0.25, -1250, 820, "Roughness")
    v_mul = expr(m, unreal.MaterialExpressionMultiply, -1000, 740)
    link(valley, "", v_mul, "A")
    link(v_amt, "", v_mul, "B")
    r_sum = expr(m, unreal.MaterialExpressionAdd, -600, 120)
    link(r_lerp, "", r_sum, "A")
    link(v_mul, "", r_sum, "B")
    r_sat = expr(m, unreal.MaterialExpressionSaturate, -480, 120)
    link(r_sum, "", r_sat, "")
    link(r_sat, "", slab, "Roughness")

    f0 = scalar(m, "F0", 0.04, -600, -60, "Roughness")
    link(f0, "", slab, "F0")

    if character_wpo:
        pos = _step_shifted_local_position(m, stop_motion_collection(), (0.7, 0.45, 0.3), -1400, 900)
        bend = _noise(m, pos, "", 0.03, 1, unreal.NoiseFunction.NOISEFUNCTION_GRADIENT_TEX, -1.0, 1.0, -900, 900)
        _wpo_along_normal(m, bend, "HybridWpoCm", 0.4)

    link_output(slab, unreal.MaterialProperty.MP_FRONT_MATERIAL)
    mel.layout_material_expressions(m)
    return _finish(m)


def build_backdrop(path=paths.M_BACKDROP, rgb=(0.18, 0.18, 0.18), rough=0.9):
    m = _fresh_material(path)
    slab = expr(m, unreal.MaterialExpressionSubstrateSlabBSDF, -300, 0)
    link(vector(m, "Color", rgb, -700, -100, "Lab"), "", slab, "Diffuse Albedo")
    link(scalar(m, "Roughness", rough, -700, 100, "Lab"), "", slab, "Roughness")
    link_output(slab, unreal.MaterialProperty.MP_FRONT_MATERIAL)
    return _finish(m)


def make_mi(name, parent, vectors=None, scalars=None):
    path = paths.material(name)
    if eal.does_asset_exist(path):
        mi = unreal.load_asset(path)
        mel.clear_all_material_instance_parameters(mi)
    else:
        mi = asset_tools.create_asset(name, paths.MATERIALS, unreal.MaterialInstanceConstant,
                                      unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", parent)
    for k, v in (vectors or {}).items():
        mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*v, *[0.0] * (3 - len(v)), 1.0))
    for k, v in (scalars or {}).items():
        mel.set_material_instance_scalar_parameter_value(mi, k, v)
    eal.save_loaded_asset(mi)
    return mi


LabMaterials = namedtuple("LabMaterials", "master backdrop bump terracotta beige green char_uv char_tri "
                                           "procedural hybrid_char p2_a p2_b p2_c_char")
P2_COLOR = {"BaseColor": (0.55, 0.36, 0.22)}
P2_TILING = {"FingerprintTilingUV": (3.0, 3.0)}


def build_all(texture_set="ambientcg"):
    tex = import_fingerprint_textures(texture_set)
    master = build_clay_master(tex)
    bump = {mode: build_clay_master(tex, paths.bump_material(mode), mode) for mode in NORMAL_MODES}
    backdrop = build_backdrop()
    procedural = build_clay_procedural()
    hybrid_char = build_clay_master(tex, paths.M_CLAY_HYBRID_CHAR, character_wpo=True)
    mats = LabMaterials(
        master=master, backdrop=backdrop, bump=bump,
        terracotta=make_mi("MI_Clay_Terracotta", master, {"BaseColor": (0.50, 0.30, 0.17)}),
        beige=make_mi("MI_Clay_Beige", master, {"BaseColor": (0.62, 0.50, 0.36)}),
        green=make_mi("MI_Clay_Green", master, {"BaseColor": (0.16, 0.30, 0.12)}),
        char_uv=make_mi("MI_Char_UV", master,
                        {"BaseColor": (0.55, 0.36, 0.22), "FingerprintTilingUV": (3.0, 3.0)},
                        {"FingerprintStrength": 1.0}),
        char_tri=make_mi("MI_Char_TRI", bump["tri_bc5"],
                         {"BaseColor": (0.55, 0.36, 0.22)},
                         {"FingerprintStrength": 1.0, "TriplanarTileCm": 100.0}),
        procedural=procedural, hybrid_char=hybrid_char,
        p2_a=make_mi("MI_P2_A", master, {**P2_COLOR, **P2_TILING}, {"FingerprintStrength": 1.0}),
        p2_b=make_mi("MI_P2_B", procedural, P2_COLOR),
        p2_c_char=make_mi("MI_P2_C_Char", hybrid_char, {**P2_COLOR, **P2_TILING}, {"FingerprintStrength": 1.0}),
    )
    report = {paths.M_CLAY_MASTER: stats(master)._asdict(), paths.M_BACKDROP: stats(backdrop)._asdict()}
    report.update({paths.bump_material(k): stats(v)._asdict() for k, v in bump.items()})
    report.update({paths.M_CLAY_PROCEDURAL: stats(procedural)._asdict(), paths.M_CLAY_HYBRID_CHAR: stats(hybrid_char)._asdict()})
    return mats, report


def load_lab_materials():
    load = unreal.load_asset
    return LabMaterials(
        master=load(paths.M_CLAY_MASTER), backdrop=load(paths.M_BACKDROP),
        bump={mode: load(paths.bump_material(mode)) for mode in NORMAL_MODES},
        terracotta=load(paths.material("MI_Clay_Terracotta")), beige=load(paths.material("MI_Clay_Beige")),
        green=load(paths.material("MI_Clay_Green")), char_uv=load(paths.material("MI_Char_UV")),
        char_tri=load(paths.material("MI_Char_TRI")),
        procedural=load(paths.M_CLAY_PROCEDURAL), hybrid_char=load(paths.M_CLAY_HYBRID_CHAR),
        p2_a=load(paths.material("MI_P2_A")), p2_b=load(paths.material("MI_P2_B")),
        p2_c_char=load(paths.material("MI_P2_C_Char")),
    )
