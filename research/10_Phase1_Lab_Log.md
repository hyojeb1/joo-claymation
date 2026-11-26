# 10. Phase 1 실험 로그 — Clay Sphere Lab / M_Clay_Master v0

- 일자: 2026-11-26
- 엔진: UE 5.8.4 (CL 58902052)
- 프로젝트: `C:\Dev\Joo\ClayProto`
- 진행 방식: 사용자 조작 없이 대화로만 진행했다. 에디터 조작은 Python Remote Execution, 결과 확인은 오프스크린 캡처 이미지를 직접 판독하는 방식이다.

## 1. 자동화 구성

| 파일 | 역할 |
|---|---|
| `Tools/ue.py` | 외부에서 실행 중인 에디터로 Python을 원격 실행한다. 엔진의 `remote_execution.py`를 사용한다. |
| `Tools/stepstats.py` | `stepmeasure` CSV에서 포즈 스텝 간격과, 포즈·boiling 스텝이 같은 프레임에 바뀌는지를 계산한다. |
| `Source/ClayProto/StopMotionClock` | C++ `UTickableWorldSubsystem`. 게임/PIE 월드에서 `floor(time × 12)`를 MPC `StopMotionStep`에 쓴다. 전역 12Hz 시계다. |
| `Tools/gen_fingerprint.py` | 지문 Height/Normal을 절차적으로 생성한다. 표준 라이브러리만 쓰며 패키지를 설치하지 않는다. |
| `Tools/editor/lab.py` | 에디터 안에서 실행하는 단일 CLI다. `build`, `char`, `open`, `shot`, `bump`, `pose`, `charmat`, `translate`, `bendscan`, `jointshot`, `boil`, `stepmeasure` 명령이 있다. |
| `Tools/claylab/` | `lab.py`가 쓰는 라이브러리다. `paths`(에셋 경로), `materials`(머티리얼 그래프), `scene`(맵·조명·카메라·캐릭터), `capture`(오프스크린 캡처), `stepmeasure`(PIE 프레임별 본·MPC 로그)로 나뉜다. 에셋은 전부 여기서 처음부터 다시 만들어진다. |

2026-11-27 정리 때 실험 당시의 스크립트(`build_lab.py`, `shot.py`, `bump_compare.py`, `char_lab.py`, 디버그 스크립트 4개)를 위 구조로 통합했다. GitHub에 올리기 전에 커밋을 하나로 합쳤기 때문에, 정리 전 스크립트는 저장소 기록에 남아 있지 않다.

**프로젝트 설정 추가:**
- `.uproject`: PythonScriptPlugin, EditorScriptingUtilities, GeometryScripting
- `DefaultEngine.ini`: `bRemoteExecution=True` (바인드 127.0.0.1)
- `DefaultEditorSettings.ini`: `bThrottleCPUWhenNotForeground=False`. 이 설정은 `config=EditorSettings` 클래스라서 처음에 넣은 `DefaultEditorPerProjectUserSettings.ini`에서는 적용되지 않았다. 그 결과 에디터가 백그라운드일 때 PIE가 "max tick rate 3"으로 시작했다(2026-11-27 수정).

**원칙 — 스크립트가 원본, `.uasset`은 결과물:**
- `Content/`는 Git에 넣지 않는다. 머티리얼, MI, 맵, 메시, 텍스처 에셋은 `Tools/editor/lab.py build` / `char`로 처음부터 다시 만든다. 에디터에서 손으로 고친 값은 코드에 반영해야 남는다.
- 로직은 C++/Python에 두고, Blueprint는 값만 노출하는 얇은 껍데기로 쓴다. BP 그래프는 diff/merge/자동 검증이 불가능하기 때문이다.
- C++ UPROPERTY의 이름이나 타입을 바꿀 때는 에디터를 끄고 빌드한다. Live Coding으로 레이아웃을 바꾸면 BP 값이 조용히 초기화될 수 있다.

