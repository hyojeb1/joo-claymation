# 13. Phase 4 — 환경 확장 로그

- 일자: 2026-11-27
- 엔진: UE 5.8.4, GPU RTX 3070 Ti
- 근거 계획: `07_UE58_Implementation_Plan.md` Phase 4
- 코드: `ClayProto/Tools/claylab/env.py`, `lab.py env_bake | env | envlab | envshots`, `perf_run.py env ... <condition>`

## 1. 환경 랩 `L_EnvLab`

| 요소 | 내용 |
|---|---|
| 바닥 | `SM_EnvGround_Clay`: 60 m × 60 m 사각형(240×240 분할), Perlin 2겹(진폭 70 cm/파장 22 m, 9 cm/2.4 m). 114k tris, **Nanite**. 1 km 원경 바닥판과 높이 안개로 지평선을 가린다 |
| 바위 | rock_07 베이크(PN 테셀 + Perlin) Nanite 판, 스케일 3·6·10·14·18·22·30·40 (길이 0.5–6.4 m) |
| 유적 | 기둥 베이크 Nanite 판, 2 m 6개 + 4 m 4개 |
| 캐릭터 | 덤보(C 방식 MI, UV 타일 3) |
| 조명 | 태양 3 lux + SkyAtmosphere + 실시간 SkyLight + 높이 안개, 수동 노출, 그림자 드리우는 랜턴 포인트 라이트 13개(4 cd) |
| 카메라 | `Env_Wide`, `Env_Mid`(게임 뷰), `Env_Close`(바위 근접), `Env_Field`(넓은 바닥 내려다보기) |

- **함정:** `enable_nanite` 생성 옵션은 적용되지 않았다. 생성 후 `StaticMeshEditorSubsystem.set_nanite_settings`로 켠다.
  - 기본 Nanite 폴백(Auto)은 바닥을 399 tris로 줄여 콜리전 트레이스가 부정확해진다. 그래서 폴백을 100%로 둔다.
- **함정:** 에디터 안에서 실행되는 스크립트의 상대 경로는 엔진 `Binaries/Win64` 기준으로 해석된다. 첫 캡처가 `Program Files` 아래에 저장됐다(옮기고 삭제함).
  - 이제 `paths.project_path()`가 캡처·컷신·측정 출력 경로를 프로젝트 폴더 기준으로 해석한다.

![EnvLab](images/p4_envlab_mid.png)

## 2. `M_Clay_Env_Lite` — 월드 트라이플래너 지문 + 매크로 변이, WPO 없음

- **지문:** 직접 구성한 트라이플래너. 축마다 BC5 지문 노멀을 1번씩 샘플하고, XY 기울기를 버텍스 노멀에 UDN 방식으로 더한다.
  - 월드 좌표 기반이라 메시 UV와 무관하다. 그래서 소품마다 지문 크기가 같다.
- **매크로 변이:** 월드 노이즈(스케일 0.004, 약 2.5 m 주기)로 `BaseColor`↔`MacroTint` 색을 섞고 거칠기 범위(0.52–0.72)를 정한다.
  - 지문 기울기 크기를 거칠기에 더해, 홈 부분이 더 거칠게 보이게 한다.
- **제외:** WPO, boiling, `has_pixel_animation`. 세트는 정지한 무대 소품이라는 가정이다. 덕분에 TSR 히스토리와 VSM 캐시에 유리하다.

| 반복 은폐 모드 | PS 명령 | 텍스처 샘플 | 샘플러 |
|---|---|---|---|
| **none** (채택) | 343 | 7 | 3 |
| dual (37° 회전·0.73배 2차 샘플 + 월드 마스크) | 471 | 11 | 3 |
| variation (엔진 `TextureVariation`, 디더·회전 끔) | 446 | 19 | 5 |

- **Phase 1 트라이플래너와 비교:** Env_Lite none(343 / 7)은 Phase 1의 엔진 `WorldAlignedNormal` 트라이플래너 `tri_bc5`(389 / 10)보다 싸다.
- **캐릭터 마스터와 비교:** UV 방식 캐릭터 마스터(약 344 / 5)와는 명령 수가 같은 수준이다. 따라서 T-SC "배경 < 캐릭터"는 **명령 수 기준 동급**이며, 샘플은 트라이플래너 3축 때문에 +2개다. 명령 수는 컴파일러 추정치이고 GPU 시간이 아니다.

## 3. 텍셀 밀도 규칙 — "지문 한 장 = 월드 31 cm"

- **덤보 측정:** GeometryScript `GetMeshUVSizeInfo` 결과, 표면 54,658 cm²에 UV 면적 6.32다. 따라서 **UV 1 = 93.0 cm**이고, MI 타일 3이면 **지문 한 장 = 31.0 cm**다.
- **규칙:** 캐릭터를 기준으로 삼는다. 환경은 같은 31 cm 월드 타일을 쓴다(`env.fingerprint_tile_cm()`이 덤보에서 계산한다).
  - 지문 원본(ambientCG)에는 한 장에 지문이 약 11개 들어 있다. 따라서 화면 속 지문 하나는 약 2.8 cm다.
  - 실제 지문 폭은 약 1.5 cm이므로 **세트 스케일 ≈ 1:2**에 해당한다.
- **이전 상태:** Phase 1 구는 125.7 cm/장, 소품은 UV마다 제각각이었다. 덤보 대비 최대 4배 차이가 났다.

