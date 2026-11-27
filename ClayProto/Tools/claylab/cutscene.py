import csv
import os

import unreal

from claylab import paths, stepmeasure

eal = unreal.EditorAssetLibrary
asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

FPS = 24
FRAMES = 96
FLY_FROM_X, FLY_TO_X = -600.0, 600.0
CAMERA_OFFSET = (0.0, -520.0, 110.0)


def _key_transform(binding, start_xyz, end_xyz, rot_pyr=(0.0, 0.0, 0.0)):
    track = binding.add_track(unreal.MovieScene3DTransformTrack)
    section = track.add_section()
    section.set_range(0, FRAMES)
    ch = section.get_all_channels()
    linear = unreal.MovieSceneKeyInterpolation.LINEAR
    for i in range(3):
        ch[i].add_key(unreal.FrameNumber(0), start_xyz[i], 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, linear)
        ch[i].add_key(unreal.FrameNumber(FRAMES), end_xyz[i], 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, linear)
    roll, pitch, yaw = rot_pyr
    for i, v in ((3, roll), (4, pitch), (5, yaw)):
        ch[i].add_key(unreal.FrameNumber(0), v, 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, linear)
    for i in (6, 7, 8):
        ch[i].add_key(unreal.FrameNumber(0), 1.0, 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, linear)


def build_sequence(dumbo, camera):
    if eal.does_asset_exist(paths.LS_DUMBO_FLY):
        eal.delete_asset(paths.LS_DUMBO_FLY)
    folder, name = paths.LS_DUMBO_FLY.rsplit("/", 1)
    seq = asset_tools.create_asset(name, folder, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
    seq.set_display_rate(unreal.FrameRate(FPS, 1))
    seq.set_playback_start(0)
    seq.set_playback_end(FRAMES)

    z = dumbo.get_actor_location().z
    _key_transform(seq.add_possessable(dumbo), (FLY_FROM_X, 0.0, z), (FLY_TO_X, 0.0, z), (0.0, 0.0, -90.0))

    cam_binding = seq.add_possessable(camera)
    rot = camera.get_actor_rotation()
    ox, oy, oz = CAMERA_OFFSET
    _key_transform(cam_binding, (FLY_FROM_X + ox, oy, z + oz), (FLY_TO_X + ox, oy, z + oz), (rot.roll, rot.pitch, rot.yaw))

    cut = seq.add_track(unreal.MovieSceneCameraCutTrack).add_section()
    cut.set_range(0, FRAMES)
    cut.set_camera_binding_id(unreal.MovieSceneSequenceExtensions.get_portable_binding_id(seq, seq, cam_binding))
    eal.save_loaded_asset(seq)
    return seq


def render(out_dir, log_csv, width=1280, height=720):
    out_dir, log_csv = paths.project_path(out_dir), paths.project_path(log_csv)
    os.makedirs(out_dir, exist_ok=True)
    subsystem = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
    queue = subsystem.get_queue()
    queue.delete_all_jobs()
    job = queue.allocate_new_job(unreal.MoviePipelineExecutorJob)
    job.sequence = unreal.SoftObjectPath(paths.LS_DUMBO_FLY)
    job.map = unreal.SoftObjectPath(paths.MAP_DUMBO_CUTSCENE)
    config = job.get_configuration()
    out = config.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
    out.output_directory = unreal.DirectoryPath(out_dir)
    out.output_resolution = unreal.IntPoint(width, height)
    out.file_name_format = "frame.{frame_number}"
    out.zero_pad_frame_numbers = 4
    config.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPassBase)
    config.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_PNG)
    _log_render(log_csv)
    subsystem.render_queue_with_executor(unreal.MoviePipelinePIEExecutor)


def _log_render(log_csv):
    mpc = unreal.load_asset(paths.MPC_STOP_MOTION)
    state = {"rows": [], "seen_world": False, "handle": None, "dumbo": None, "camera": None, "bones": None}

    def on_tick(delta):
        world = editor.get_game_world()
        if world is None:
            if state["seen_world"]:
                unreal.unregister_slate_post_tick_callback(state["handle"])
                with open(log_csv, "w", newline="") as f:
                    w = csv.writer(f)
                    w.writerow(("world_t", "delta", "x", "y", "z", "boil_step", "actor_x", "cam_x"))
                    w.writerows(state["rows"])
            return
        state["seen_world"] = True
        if state["dumbo"] is None:
            for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.SkeletalMeshActor):
                state["dumbo"] = a
            for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.CineCameraActor):
                if a.get_actor_label() == paths.CAM_CUT:
                    state["camera"] = a
            if state["dumbo"] is None:
                return
            state["bones"] = stepmeasure._probe_bones(state["dumbo"].skeletal_mesh_component)
        px, py, pz = stepmeasure._probe(state["dumbo"].skeletal_mesh_component, state["bones"])
        boil = unreal.MaterialLibrary.get_scalar_parameter_value(world, mpc, paths.STOP_MOTION_STEP)
        cam_x = state["camera"].get_actor_location().x if state["camera"] else 0.0
        state["rows"].append((unreal.GameplayStatics.get_time_seconds(world), delta, px, py, pz, boil,
                              state["dumbo"].get_actor_location().x, cam_x))

    state["handle"] = unreal.register_slate_post_tick_callback(on_tick)
