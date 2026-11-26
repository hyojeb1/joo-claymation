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
        p = c.get_socket_location(b)
        x, y, z = x + p.x, y + p.y, z + p.z
    return x, y, z


def start(mode, seconds, out_csv, max_fps, anim_path=paths.ANIM_WALK):
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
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
        boil = unreal.MaterialLibrary.get_scalar_parameter_value(world, mpc, paths.STOP_MOTION_STEP)
        state["rows"].append((now - state["t0"], delta, px, py, pz, boil))
        if now - state["t0"] >= seconds:
            unreal.unregister_slate_post_tick_callback(state["handle"])
            _console(world, URO_CVARS_OFF + ("t.MaxFPS 0",))
            levels.editor_request_end_play()
            with open(out_csv, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(("t", "delta", "x", "y", "z", "boil_step"))
                w.writerows(state["rows"])

    _tag_for_stop_motion_clock(mode == "clock")
    _show_editor_windows()
    state["handle"] = unreal.register_slate_post_tick_callback(on_tick)
    levels.editor_request_begin_play()