## 2. 생성 에셋 (`/Game/ClayLab`)

- **M_Clay_Master (v0):** Substrate Slab → Front Material. SSS와 WPO는 넣지 않았다. 셰이더 통계는 VS 153 / PS 316 명령, 샘플러 4.
  - Color: `BaseColor` × (1 + `ColorVariation` × Gradient Noise)
  - Roughness: lerp(`RoughnessMin` 0.48, `RoughnessMax` 0.68, noise) + `RoughnessValleyBoost` × (0.5 − H)
  - Normal: BC5 지문 노멀 → `FlattenNormal`(1 − `FingerprintStrength` 0.7)
  - Coords: UV × `FingerprintTilingUV` (3, 1.5)
  - F0: 0.04
- **MI:** `MI_Clay_Terracotta`, `MI_Clay_Beige`, `MI_Clay_Green`
- **SM_ClaySphere_HR:** Geometry Script `AppendSphereLatLong`, 96×192.
- **L_ClaySphereLab:** 구, 눌린 구, 얇은 귀.
  - 조명: Rect Key(측상단 그레이징), Fill, Bounce(점토 전용 Lighting Channel 1).
  - 노출: 수동 고정(Bias 1.0).
  - 카메라: 와이드와 클로즈업(그레이징) 2대.

## 3. 반복 기록과 판정

| 회차 | 변경 | 판독 결과 |
|---|---|---|
| v0_01 | 최초 | 과노출(albedo 0.18 배경이 백색), 그림자 그레인, 프레이밍 잘림, 지문 불가시 |
| v0_02 | 노출 4→1, 카메라 후퇴, SMRT 샘플↑(캡처 전용) | 매트·얼룩 질감은 점토 쪽. 지문 불가시, 실루엣 각짐 |
| v0_03 | 고해상도 구, 색 변이↓ | 실루엣 해결. 클로즈업이 키 라이트와 같은 방향이라 정면광 → 요철 불가시 |
| v0_04 | 클로즈업을 그레이징 위치로 | 지문이 아주 미세하게만 보임 |
| v0_05 | 타일링 U/V 분리(2:1 보정), 강도 1.0 | 오히려 더 안 보임 → 디버그 진행 |
| dbg | 노멀 텍스처를 Emissive로 시각화 | 텍스처 적용은 정상. **원인은 텍스처 설계**: 융선(고주파)만 있고 진폭이 작음 |
| v0_06 | **눌림 dent(중주파) + 테두리 rim 추가**, 대역별 진폭 분리 | **처음으로 "손으로 누른 점토"로 판독됨.** 얇은 귀에서 과함 |
| v0_07 | 강도 0.7, Bounce 광을 점토 전용 채널로 | 바닥 광 경계선 해소. **v0 합격(자체 판정)** |

이미지는 `ClayProto/Saved/LabShots/`에 있다.

## 4. 발견 사항 (문서 반영 후보)

1. **지문은 "융선"이 아니라 "눌림 자국"으로 읽힌다.** 촬영 거리에서는 중주파 dent와 rim이 지문 인상을 만들고, 융선은 클로즈업에서만 보인다. 02와 06의 주파수 대역 설계(중주파 = 베이크 노멀)를 지지하는 결과다. 지문 텍스처는 dent와 ridge 두 대역을 **별도 진폭**으로 만들어야 한다.
2. **조명 방향이 지문 가시성을 지배한다.** 카메라와 키 라이트가 같은 방향이면 요철이 사라진다. 05의 "그레이징 키" 권고가 확인되었다.
3. **Lat-long UV에서는 극점 수축과 U:V = 2:1 늘어짐이 생긴다.** 타일링을 축별로 분리해야 한다. 정적 메시는 06의 계획대로 World Triplanar를 써야 한다(극점 아티팩트가 v0_07 상단에서 관찰됨).
4. **오프스크린 캡처는 TSR 누적이 없다.** VSM 소프트 섀도에 그레인이 남으므로 캡처 전용으로 SMRT 샘플을 올렸다. 이는 **룩 판독용**이며 성능 측정 조건이 아니다. 성능은 별도 프로토콜(07 §0)로 측정한다.
5. **5.8 Substrate Slab 입력 핀 실측:** Diffuse Albedo, F0, F90, Roughness, Anisotropy, Normal, Tangent, SSS MFP, SSS MFP Scale, SSS Phase Anisotropy, Emissive Color, Second Roughness, Second Roughness Weight, Fuzz Roughness, Fuzz Amount, Fuzz Color, Glint Density/UVs(Disabled). → 01 §1의 Slab 핀 서술과 대조한다.

