"""ClayLab driver, run inside the editor:  python Tools/ue.py Tools/editor/lab.py <command> [args]

  build <stats_json>            all materials + L_ClaySphereLab; writes material statistics
  char                          L_CharLab (Manny with MI_Char_UV, walk pose t=0)
  open sphere|char              load a lab map
  shot <camera> <out_dir> <png> capture a camera to PNG
  bump <out_dir>                capture Clay_Sphere close-up with every M_Bump_<mode>
  pose <seconds>                freeze Manny's walk cycle
  charmat uv|tri                assign MI_Char_UV or MI_Char_TRI to Manny
  translate <dy_cm>             move all lab actors on +Y (texture-swim test)
Every command prints "<COMMAND>_OK" on success and raises on failure.
"""
import json
import sys

from claylab import capture, materials, paths, scene


def cmd_build(stats_json):
    mats, report = materials.build_all()
    scene.build_sphere_lab(mats)
    with open(stats_json, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)


def cmd_char():
    scene.build_char_lab(materials.load_lab_materials())


def cmd_open(which):
    maps = {"sphere": paths.MAP_SPHERE_LAB, "char": paths.MAP_CHAR_LAB}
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


def cmd_pose(seconds):
    scene.set_walk_pose(float(seconds))


def cmd_charmat(which):
    mats = materials.load_lab_materials()
    scene.set_char_material({"uv": mats.char_uv, "tri": mats.char_tri}[which])


def cmd_translate(dy):
    scene.translate_rig(float(dy))


COMMANDS = {name[4:]: fn for name, fn in globals().items() if name.startswith("cmd_")}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        raise SystemExit(f"usage: lab.py <{'|'.join(COMMANDS)}> ...\n{__doc__}")
    COMMANDS[sys.argv[1]](*sys.argv[2:])
    print(f"{sys.argv[1].upper()}_OK")
