import os

ROOT = "/Game/ClayLab"
MATERIALS = f"{ROOT}/Materials"
TEXTURES = f"{ROOT}/Textures"

MAP_SPHERE_LAB = f"{ROOT}/Maps/L_ClaySphereLab"
MAP_CHAR_LAB = f"{ROOT}/Maps/L_CharLab"
MAP_DUMBO_LAB = f"{ROOT}/Maps/L_DumboLab"
MAP_DUMBO_FLY = f"{ROOT}/Maps/L_DumboFly"
MAP_DUMBO_CUTSCENE = f"{ROOT}/Maps/L_DumboCutscene"
MAP_ENV_LAB = f"{ROOT}/Maps/L_EnvLab"
LS_DUMBO_FLY = f"{ROOT}/Cinematics/LS_DumboFly"

M_CLAY_MASTER = f"{MATERIALS}/M_Clay_Master"
M_BACKDROP = f"{MATERIALS}/M_LabBackdrop"
M_CLAY_PROCEDURAL = f"{MATERIALS}/M_Clay_Procedural"
M_CLAY_HYBRID_CHAR = f"{MATERIALS}/M_Clay_Hybrid_Char"
MPC_STOP_MOTION = f"{MATERIALS}/MPC_StopMotion"
STOP_MOTION_STEP = "StopMotionStep"
M_BUMP_DIR = f"{MATERIALS}/Bump"
M_ENV_DIR = f"{MATERIALS}/Env"
SM_SPHERE = f"{ROOT}/Meshes/SM_ClaySphere_HR"
SM_PLANE = "/Engine/BasicShapes/Plane"

SKM_MANNY = "/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple"
ANIMS = "/Game/Characters/Mannequins/Anims/Unarmed"
ANIM_WALK = f"{ANIMS}/Walk/MF_Unarmed_Walk_Fwd"
ANIM_IDLE = f"{ANIMS}/MM_Idle"
ANIM_LAND = f"{ANIMS}/Jump/MM_Land"
ANIM_ATTACK = f"{ANIMS}/Attack/MM_Attack_01"
ANIM_WALK_STEP = f"{ROOT}/Anims/A_Walk_Step"

PROPS_DIR = f"{ROOT}/Props"
SM_ROCK = f"{PROPS_DIR}/rock_07_LOD0"
SM_COLUMN = f"{PROPS_DIR}/column/StaticMeshes/SM_Column"
BAKED_DIR = f"{PROPS_DIR}/Baked"
SM_ENV_GROUND = f"{BAKED_DIR}/SM_EnvGround_Clay"


def baked(src_path):
    return f"{BAKED_DIR}/{src_path.rsplit('/', 1)[1]}_Clay"


def baked_nanite(src_path):
    return f"{baked(src_path)}Nanite"


PROJECT_DIR = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
MODELS_SOURCE_DIR = os.path.join(PROJECT_DIR, "SourceArt", "Models")

DUMBO_SOURCE_DIR = r"C:\Dev\Dumbo-UE"
DUMBO_DIR = f"{ROOT}/Characters/Dumbo"
SKM_DUMBO = f"{DUMBO_DIR}/Dumbo"
ANIM_DUMBO_EAR_FLAP = f"{DUMBO_DIR}/Dumbo_EarFlap"

TAG_RIG = "ClayLab"
TAG_CHAR = "CharLab"
TAG_CAPTURE = "ClayLabCapture"

CAM_LAB = "Lab_Camera"
CAM_LAB_CLOSE = "Lab_Camera_Close"
CAM_CHAR = "Char_Camera"
CAM_CHAR_CLOSE = "Char_Camera_Close"
ACTOR_SPHERE = "Clay_Sphere"
ACTOR_CHAR = "Lab_Character"
ACTOR_CAPTURE = "Lab_Capture"
ACTOR_FLYER = "Fly_Dumbo"
ACTOR_CUT_DUMBO = "Cut_Dumbo"
CAM_CUT = "Cut_Camera"

_SOURCE_ART = os.path.join(PROJECT_DIR, "SourceArt")
TEXTURE_SETS = {
    "generated": {"dir": os.path.join(_SOURCE_ART, "Textures"), "px": 2048, "height_range_px": 14.902},
    "ambientcg": {"dir": os.path.join(_SOURCE_ART, "Textures_ambientCG"), "px": 2048, "height_range_px": 8.068},
}


def bump_material(mode):
    return f"{M_BUMP_DIR}/M_Bump_{mode}"


def env_material(mode):
    return f"{M_ENV_DIR}/M_Clay_Env_Lite_{mode}"


def project_path(path):
    return os.path.normpath(os.path.join(PROJECT_DIR, path))


def material(name):
    return f"{MATERIALS}/{name}"
