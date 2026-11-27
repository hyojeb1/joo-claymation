import csv
import ctypes
import os
from ctypes import wintypes

import unreal

from claylab import paths, scene

MODES = ("linear", "step", "uro", "uro_step", "tick", "clock")
URO_CVARS_ON = ("a.URO.ForceAnimRate 5", "a.URO.DisableInterpolation 1")
URO_CVARS_OFF = ("a.URO.ForceAnimRate 0", "a.URO.DisableInterpolation 0")
STEP_FPS = 12.0
STOP_MOTION_TAG = "StopMotion"

eal = unreal.EditorAssetLibrary
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)


def step_anim():
    if not eal.does_asset_exist(paths.ANIM_WALK_STEP):
        eal.duplicate_asset(paths.ANIM_WALK, paths.ANIM_WALK_STEP)
    anim = unreal.load_asset(paths.ANIM_WALK_STEP)
    anim.set_editor_property("interpolation", unreal.AnimInterpolationType.STEP)
    eal.save_loaded_asset(anim)
    return anim


def _console(world, cmds):
    for cmd in cmds:
        unreal.SystemLibrary.execute_console_command(world, cmd)


def _show_editor_windows():
    user32 = ctypes.windll.user32
    pid = os.getpid()

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def visit(hwnd, _):
        owner = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
        if owner.value == pid and user32.IsWindowVisible(hwnd) and user32.IsIconic(hwnd):
            user32.ShowWindow(hwnd, 4)
        return True

    user32.EnumWindows(visit, 0)


def _tag_for_stop_motion_clock(enabled):
    actor = scene.find(paths.ACTOR_CHAR)
    tags = [t for t in actor.tags if str(t) != STOP_MOTION_TAG]
    actor.tags = tags + [STOP_MOTION_TAG] if enabled else tags


def _pie_manny(world):
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.SkeletalMeshActor):
        return a.skeletal_mesh_component
    raise LookupError("no SkeletalMeshActor in PIE world")


def _probe_bones(c):
    return [c.get_bone_name(i) for i in range(c.get_num_bones())]


def _probe(c, bones):
    x = y = z = 0.0
    for b in bones:
        p = c.get_socket_transform(b, unreal.RelativeTransformSpace.RTS_COMPONENT).translation
        x, y, z = x + p.x, y + p.y, z + p.z
    return x, y, z


def _follow_camera(enabled):
    cam, actor = scene.find(paths.CAM_CHAR), scene.find(paths.ACTOR_CHAR)
    if enabled:
        cam.attach_to_actor(actor, "", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD,
                            unreal.AttachmentRule.KEEP_WORLD, False)
    else:
        cam.detach_from_actor(unreal.DetachmentRule.KEEP_WORLD, unreal.DetachmentRule.KEEP_WORLD,
                              unreal.DetachmentRule.KEEP_WORLD)


def start(mode, seconds, out_csv, max_fps, anim_path=paths.ANIM_WALK, speed_cm_s=0.0):
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    out_csv = paths.project_path(out_csv)
    anim = step_anim() if mode in ("step", "uro_step") else unreal.load_asset(anim_path)
    uro = mode in ("uro", "uro_step")
    mpc = unreal.load_asset(paths.MPC_STOP_MOTION)
    state = {"rows": [], "t0": None, "comp": None, "handle": None, "bones": None}

    def on_tick(delta):
        world = editor.get_game_world()
        if world is None:
            return
        if state["comp"] is None:
            c = _pie_manny(world)
            c.set_editor_property("visibility_based_anim_tick_option",
                                  unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
            c.set_editor_property("enable_update_rate_optimizations", uro)
            if mode == "tick":
                c.set_component_tick_interval(1.0 / STEP_FPS)
            c.play_animation(anim, True)
            _console(world, (f"t.MaxFPS {max_fps}",) + (URO_CVARS_ON if uro else URO_CVARS_OFF))
            state["comp"] = c
            state["bones"] = _probe_bones(c)
            return
        now = unreal.GameplayStatics.get_real_time_seconds(world)
        if state["t0"] is None:
            state["t0"] = now
        px, py, pz = _probe(state["comp"], state["bones"])
        owner = state["comp"].get_owner()
        actor_y = owner.get_actor_location().y
        if speed_cm_s:
            owner.add_actor_world_offset(unreal.Vector(0, speed_cm_s * delta, 0), False, False)
        boil = unreal.MaterialLibrary.get_scalar_parameter_value(world, mpc, paths.STOP_MOTION_STEP)
        state["rows"].append((now - state["t0"], delta, px, py, pz, boil, actor_y))
        if now - state["t0"] >= seconds:
            unreal.unregister_slate_post_tick_callback(state["handle"])
            _console(world, URO_CVARS_OFF + ("t.MaxFPS 0",))
            levels.editor_request_end_play()
            with open(out_csv, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(("t", "delta", "x", "y", "z", "boil_step", "actor_y"))
                w.writerows(state["rows"])

    _tag_for_stop_motion_clock(mode == "clock")
    _follow_camera(bool(speed_cm_s))
    _show_editor_windows()
    state["handle"] = unreal.register_slate_post_tick_callback(on_tick)
    levels.editor_request_begin_play()


def start_flyer(seconds, out_csv, max_fps, direction=(1.0, 0.0, 0.0)):
    out_csv = paths.project_path(out_csv)
    mpc = unreal.load_asset(paths.MPC_STOP_MOTION)
    state = {"rows": [], "t0": None, "flyer": None, "handle": None, "bones": None}

    def on_tick(delta):
        world = editor.get_game_world()
        if world is None:
            return
        if state["flyer"] is None:
            found = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.ClayFlyerCharacter)
            if not found:
                return
            flyer = found[0]
            flyer.set_autopilot(unreal.Vector(*direction))
            _console(world, (f"t.MaxFPS {max_fps}",))
            state["flyer"] = flyer
            state["bones"] = _probe_bones(flyer.get_editor_property("mesh"))
            return
        now = unreal.GameplayStatics.get_real_time_seconds(world)
        if state["t0"] is None:
            state["t0"] = now
        flyer = state["flyer"]
        px, py, pz = _probe(flyer.get_editor_property("mesh"), state["bones"])
        a = flyer.get_actor_location()
        c = flyer.get_editor_property("follow_camera").get_world_location()
        boil = unreal.MaterialLibrary.get_scalar_parameter_value(world, mpc, paths.STOP_MOTION_STEP)
        state["rows"].append((now - state["t0"], delta, px, py, pz, boil, a.x, c.x, c.y, c.z))
        if now - state["t0"] >= seconds:
            unreal.unregister_slate_post_tick_callback(state["handle"])
            _console(world, ("t.MaxFPS 0",))
            levels.editor_request_end_play()
            with open(out_csv, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(("t", "delta", "x", "y", "z", "boil_step", "actor_x", "cam_x", "cam_y", "cam_z"))
                w.writerows(state["rows"])

    _show_editor_windows()
    state["handle"] = unreal.register_slate_post_tick_callback(on_tick)
    levels.editor_request_begin_play()
