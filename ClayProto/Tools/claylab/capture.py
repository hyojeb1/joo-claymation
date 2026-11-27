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


def _camera_view(camera_label):
    cam = scene.find(camera_label)
    cc = cam.get_cine_camera_component()
    fov = math.degrees(2 * math.atan(cc.filmback.sensor_width / (2 * cc.current_focal_length)))
    return cam.get_actor_location(), cam.get_actor_rotation(), fov


def capture(camera_label, out_dir, file_name, width=1600, height=900, warmup=24):
    location, rotation, fov = _camera_view(camera_label)
    return capture_view(location, rotation, fov, out_dir, file_name, width, height, warmup)


class _Session:
    def __init__(self, location, rotation, fov, width, height):
        self.world = _world()
        unreal.ClayLabLibrary.finish_all_compilation()
        for cmd in SMRT_CAPTURE_QUALITY:
            unreal.SystemLibrary.execute_console_command(self.world, cmd)
        self.actor = scene.spawn(unreal.SceneCapture2D, (0, 0, 0), label=paths.ACTOR_CAPTURE, tag=paths.TAG_CAPTURE)
        self.actor.set_actor_location_and_rotation(location, rotation, False, False)
        self.comp = self.actor.capture_component2d
        self.rt = unreal.RenderingLibrary.create_render_target2d(self.world, width, height,
                                                                 unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
        for k, v in (("texture_target", self.rt), ("fov_angle", fov),
                     ("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR),
                     ("capture_every_frame", False), ("capture_on_movement", False),
                     ("always_persist_rendering_state", True)):
            self.comp.set_editor_property(k, v)

    def render(self, passes):
        for _ in range(passes):
            self.comp.capture_scene()

    def export(self, out_dir, file_name):
        out_dir = paths.project_path(out_dir)
        os.makedirs(out_dir, exist_ok=True)
        unreal.RenderingLibrary.export_render_target(self.world, self.rt, out_dir, file_name)
        path = os.path.join(out_dir, file_name)
        if not os.path.isfile(path):
            raise RuntimeError(f"capture produced no file: {path}")
        return path

    def close(self):
        unreal.get_editor_subsystem(unreal.EditorActorSubsystem).destroy_actor(self.actor)


def capture_view(location, rotation, fov, out_dir, file_name, width=1600, height=900, warmup=24):
    session = _Session(location, rotation, fov, width, height)
    try:
        session.render(warmup)
        return session.export(out_dir, file_name)
    finally:
        session.close()


def capture_sequence(camera_label, out_dir, prefix, frame_count, apply_frame, width=960, height=540,
                     warmup=24, passes_per_frame=2):
    session = _Session(*_camera_view(camera_label), width, height)
    try:
        apply_frame(0)
        session.render(warmup)
        paths_out = []
        for i in range(frame_count):
            apply_frame(i)
            session.render(passes_per_frame)
            paths_out.append(session.export(out_dir, f"{prefix}_{i:04d}.png"))
        return paths_out
    finally:
        session.close()