## 5. T-BUMP — 지문 노멀 경로 비교 (2026-11-26)

**조건:**
- 동일 구(Clay_Sphere), 동일 조명, 동일 클로즈업 카메라를 쓰고 머티리얼만 교체했다.
- 높이 소스는 모두 같은 `T_ClayFingerprint_H`이며, 물리 높이를 2.41cm × Strength 0.7로 맞췄다.
- 스크립트: `lab.py bump` (당시 `bump_compare.py`)
- 결과: `Saved/LabShots/bump/`, `bump_stats.json`

| 모드 | 노드 경로 | 노멀 공간 | 클로즈업 판독 | PS 명령 | 텍스처 샘플 |
|---|---|---|---|---|---|
| `bc5_uv` | BC5 Normal → `FlattenNormal` | Tangent | **매끈하다. dent, rim, 융선이 자연스럽다** | 325 | 3 |
| `nfh_uv` | `NormalFromHeightmap` (UV offset 1/1024) | Tangent | **텍셀 격자 블록 패싯** | 327 | 5 |
| `phq_uv` | `PreparePerturbNormalHQ` → `PerturbNormalHQ` | World | 블록 패싯 (nfh와 동급) | 338 | 2 |
| `plq_uv` | `PerturbNormalLQ` | World | 블록 패싯 + 줄무늬 | 338 | 2 |
| `tri_bc5` | `WorldAlignedNormal`(WorldSpace=true) + VertexNormalWS lerp | World | **매끈하다. 극점 수축이 없다.** 투영 블렌드 구간에 약한 번짐 | 389 | 10 |

명령 수는 머티리얼 통계(컴파일러 추정치)이며 **GPU 시간이 아니다**. 실제 비용은 07 §0 프로토콜로 별도 측정한다.

**판정:**
1. **근거리 지문은 BC5 베이크 노멀이 기본이다.** Height 텍스처를 런타임에 미분하는 3경로(nfh, phq, plq)는 확대 시 텍셀 단위 블록이 생긴다. 쌍선형 보간된 높이의 기울기는 텍셀마다 상수가 되기 때문이다 `[추정: 메커니즘]`. 비트 심도와 무관하게 바이큐빅 샘플링 없이는 해소되지 않을 것으로 본다. → 02와 06의 "Height = 소스, 런타임 = BC5" 결론을 실측으로 지지한다.
2. **런타임 Height 경로는 원거리, 저배율, 또는 절차적 높이(텍스처가 아닌 수식)일 때만 쓴다.** 블록은 텍셀이 화면 픽셀보다 클 때 드러난다.
3. **Triplanar(`tri_bc5`)는 UV 극점과 늘어짐 문제를 해결한다.** 대신 PS 명령이 약 +20%, 샘플이 3.3배다. 06의 "정적 메시 = World Triplanar"를 유지하되 비용 측정 대상(T-COORD/T-GPU)에 올린다.
4. phq와 plq의 명령 수가 같은 338이다 `[관찰]`. HQ가 3샘플 diff 구조인데도 컴파일 결과가 같다. 5.8 컴파일러 최적화 때문인지는 미확인이다.

