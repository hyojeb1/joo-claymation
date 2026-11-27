# Joo — UE 5.8 Claymation R&D

| 폴더 | 내용 |
|---|---|
| `research/` | 조사 문서 00–09, 실험 로그 10–13(Phase 1–4), 대표 캡처·영상(`research/images/`, `research/videos/`) |
| `ClayProto/` | UE 5.8.4 C++ 프로토타입 프로젝트 |
| `ClayProto/Tools/` | 에디터 원격 제어 및 랩 구축 스크립트 (모든 에셋의 원본) |

## 원칙
- **코드가 원본이고 `.uasset`은 결과물이다.** `ClayProto/Content/`는 저장소에 넣지 않는다. 머티리얼, 맵, 메시, 텍스처 에셋은 전부 `Tools/editor/lab.py`가 만든다.
- Blueprint에는 로직을 넣지 않는다.
- 이미지는 Git LFS로 관리한다(`.gitattributes`).

## 새 PC에서 복원
1. UE 5.8.4와 VS2022(MSVC 14.44)를 설치한다.
2. `git lfs install` 후 clone한다.
3. 마네킹은 엔진 템플릿에서 복사한다.
   ```powershell
   Copy-Item -Recurse "C:\Program Files\Epic Games\UE_5.8\Templates\TemplateResources\High\Characters\Content\Mannequins" "ClayProto\Content\Characters\Mannequins"
   ```
4. `ClayProto.uproject` 우클릭 → Generate Visual Studio project files → 빌드한다.
5. 에디터를 띄운 뒤 랩을 재구성한다.
   ```powershell
   python ClayProto\Tools\ue.py ClayProto\Tools\editor\lab.py build ClayProto\Saved\material_stats.json
   python ClayProto\Tools\ue.py ClayProto\Tools\editor\lab.py char
   ```
6. Phase 4 환경 랩(`L_EnvLab`)은 `build`와 `import_props`가 끝난 뒤 재구성한다.
   ```powershell
   python ClayProto\Tools\ue.py ClayProto\Tools\editor\lab.py env_bake
   python ClayProto\Tools\ue.py ClayProto\Tools\editor\lab.py env Saved\LabShots\p4
   ```
