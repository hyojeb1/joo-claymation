import math
import os

import unreal

from claylab import paths, scene

SMRT_CAPTURE_QUALITY = (
    "r.Shadow.Virtual.SMRT.RayCountLocal 32",
    "r.Shadow.Virtual.SMRT.SamplesPerRayLocal 16",
    "r.Shadow.Virtual.SMRT.RayCountDirectional 32",
    "r.Shadow.Virtual.SMRT.SamplesPerRayDirectional 16",
)


def _world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def capture(camera_label, out_dir, file_name, width=1600, height=900, warmup=24):
    cam = scene.find(camera_label)
    cc = cam.get_cine_camera_component()
    fov = math.degrees(2 * math.atan(cc.filmback.sensor_width / (2 * cc.current_focal_length)))
    return capture_view(cam.get_actor_location(), cam.get_actor_rotation(), fov, out_dir, file_name, width, height, warmup)


def capture_view(location, rotation, fov, out_dir, file_name, width=1600, height=900, warmup=24):
    world = _world()
    unreal.ClayLabLibrary.finish_all_compilation()
    for cmd in SMRT_CAPTURE_QUALITY:
        unreal.SystemLibrary.execute_console_command(world, cmd)

    cap = scene.spawn(unreal.SceneCapture2D, (0, 0, 0), label=paths.ACTOR_CAPTURE, tag=paths.TAG_CAPTURE)
    try:
        cap.set_actor_location_and_rotation(location, rotation, False, False)
        comp = cap.capture_component2d
        rt = unreal.RenderingLibrary.create_render_target2d(world, width, height,
                                                            unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
        comp.set_editor_property("texture_target", rt)
        comp.set_editor_property("fov_angle", fov)
        comp.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
        comp.set_editor_property("capture_every_frame", False)
        comp.set_editor_property("capture_on_movement", False)
        comp.set_editor_property("always_persist_rendering_state", True)
        for _ in range(warmup):
            comp.capture_scene()
        os.makedirs(out_dir, exist_ok=True)
        unreal.RenderingLibrary.export_render_target(world, rt, out_dir, file_name)
    finally:
        unreal.get_editor_subsystem(unreal.EditorActorSubsystem).destroy_actor(cap)
    path = os.path.join(out_dir, file_name)
    if not os.path.isfile(path):
        raise RuntimeError(f"capture produced no file: {path}")
    return path