**5.8 함정 2건 (엔진 함수 사용 시):**
- `WorldAlignedNormal`의 `WorldSpace` 스태틱 불 입력은 **기본값이 false(탄젠트 공간 출력)**다. 월드 공간 머티리얼(`Tangent Space Normal` 끔)에서 쓸 때는 반드시 true로 연결해야 한다. 그렇지 않으면 밝기와 터미네이터가 깨진다(실측).
- 이미 스칼라인 텍스처 `R` 출력에 `ComponentMask(R)`를 한 번 더 걸어 `PreparePerturbNormalHQ.Value`에 넣으면 **컴파일 실패**한다 ("Cannot cast from smaller type float2 to larger type float3"). R 핀을 직결하면 정상이다. 최소 재현으로 확인했다.

## 6. T-COORD — 캐릭터 좌표 고정성 (2026-11-26)

**대상:**
- 템플릿 마네킹 `SKM_Manny_Simple`과 `MF_Unarmed_Walk_Fwd`(1.5s)를 썼다. 동물 캐릭터가 없어 대체했다.
- 맵은 `L_CharLab`(동일 조명 리그)이다.
- 스크립트: `lab.py char/pose/translate` (당시 `char_lab.py`), `Tools/pngdiff.py`(표준 라이브러리 PNG 디코더 + 캐릭터 픽셀 마스크 diff)

**방법 — 강체 장면 이동 테스트:**
- 포즈를 고정한다(t=0.55s).
- **장면의 모든 액터(조명, 바닥, 벽, 카메라, 캐릭터)를 +Y 15cm 함께 이동**한 뒤 같은 카메라로 다시 캡처한다.
- 조명과 시점이 캐릭터 기준으로 동일하므로, 이미지 차이는 오직 **월드 고정 텍스처링**에서만 생긴다.
- 노이즈 기준선을 위해 동일 장면을 재캡처해 비교했다.

| 조건 | mean \|ΔL\| (0–255, 캐릭터 픽셀 ~10만) | 해석 |
|---|---|---|
| 동일 장면 재캡처(기준선) | **0.00** | 캡처가 결정적이다. 측정 신뢰 가능 |
| `tri_bc5` (World Triplanar 지문) | **2.31** | 지문이 월드에 고정되어 **몸 위에서 미끄러진다** |
| `bc5_uv` v0 (UV 지문 + 기본 Noise) | **1.22** | UV 지문인데도 미끄러짐이 있다 → 원인 추적 |
| `bc5_uv` v0, Noise 끔 | **0.00** | 원인 = **Noise 노드 기본 입력이 Absolute World Position** |
| `bc5_uv` v1 (Noise ← `PreSkinnedPosition` → `VertexInterpolator`) | **0.00** | **완전 고정.** PS 명령 325→319, interpolator 3 |

**판정:**
1. **캐릭터(스킨드) 지문은 UV 경로가 필수다.** World Triplanar는 정량적으로 미끄러진다. → 06의 "캐릭터 = UV, 정적 = Triplanar" 분리가 실측으로 확인되었다.
2. **함정:** 색이나 러프니스 변이에 쓰는 `Noise`는 위치 입력을 비워 두면 월드 좌표를 쓴다. UV 지문을 써도 **색과 러프니스 얼룩이 캐릭터 위에서 흐른다.** 06의 MF_ClayCoords 스칼라 경로(`PreSkinnedPosition` + `VertexInterpolator`)를 v1부터 M_Clay_Master에 적용했다.
   - 5.8 핀 이름: Noise 입력은 `World Position`(실제로는 임의 위치를 받는다), VertexInterpolator는 `VS`→`PS`.
3. 이 테스트는 **강체 이동만** 검증한다. 스킨 변형(관절 굽힘) 시 UV 늘어짐과 PreSkinned 좌표의 Morph 포함 여부는 T-SKEL에서 별도로 확인한다(07 §구현 전 확인 2).

