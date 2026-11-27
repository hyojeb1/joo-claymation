"""ClayLab driver, run inside the editor:  python Tools/ue.py Tools/editor/lab.py <command> [args]

  build <stats_json> [set]      all materials + L_ClaySphereLab; set = ambientcg (default)|generated; writes material statistics
  char [manny|dumbo]            character lab (L_CharLab / L_DumboLab) with MI_Char_UV
  p2 <A|B|C> [out_dir]          Phase 2 map L_P2_<X> (rock, sphere, Dumbo, column) + near/mid/far captures
  flyclip <out_dir> <hybrid|stop|smooth> [seconds] [fps] [speed]
                                Dumbo flies across Char_Camera; frame sequence <cond>_0000.png
  closeclip <out_dir> <c|a|still> [seconds] [fps]
                                hovering Dumbo close-up: C (boil+WPO) / A (boil) / still (no boil)
  cutscene                      L_DumboCutscene + LS_DumboFly (24 fps, 96 frames, tracking camera)
  render_cutscene <out_dir> <log_csv>
                                MRQ (PIE executor) PNG render + per-tick pose/boil/actor/camera log
  fly                           L_DumboFly: AClayFlyerCharacter Dumbo (keyboard WASD/EQ in PIE) + reference columns
  env_bake                      Phase 4 Nanite meshes: clay ground + rock / column bakes
  env <out_dir>                 M_Clay_Env_Lite_<none|dual|variation> + L_EnvLab, statistics + every Env_* camera per kind
  envlab <out_dir>              rebuild L_EnvLab only (materials kept) and capture kind none
  envshots <kind> <out_dir>     reparent MI_Env_* to kind (none|dual|variation|uv) and capture every Env_* camera
  bake                          C meshes: PN tessellation + Perlin bulge for rock / column / sphere
  import_props                  import SourceArt/Models rock (FBX) + column (GLB) as static meshes
  import_dumbo                  import C:/Dev/Dumbo-UE Dumbo.fbx (skeletal) + Dumbo_EarFlap.fbx (anim)
  open sphere|char              load a lab map
  shot <camera> <out_dir> <png> capture a camera to PNG
  bump <out_dir>                capture Clay_Sphere close-up with every M_Bump_<mode>
  pose <seconds> [anim]         freeze the lab character at a clip time (anim = walk|earflap|idle|land|attack)
  charmat uv|tri                assign MI_Char_UV or MI_Char_TRI to Manny
  translate <dy_cm>             move all lab actors on +Y (texture-swim test)
  bendscan <anim> <a> <b> <c>   bend angle at bone b over the clip; anim = walk|idle|land|attack
  jointshot <anim> <t> <bone> <dist_cm> <out_dir> <png>
                                pose, then capture a close-up aimed at a bone
  flymeasure <seconds> <out_csv> [max_fps]
                                PIE on L_DumboFly: autopilot +X, log pose / boil / actor / camera per frame
  boil <step>                   set MPC StopMotionStep in the editor world
  stepmeasure <mode> <seconds> <out_csv> [max_fps] [anim] [speed_cm_s]
                                PIE: log pose probe + MPC step every frame; mode = linear|step|uro|uro_step|tick|clock
Every command prints "<COMMAND>_OK" on success and raises on failure.
"""
import json
import os
import sys

import unreal

from claylab import capture, cutscene, env, importer, materials, paths, scene, stepmeasure


def cmd_build(stats_json, texture_set="ambientcg"):
    mats, report = materials.build_all(texture_set)
    os.makedirs(os.path.dirname(stats_json), exist_ok=True)
    scene.build_sphere_lab(mats)
    with open(stats_json, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)


def cmd_char(which="manny"):
    scene.build_char_lab(materials.load_lab_materials(), {"manny": scene.MANNY, "dumbo": scene.DUMBO}[which])


def cmd_import_dumbo():
    for p in importer.import_dumbo():
        print("IMPORTED", p)
    mesh = unreal.load_asset(paths.SKM_DUMBO)
    b = mesh.get_bounds()
    print("BOUNDS", b.origin, b.box_extent, "materials", len(mesh.materials))


def cmd_import_props():
    for key, assets in importer.import_props().items():
        for p in assets:
            m = unreal.load_asset(p)
            b = m.get_bounds()
            print("PROP", key, p, "extent", round(b.box_extent.x, 1), round(b.box_extent.y, 1), round(b.box_extent.z, 1),
                  "origin_z", round(b.origin.z, 1), "tris", m.get_num_triangles(0))


