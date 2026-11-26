import os

ROOT = "/Game/ClayLab"
MATERIALS = f"{ROOT}/Materials"
TEXTURES = f"{ROOT}/Textures"

MAP_SPHERE_LAB = f"{ROOT}/Maps/L_ClaySphereLab"
MAP_CHAR_LAB = f"{ROOT}/Maps/L_CharLab"

M_CLAY_MASTER = f"{MATERIALS}/M_Clay_Master"
M_BACKDROP = f"{MATERIALS}/M_LabBackdrop"
M_BUMP_DIR = f"{MATERIALS}/Bump"
SM_SPHERE = f"{ROOT}/Meshes/SM_ClaySphere_HR"
SM_PLANE = "/Engine/BasicShapes/Plane"

SKM_MANNY = "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple"
ANIM_WALK = "/Game/Characters/Mannequins/Anims/Unarmed/Walk/MF_Unarmed_Walk_Fwd"

TAG_RIG = "ClayLab"
TAG_CHAR = "CharLab"
TAG_CAPTURE = "ClayLabCapture"

CAM_LAB = "Lab_Camera"
CAM_LAB_CLOSE = "Lab_Camera_Close"
CAM_CHAR = "Char_Camera"
CAM_CHAR_CLOSE = "Char_Camera_Close"
ACTOR_SPHERE = "Clay_Sphere"
ACTOR_MANNY = "Char_Manny"
ACTOR_CAPTURE = "Lab_Capture"

SOURCE_TEXTURES = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "SourceArt", "Textures"))


def bump_material(mode):
    return f"{M_BUMP_DIR}/M_Bump_{mode}"


def material(name):
    return f"{MATERIALS}/{name}"