**자동화 함정 2건 (에디터 크래시, 실측):**
- Remote Execution은 호출 간 **전역 네임스페이스를 공유**한다. 이전 스크립트의 액터나 월드 참조가 남은 채 `LoadLevel`을 하면 "World Memory Leaks" 치명 오류가 난다. → `ue.py`가 각 스크립트를 `runpy`로 격리 실행한 뒤 GC하도록 수정했다.
- `duplicate_asset`으로 맵을 복제한 직후 그 맵을 `LoadLevel`해도 같은 치명 오류가 난다(복제본이 메모리에 standalone으로 남음). → 맵은 복제하지 말고 `new_level` 후 리그를 재구성한다.

## 6.5 코드 정리와 재현성 검증 (2026-11-27)

`Content/`를 Git에서 빼고 모든 ClayLab 에셋을 `lab.py`로 처음부터 만들도록 정리한 뒤, 빈 `Content/ClayLab`에서 전체 파이프라인을 반복 실행해 비교했다.

| 비교 | 결과 |
|---|---|
| 같은 코드 2회 연속 실행 (이미지 10장, 셰이더 통계) | 전부 0.00 (픽셀 동일) |
| 정리 전 코드 vs 정리 후 코드, 셰이더 명령 수 (5개 노멀 모드) | 동일 (319 / 320 / 331 / 331 / 382) |
| 텍스처 미끄러짐 (리그 전체 15cm 이동) | 0.00 |

**캡처 함정 2건 (실측).** 둘 다 "반복하면 같은 결과"라서 재현성 검사만으로는 드러나지 않았다. 올바른 기준 이미지와 비교해야 보였다.
1. **텍스처 스트리밍:** 텍스처를 다시 임포트하면 스트리밍이 낮은 밉에서 시작한다. 에디터 창이 최소화되어 있으면 뷰포트가 렌더되지 않아 밉이 올라오지 않고, SceneCapture에는 흐린 지문이 찍힌다. → 랩 텍스처에 `never_stream=True`를 설정한다.
2. **스켈레탈 포즈 렌더 지연:** `override_animation_data` + `set_position` 직후의 캡처에는 **직전** 포즈가 찍힌다. 게임 스레드의 본 값은 즉시 바뀌지만 렌더에는 한 번 늦게 반영된다. 실험 초기 정리 전 기준 캡처의 "서 있는 포즈"가 이 때문이었다. → 포즈 평가를 2회 적용한다(`scene.RENDER_LAGS_ONE_POSE_EVALUATION`). 에디터가 계속 최소화된 상태에서도 0.0 / 0.30 포즈가 기준 이미지와 픽셀 동일함을 확인했다.

## 6.6 T-SKEL — 관절 굽힘 (2026-11-27)

- 방법: `bendscan`으로 클립을 샘플링해 무릎 각도를 쟀다(thigh→calf→foot 벡터 사이 각). 펴진 무릎(walk t=1.30, 6.7°)과 굽힌 무릎(land t=0.39, 64.5°)을 고르고, `jointshot`으로 `calf_l`에 70cm 클로즈업 카메라를 겨눠 MI_Char_UV를 캡처했다(`Saved/LabShots/skel/`).
- 결과: 굽힌 무릎에서 지문은 피부와 함께 접힘부에서 압축되고 반대편에서 늘어난다. **미끄러짐은 없다.** 지문은 UV에, 노이즈는 PreSkinned 좌표에 고정되어 있기 때문이다. 점토 표면이 늘어나면 찍힌 자국도 같이 늘어나므로 클레이 룩에는 자연스럽다.
- 미검증: SKM_Manny에 Morph 타깃이 없어 `PreSkinnedPosition`의 Morph 포함 여부는 확인하지 못했다. Morph가 있는 동물 메시가 들어오면 다시 확인한다. Nanite Skinned도 미검증이다.

## 6.7 T-STEP — 12Hz 포즈 스텝 실측 (2026-11-27)