![UV vs 월드](images/p4_density_uv_vs_world.png)

- **강도:** 같은 31 cm에서 강도 1은 4 m 거리에서 지문이 거의 보이지 않았다. 지문 하나가 화면에서 약 14 px이고, 원본 노멀도 얕기 때문이다.
  - 강도 3을 기본값으로 정했다(`ENV_FINGERPRINT_STRENGTH`). 강도 6은 표면이 거칠어진다.

![강도](images/p4_env_strength.png)

## 4. 반복 은폐 비교

- 31 cm 타일은 중·원거리(`Env_Field`, 7 m 높이)에서 밉맵으로 평탄해진다. **세 모드 모두 반복 무늬가 보이지 않았다.** 반복을 드러내는 것은 지문이 아니라 매크로 색 변이와 조명이다.
- 근거리 바닥(`Env_Close`)에서 none과의 MAE: dual 0.0194, variation 0.0200.
  - **dual**은 두 노멀을 섞는 과정에서 기울기가 평균되어 **지문 대비가 약해졌다.**
  - **variation**은 none과 비슷해 보이지만 샘플이 2.7배다.
- → **판정: none 채택.** 31 cm 규칙에서는 반복 은폐가 비용 대비 이득이 없다. 바위 크기를 바꾸는 매크로 변이로 충분하다.
- 4종 패킹은 지문 원본이 1종뿐이라 시험하지 않았다.

![반복 은폐](images/p4_repeat_modes_ground.png)

## 5. Lumen / MegaLights / VSM 캐시 성능

**조건:**
- standalone `-game`, 2560×1440 내부 해상도, `scalability 2`, VSync 끔, 800프레임 중앙값, 게임 뷰 `Env_Mid`.
- **에디터를 닫고 측정했다.** 에디터가 떠 있을 때는 대조군 p2c가 25.9 ms였다. 백그라운드 스로틀을 꺼 두어서 에디터가 GPU를 같이 쓴다.
- 에디터를 닫은 뒤 대조군 p2c는 프레임 13.24 ms / GPU 11.93 ms로, Phase 2 값(11.3 ms)에 가깝다.

| 조건 | 프레임 ms | GPU ms | 기준 대비 GPU | 비고 |
|---|---|---|---|---|
| **기준** (GI High=2, 반사 High=2) | 15.02 | 13.95 | — | Lights 4.92 |
| 랜턴 끔 (`ShowFlag.PointLights 0`) | 11.96 | 10.32 | **−3.63** | 그림자 랜턴 13개 비용 |
| GI Medium=1 (GI만) | 13.36 | 12.30 | **−1.65** | Lights 4.92→4.04 |
| GI 1 + 반사 1 | 13.72 | 12.86 | −1.09 | Lumen 반사 → SSR, Lights 4.39 |
| GI Epic=3 (GI만) | 16.88 | 15.70 | +1.75 | DF 그림자 0.07→0.49, Lumen 반사 0.34 |
| GI 3 + 반사 3 | 17.33 | 16.24 | +2.29 | 60 fps 예산 초과 |
| MegaLights on | 14.73 | 13.56 | −0.39 | Lights 4.92 → MegaLights 3.32 + Lights 0.25 |
| VSM 캐시 끔 | 16.39 | 15.38 | **+1.43** | ShadowDepths 1.04→3.58 |

**해석:**
- **Lumen Medium:** GI만 바꿨을 때 GPU 1.65 ms(약 12%) 절감. Epic의 "High 대비 2배" 주장은 GI 패스 자체에 대한 말이다.
  - CSV GPU 통계는 Lumen Final Gather를 별도 항목으로 내지 않고 Lights/Unaccounted에 섞는다. 그래서 위 값은 **전체 GPU 차이**다. 패스 단위 분해가 필요하면 `ProfileGPU`/Insights로 따로 측정해야 한다.
  - 반사까지 Medium으로 낮추면 SSR로 바뀌어 오히려 0.56 ms가 늘었다. **GI와 반사는 따로 설정한다.**
- **Epic(3):** +1.75–2.29 ms로 이 장면에서는 60 fps 예산을 넘는다. PC High를 기준으로 유지한다.
- **MegaLights:** 랜턴 13개에서 0.4 ms 이득으로 작다. 광원 수가 늘수록 효과가 커지는 기능이므로, 지금 규모에서는 켤 이유가 약하다. Experimental이고 HW RT가 필요하다.
- **VSM 캐시:** 정적 Nanite 세트에서 캐시가 ShadowDepths를 70% 줄인다. 환경에서 WPO를 금지하는 이유가 수치로 확인됐다. WPO가 있으면 캐시가 매 프레임 무효화된다.
- **가장 큰 비용:** 그림자 드리우는 로컬 라이트다(13개에 3.6 ms). 세트 조명 설계 시 그림자 라이트 개수를 예산 항목으로 관리한다.

## 6. 남은 Phase 4 항목

| 항목 | 상태 |
|---|---|
| GI Medium vs High **화질 비교** 캡처 | 미실시. SceneCapture가 Lumen 품질 설정을 그대로 반영하는지 확인이 필요하다. 안 되면 MRQ 정지 프레임 렌더로 대체한다 |
| Lumen 패스 단위 시간 | `ProfileGPU` 덤프로 Final Gather/Radiance Cache 분리 측정 (선택) |
| 4종 패킹 | 지문 원본 추가 시 |