def cmd_bake():
    for src, tessellation in ((paths.SM_ROCK, 1), (paths.SM_COLUMN, 2), (paths.SM_SPHERE, 0)):
        dst = scene.bake_clay_mesh(src, paths.baked(src), tessellation=tessellation)
        print("BAKED", dst, "tris", unreal.load_asset(src).get_num_triangles(0), "->", unreal.load_asset(dst).get_num_triangles(0))


def cmd_p2(approach, out_dir=None):
    scene.build_phase2_lab(materials.load_lab_materials(), approach)
    if out_dir:
        for cam in scene.P2_CAMERAS:
            capture.capture(cam, out_dir, f"{approach}_{cam.split('_')[1].lower()}.png")


FLY_CONDITIONS = ("hybrid", "stop", "smooth")
STEP_HZ = 12.0


def cmd_flyclip(out_dir, condition, seconds="2", fps="60", speed_cm_s="150"):
    if condition not in FLY_CONDITIONS:
        raise ValueError(f"condition must be one of {FLY_CONDITIONS}")
    seconds, fps, speed = float(seconds), float(fps), float(speed_cm_s)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    mpc = unreal.load_asset(paths.MPC_STOP_MOTION)
    actor = scene.find(paths.ACTOR_CHAR)
    actor.set_actor_rotation(unreal.Rotator(0, 0, 20), False)
    clip_len = unreal.load_asset(paths.ANIM_DUMBO_EAR_FLAP).get_play_length()
    start_y = -speed * seconds / 2

    def apply_frame(i):
        t = i / fps
        stepped = int(t * STEP_HZ) / STEP_HZ
        move_t = stepped if condition == "stop" else t
        pose_t = t if condition == "smooth" else stepped
        boil = 0.0 if condition == "smooth" else float(int(t * STEP_HZ))
        actor.set_actor_location(unreal.Vector(0, start_y + speed * move_t, 40), False, False)
        scene.set_pose(paths.ANIM_DUMBO_EAR_FLAP, pose_t % clip_len)
        unreal.MaterialLibrary.set_scalar_parameter_value(world, mpc, paths.STOP_MOTION_STEP, boil)

    frames = capture.capture_sequence(paths.CAM_CHAR, out_dir, condition, int(seconds * fps), apply_frame)
    print("FRAMES", condition, len(frames))


CLOSE_CONDITIONS = {"c": ("p2_c_char", True), "a": ("p2_a", True), "still": ("p2_a", False)}
CLOSE_VIEW = ((-170, 170, 150), (-15, 40, 105))


def cmd_closeclip(out_dir, condition, seconds="2", fps="60"):
    mat_field, boiling = CLOSE_CONDITIONS[condition]
    seconds, fps = float(seconds), float(fps)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    mpc = unreal.load_asset(paths.MPC_STOP_MOTION)
    scene.set_char_material(getattr(materials.load_lab_materials(), mat_field))
    actor = scene.find(paths.ACTOR_CHAR)
    actor.set_actor_location_and_rotation(unreal.Vector(0, 0, 40), unreal.Rotator(0, 0, 20), False, False)
    cam = scene.find(paths.CAM_CHAR_CLOSE)
    loc, target = CLOSE_VIEW
    cam.set_actor_location_and_rotation(unreal.Vector(*loc), scene.look_at(loc, target), False, False)
    clip_len = unreal.load_asset(paths.ANIM_DUMBO_EAR_FLAP).get_play_length()

    def apply_frame(i):
        step = int(i / fps * STEP_HZ)
        scene.set_pose(paths.ANIM_DUMBO_EAR_FLAP, (step / STEP_HZ) % clip_len)
        unreal.MaterialLibrary.set_scalar_parameter_value(world, mpc, paths.STOP_MOTION_STEP,
                                                          float(step) if boiling else 0.0)

    frames = capture.capture_sequence(paths.CAM_CHAR_CLOSE, out_dir, condition, int(seconds * fps), apply_frame)
    print("FRAMES", condition, len(frames))


def cmd_cutscene():
    dumbo, camera = scene.build_cutscene_lab(materials.load_lab_materials())
    seq = cutscene.build_sequence(dumbo, camera)
    print("SEQUENCE", seq.get_path_name(), seq.get_display_rate().numerator, "fps", seq.get_playback_end(), "frames")


def cmd_render_cutscene(out_dir, log_csv):
    cutscene.render(out_dir, log_csv)


def cmd_fly():
    scene.build_fly_lab(materials.load_lab_materials())


def cmd_env_bake():
    for p in env.bake_env_meshes():
        m = unreal.load_asset(p)
        print("ENV_MESH", p, "tris", m.get_num_triangles(0), "nanite",
              m.get_editor_property("nanite_settings").get_editor_property("enabled"))