- 방법: `stepmeasure`가 PIE를 코드로 시작하고, Slate post-tick 콜백에서 매 프레임 `hand_r` 소켓 위치를 기록한다. 위치가 바뀐 프레임 사이의 간격이 실제 포즈 스텝 간격이다. 측정 중에는 `VisibilityBasedAnimTickOption=AlwaysTickPoseAndRefreshBones`로 설정한다.

| 방식 | 45fps | 60fps | 120fps |
|---|---|---|---|
| Linear (기본) | — | 16.7ms (매 프레임) | — |
| AnimSequence `Interpolation=Step`만 | — | 33.3ms (키 간격 = 30Hz) | — |
| URO 강제 (`a.URO.ForceAnimRate 5` + `DisableInterpolation 1`, 메시 URO on) | 111.1ms (9Hz) | 83.3ms | 41.7ms (24Hz) |
| URO + Step | — | 83.3ms | — |
| `SetComponentTickInterval(1/12)` | 중앙값 88.9ms (66.7~88.9) | 83.3ms | 83.3ms |

- **Step 자산만으로는 12Hz가 되지 않는다.** 애님 키 간격(30Hz)으로 계단이 질 뿐이다. 07 §Phase 1-5의 "Step + URO" 조합에서 12Hz를 만드는 것은 URO 쪽이다.
- **URO 강제는 프레임 수 기반이다.** 60fps 고정에서만 12Hz이고, 45/120fps에서는 9/24Hz로 바뀐다. 07이 이 방식을 "60fps 고정 전용 룩 확인용"으로 둔 판단이 실측으로 확인됐다.
- **Tick Interval은 시간 기반이다.** fps와 무관하게 평균 12Hz를 유지한다. 단 프레임 경계에 스냅되므로 45fps에서는 3/4프레임(66.7/88.9ms)이 섞인다. 컴포넌트 tick 전체가 느려지는 부작용(07 §3-1)은 아직 보지 않았다.

## 6.8 boiling v0 + T-BOIL 동기 (2026-11-27)

- 구현: MPC `MPC_StopMotion.StopMotionStep` → `hash2(step) = frac(sin(step × (12.9898, 78.233)) × 43758.5453)` → `(hash − 0.5) × BoilJitterTiles(0.02)`를 지문 UV에 더한다. 머티리얼 `Has Pixel Animation`을 켰다. 비용은 PS +7 명령(319 → 326)이다. Triplanar 경로는 UV를 쓰지 않으므로 적용하지 않았다.
- 시계: 07은 Blueprint 전역 시계를 제안했지만, BP에 로직을 두지 않는다는 원칙에 따라 C++ `UStopMotionClock`(월드 서브시스템)으로 구현했다.
- 정지 이미지 검증(`boil <step>` + 캡처): 같은 스텝을 다시 찍으면 0.00이고, 스텝이 바뀌면 지문 영역 3~6% 픽셀이 바뀐다.
- **한계:** 모든 지문이 같은 방향으로 함께 이동한다. 실제 boiling은 부위마다 독립적으로 바뀌므로 v1에서는 영역별 오프셋(예: 셀 노이즈 × 스텝 해시)이 필요하다. TSR ghosting/flicker 평가(07 T-BOIL 후반부)는 영상 캡처가 필요해 아직 하지 않았다.
- **동기 (PIE, 60fps, 4초):** 시계는 48스텝/4초로 정확히 12Hz다. 포즈 스텝도 12Hz지만 **같은 프레임에 바뀐 경우는 0/48**이다. 오프셋은 일정하다(Tick Interval: 포즈가 시계보다 항상 3프레임 늦음, URO: 1프레임 늦음). 드리프트는 없지만 위상은 각자의 시작 시점이 정하므로 우연에 맡겨진다. → Phase 3-2 과제로 확정한다. 방향은 `UStopMotionClock`이 스텝이 바뀔 때 포즈 평가까지 직접 트리거하는 것이다.

## 6.9 지문 룩 반복 개선 — 사용자 리뷰 반영 (2026-11-27)

**리뷰:** "지문 자체가 너무 적어서 패턴처럼 느껴진다."
**원인:** 1024px 타일 하나에 큰 지문 30개뿐이었고, 그 타일이 구에서는 3×1.5회, 캐릭터에서는 3×3회 반복됐다. 배치도 균등 랜덤이라 뭉침과 빈 곳이 생겨 반복이 더 잘 보였다.

| 버전 | 텍스처 | 머티리얼 | PS 명령 / 텍스처 샘플 | 결과 (`Saved/LabShots/density/`) |
|---|---|---|---|---|
| before | 1024px, 지문 30개 | 1회 샘플 | 326 / 3 | 같은 지문 반복이 눈에 띔 |
| after | 2048px, 지문 160개, 격자+지터 배치 | 1회 샘플 | 326 / 3 | 반복은 줄었지만 모든 자국이 같은 '물방울' 꼴이라 비늘처럼 보임 |
| v2 | 2048px, 자국 종류 혼합(지문 45 / 눌림 70 / 쓸림 55) + 전면 미세 요철(주기적 노이즈 3옥타브) | 안티타일링: 회전 37°·축척 0.73·오프셋 UV로 한 번 더 샘플하고, 메시 고정 노이즈로 블렌드. 회전 샘플의 노멀 XY는 −37° 되돌림 | 344 / 5 | 구에서는 손으로 주무른 자국처럼 읽힘. 캐릭터 다리에 쓸림 테두리가 초승달 꼴로 반복돼 보이는 곳이 남음 |

- 자국 종류: `print`(지문 골, 60%는 한쪽이 잘린 부분 지문, 테두리 0~0.15), `press`(골 없는 얕은 눌림, 가장자리 흔들림), `drag`(휘어진 쓸림 홈, 끝에 밀린 흙 둔덕, 손가락 결 방향 줄무늬).
- 높이 범위가 바뀌어(14.902 texel) 비교용 모드(nfh/phq/plq)의 상수(`FP_HEIGHT_RANGE_PX`, `FP_TEXTURE_PX`)도 함께 갱신했다.

**이 과정에서 잡은 함정 3건**
1. **셰이더 컴파일 전 캡처:** 에디터를 새로 띄운 직후에는 머티리얼이 컴파일 중이라 회색 기본 머티리얼(체크무늬)이 캡처됐다. → C++ `UClayLabLibrary::FinishAllCompilation`을 추가하고, 캡처 직전에 항상 호출한다.
2. **머티리얼 컴파일 실패가 조용히 지나감:** 실패하면 통계가 0으로만 나오고 로그에 원인이 없었다. → C++ `GetMaterialCompileErrors`를 추가하고, `materials._finish`가 오류 문구와 함께 예외를 던진다. 실패하면 빌드가 멈춘다.
3. **ComponentMask 기본 채널:** Python으로 새로 만든 ComponentMask는 채널 플래그를 모두 끈 상태로 시작하지 않는다. 일부 채널만 켜면 예상보다 넓은 벡터가 나와 "Can't append float4 to float3"가 났다. → `channel_mask()`가 RGBA 네 채널을 항상 명시한다.

**게임 본편 아이디어 (사용자 제안, Phase 2 이후 후보):** "점토에 지문을 묻힌다" — 지문을 무작위 텍스처가 아니라 *애니메이터가 포즈를 만들려고 손댄 흔적*으로 다룬다. 스텝마다 본 회전 변화가 큰 부위에 새 자국을 남기고, 그 부위만 boiling시킨다. 런타임 자국 기록(데칼/RVT)의 비용 검증이 필요하다. boiling v0의 "전체가 한 방향으로 이동" 한계도 함께 해결된다.

## 6.10 텍스처 확정 + 프레임 예산 실측 (2026-11-27)