def cmd_env(out_dir):
    built, tile = env.build_env_materials()
    print(f"FINGERPRINT_TILE_CM {tile:.2f} (Dumbo {env.uv_cm_per_unit(paths.SKM_DUMBO):.1f} cm per UV unit / {env.CHAR_UV_TILING})")
    for kind, m in built.items():
        print("ENV_STATS", kind, materials.stats(m)._asdict())
    env.build_env_lab()
    for kind in env.ENV_KINDS:
        cmd_envshots(kind, out_dir)


def cmd_envlab(out_dir):
    env.build_env_lab()
    cmd_envshots("none", out_dir)


def cmd_envshots(kind, out_dir):
    if kind not in env.ENV_KINDS:
        raise ValueError(f"kind must be one of {env.ENV_KINDS}")
    env.env_instances(kind)
    for cam in env.ENV_CAMERAS:
        capture.capture(cam, out_dir, f"{kind}_{cam.split('_')[1].lower()}.png")


def cmd_open(which):
    maps = {"sphere": paths.MAP_SPHERE_LAB, "char": paths.MAP_CHAR_LAB, "dumbo": paths.MAP_DUMBO_LAB, "fly": paths.MAP_DUMBO_FLY, "env": paths.MAP_ENV_LAB}
    scene.load_map(maps[which])


def cmd_shot(camera, out_dir, png):
    capture.capture(camera, out_dir, png)


def cmd_bump(out_dir):
    mats = materials.load_lab_materials()
    sphere = scene.find(paths.ACTOR_SPHERE).static_mesh_component
    try:
        for mode, m in mats.bump.items():
            sphere.set_material(0, m)
            capture.capture(paths.CAM_LAB_CLOSE, out_dir, f"bump_{mode}_close.png")
    finally:
        sphere.set_material(0, mats.terracotta)


def cmd_pose(seconds, anim="walk"):
    scene.set_pose(ANIMS[anim], float(seconds))


def cmd_charmat(which):
    mats = materials.load_lab_materials()
    scene.set_char_material({"uv": mats.char_uv, "tri": mats.char_tri}[which])


def cmd_translate(dy):
    scene.translate_rig(float(dy))


ANIMS = {"earflap": paths.ANIM_DUMBO_EAR_FLAP, "walk": paths.ANIM_WALK, "idle": paths.ANIM_IDLE, "land": paths.ANIM_LAND, "attack": paths.ANIM_ATTACK}


def cmd_bendscan(anim, a, b, c, steps="30"):
    length = unreal.load_asset(ANIMS[anim]).get_play_length()
    best = (0.0, -1.0)
    for i in range(int(steps) + 1):
        t = length * i / int(steps)
        scene.set_pose(ANIMS[anim], t)
        deg = scene.joint_bend_degrees(a, b, c)
        best = max(best, (deg, t))
        print(f"BEND {anim} t={t:.3f} {b}={deg:.1f}")
    print(f"BEND_MAX {anim} {b} {best[0]:.1f}deg at t={best[1]:.3f} (clip {length:.3f}s)")


def cmd_jointshot(anim, t, bone, dist_cm, out_dir, png):
    scene.set_pose(ANIMS[anim], float(t))
    target = scene.bone_location(bone)
    d = float(dist_cm)
    eye = target + unreal.Vector(-d, -0.35 * d, 0.15 * d)
    capture.capture_view(eye, scene.look_at((eye.x, eye.y, eye.z), (target.x, target.y, target.z)), 30.0, out_dir, png)


def cmd_flymeasure(seconds, out_csv, max_fps="60"):
    stepmeasure.start_flyer(float(seconds), out_csv, int(max_fps))


def cmd_boil(step):
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    unreal.MaterialLibrary.set_scalar_parameter_value(
        world, unreal.load_asset(paths.MPC_STOP_MOTION), paths.STOP_MOTION_STEP, float(step))


def cmd_stepmeasure(mode, seconds, out_csv, max_fps="60", anim="walk", speed_cm_s="0"):
    stepmeasure.start(mode, float(seconds), out_csv, int(max_fps), ANIMS[anim], float(speed_cm_s))


COMMANDS = {name[4:]: fn for name, fn in globals().items() if name.startswith("cmd_")}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        raise SystemExit(f"usage: lab.py <{'|'.join(COMMANDS)}> ...\n{__doc__}")
    COMMANDS[sys.argv[1]](*sys.argv[2:])
    print(f"{sys.argv[1].upper()}_OK")