**텍스처:** 웹 조사(서브 에이전트) 결과, "실제 점토 지문 + height/normal + 타일링 + CC0"를 모두 갖춘 에셋은 없었다. ambientCG `Fingerprints001`(CC0)의 노멀맵은 거의 평평했다(유리면 지문 얼룩이라 눌림이 없음). 대신 Opacity 맵의 얼룩 모양을 눌림 깊이로 바꿔(`convert_ambientcg.py`, DENT 6px, 1px 블러) height/normal을 만들었다. **사용자 판정: ambientCG 쪽이 확실히 좋다 → 기본 텍스처 세트로 확정**(`lab.py build`의 기본값 `ambientcg`).

**프레임 예산 (`perf_run.py`):** standalone `-game`(에디터 바이너리, Development, 비쿠킹), 2560×1440 내부 렌더(1920×1080 창 + `r.ScreenPercentage 133.333`; 모니터가 1080p라 1440p 창을 띄울 수 없음), `scalability 2`(High), VSync·FPS 상한 끔, CSV 프로파일러 1200프레임 중 앞 400프레임(셰이더 컴파일 히치) 제외. GPU: RTX 3070 Ti, CPU: Ryzen 7 5800. 측정 중에는 에디터를 종료했다.

| 장면 | Frame 중앙값 / p95 | GPU | Game Thread | 예산 16.7ms |
|---|---|---|---|---|
| L_ClaySphereLab (구 3개) | 11.33 / 12.47 ms | 10.46 ms | 1.75 ms | ✅ 여유 5.4 ms |
| L_CharLab (Manny 1체) | 11.26 / 12.62 ms | 10.39 ms | 2.07 ms | ✅ 여유 5.4 ms |

- GPU 상위 패스: **Lights 4.5~5.0ms**(RectLight 3개의 VSM 그림자), TSR 1.6~2.1ms, DeferredLighting 0.5~1.3ms, ShadowDepths 0.4~0.8ms. **점토 머티리얼이 그려지는 BasePass는 0.18~0.24ms**로 작다. 비용은 머티리얼이 아니라 라이팅 리그에서 나온다.
- 한계: 패키지 빌드가 아니고, 내부 해상도를 업스케일 대신 다운샘플로 맞췄으며, 캐릭터는 정지 포즈 1체다. Motion Blur가 켜져 있다(0.13ms, 07 규약은 0).
- 함정: Git Bash가 `/Game/...` 인자를 `C:/Program Files/Git/Game/...`로 바꿔 맵 로드가 실패했다(→ Python `subprocess`로 실행). CSV는 프로젝트가 아니라 `%LOCALAPPDATA%/UnrealEngine/5.8/Saved/Profiling/CSV`에 저장된다. 이벤트가 있는 행은 끝에 열이 하나 더 붙는다.

**Phase 1 완료 판정:** 룩(사용자 판정, ambientCG) ✅ + 프레임 예산(1440p High 60fps 대비 여유 5.4ms) ✅ → **Phase 1 완료**.

## 7. 남은 Phase 1 항목

- [x] T-BUMP: BC5 / NormalFromHeightmap / PerturbNormalHQ / LQ 비교 (지문 Height 동일 소스)
- [x] 정적 메시 Triplanar 경로 (MF_ClayCoords World 모드) — 극점 문제 해소 확인
- [x] 캐릭터 1종 (Skeletal, 걷기) — T-COORD (마네킹 대체, 강체 이동 검증)
- [x] T-SKEL: 관절 굽힘 시 미끄러짐 없음 (Morph·Nanite Skinned는 미검증, §6.6)
- [x] 12Hz 포즈 스텝 (T-STEP 실측, §6.7)
- [x] boiling v0 (MPC `StopMotionStep` + C++ 시계, §6.8)
- [ ] 후속: 포즈 스텝을 전역 시계에 위상 동기 (Phase 3-2), boiling 영역별 오프셋 (v1), TSR 영상 평가
- [x] Phase 1 완료 판정: 룩(사용자 판정) + 프레임 예산 1440p High 60fps 통과 (§6.10)
