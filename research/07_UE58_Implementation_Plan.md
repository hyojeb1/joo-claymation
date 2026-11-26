# 07. UE 5.8 단계별 기술 검증 계획

> 작성: 통합 담당(t2) / 2026-11-23 / Research Only — 이 문서는 **실행 계획**이며, 아직 아무것도 측정하지 않았다.
> 판정 기준의 수치(ms, 개수 등)는 팀이 첫 측정 후 조정할 **초기 제안값 `[추정]`** 이다. 근거 기반 수치가 아니다.

---

## 0. 공통 측정 규약

| 항목 | 규약 | 근거 |
|---|---|---|
| 엔진 | UE **5.8.1** (5.8.2 존재 여부 확인 후 최신 핫픽스 고정) | 5.8.1 `[확인: forums 2738864]` |
| 빌드 | 최종 수치는 Standalone 또는 패키지(Development/Test) 빌드. 에디터 수치는 참고용 | `[추정: 일반 관행]` →05 Q6 |
| 해상도/스케일러빌리티 | 타깃 플랫폼 1종을 먼저 확정(예: PC 1440p High). TSR 고정, Motion Blur 0 | →04 §4 |
| 카메라·라이팅 | **고정 레벨 `L_ClayLab`**: 동일 CineCamera 3종(근 0.5m / 중 3m / 원 15m `[추정]`) + 고정 라이팅 리그(→05 §3.1) | 브리프 7절 |
| 도구 | `stat unit`·`stat gpu`(실시간) → `ProfileGPU`(BasePass/ShadowDepths/Velocity 패스 시간) → Unreal Insights(`-trace=default,gpu`) → RenderDoc(텍스처·밉 확인) | →05 Q6 `[확인: stat-commands, timing-insights, renderdoc 문서 발췌]` |
| 반복 | 각 조건 워밍업 후 N프레임 평균·최대 기록, 3회 반복 `[추정]` | — |
| 시각화 뷰모드 | Shader Complexity / Quad Overdraw / Nanite / VSM Cached Pages는 원인 분석용. **측정 중에는 끈다** | `[확인(발췌): debugging-shadows]` |
| 기록 | 모든 결과는 스크린샷 + 수치 + 설정 스냅샷으로 남기고 `[측정]` 태그로 연구 문서에 역반영 | — |

---

## Phase 0 — 사실 확인 (0.5~1일 `[추정]`)

문서 열람이 막혀 검색 발췌로만 확인한 항목을 **에디터에서 직접 확인**한다.

| ID | 확인 항목 | 해소되는 미확인 |
|---|---|---|
| P0-1 | 신규 5.8 프로젝트의 Substrate 활성 여부, `Substrate GBuffer Format`(Blendable/Adaptive) 기본값 | →01 §1 |
| P0-2 | 노드 실재·핀 확인: `PreparePerturbNormalHQ`/`PerturbNormalHQ`/`PerturbNormalLQ`, `NormalFromHeightmap`, `WorldAlignedTexture`/`WorldAlignedNormal`(출력 공간), `PreSkinnedLocalPosition`/`PreSkinnedLocalNormal`, `VertexInterpolator`, `BlendAngleCorrectedNormals`, `FlattenNormal`, `ShadowPassSwitch`, `PreviousFrameSwitch`, Texture Variation 노드 | →02 §6, →03 §7 |
| P0-3 | 컴포넌트 속성: Skinned Mesh의 `World Position Offset Disable Distance`·`Evaluate World Position Offset`(5.8 신규 보도), `Shadow Cache Invalidation Behavior` | →05 §1, →03 Q5 |
| P0-4 | 애니메이션 API: AnimSequence `Interpolation=Step`, `FAnimUpdateRateParameters::bInterpolateSkippedFrames`, `OnAnimUpdateRateParamsCreated`, CVar `a.URO.ForceAnimRate`/`a.URO.DisableInterpolation` | →04 §1.1 |
| P0-5 | Nanite Tessellation 상태 표기(Project Settings / CVar 도움말), Lumen Medium 품질 옵션 | →03 Q6, →05 §1 |
| P0-6 | Modeling Mode Displace 툴과 Geometry Script `Apply Perlin Noise To Mesh` 존재 | →03 §1 |

**산출물:** "5.8 실측 사실표" 1장. 여기서 부정된 항목은 01~06 문서를 수정한다.

### Phase 0 결과 — 5.8 실측 사실표 (2026-11-24)

- **환경:** UE 5.8.4, CL 58902052 (Launcher 설치, `C:\Program Files\Epic Games\UE_5.8`)
- **프로젝트:** `C:\Dev\Joo\ClayProto` (Blank C++). VS2022 MSVC 14.44.35207, Win SDK 10.0.22621로 첫 빌드 성공.
- **근거 표기:** `[소스]`는 설치된 Engine Source/Config/Content를 직접 확인한 것이다. 이는 웹 문서보다 우선한다.

| ID | 결과 | 근거 |
|---|---|---|
| P0-1 | **엔진 CVar 기본값**은 `r.Substrate=0`, `r.Substrate.ProjectGBufferFormat=1`(Adaptive)이다. 그러나 **New Project 마법사가 모든 신규 프로젝트의 `DefaultEngine.ini`에 `r.Substrate=True`, `r.Substrate.ProjectGBufferFormat=0`(Blendable)을 기록한다.** 따라서 "신규 프로젝트 = Substrate + Blendable GBuffer" 서술은 **확인**된다. 단, 마법사 없이 템플릿을 복사하면 Legacy가 된다. ClayProto도 처음에는 복사로 만들었으므로 마법사 값을 수동으로 반영했다 (`r.RayTracing`, Lumen, LocalExposure, HardwareTargeting 포함). | `[소스]` RenderUtils.cpp:2069/2085, GameProjectUtils.cpp:199-212, 1893-1900 |
| P0-2 | 다음 Material Function이 실재한다. Engine_MaterialFunctions03/Procedurals: `PreparePerturbNormalHQ`, `PerturbNormalHQ`, `PerturbNormalLQ`, `NormalFromHeightmap`(+`NormalFromHeightmapChaos`). 01/Texturing: `WorldAlignedTexture`, `WorldAlignedNormal`, `FlattenNormal`. 02/Utility: `BlendAngleCorrectedNormals`(+`_WS`). 다음 Expression 클래스가 실재한다: `UMaterialExpressionPreSkinnedPosition`/`PreSkinnedNormal`/`PreSkinnedLocalBounds`, `VertexInterpolator`, `PreviousFrameSwitch`. **ShadowPassSwitch의 클래스명은 `UMaterialExpressionShadowReplace`**이다 (표시명 Shadow Pass Switch `[추정]`). 핀 구성과 출력 공간, Texture Variation 노드는 **에디터 확인 대기**. | `[소스]` Engine/Content/Functions, Runtime/Engine/Public/Materials |
| P0-3 | **확인.** `USkinnedMeshComponent`에 `WorldPositionOffsetDisableDistance`(기본 0), `bEvaluateWorldPositionOffset`, `SetWorldPositionOffsetDisableDistance()`가 있다 (StaticMesh와 동일 패턴). `ShadowCacheInvalidationBehavior`는 `UPrimitiveComponent`에 있다. | `[소스]` SkinnedMeshComponent.h:749/753/1134, PrimitiveComponent.h:372 |
| P0-4 | **확인.** `UAnimSequence::Interpolation`(`EAnimInterpolationType::Linear/Step`), `FAnimUpdateRateParameters::bInterpolateSkippedFrames`, `USkinnedMeshComponent::OnAnimUpdateRateParamsCreated`, CVar `a.URO.Enable`/`a.URO.ForceAnimRate`/`a.URO.DisableInterpolation`. | `[소스]` AnimTypes.h:688, AnimSequence.h:316, EngineTypes.h:2727, SkinnedMeshComponent.h:2232, SkinnedMeshComponent.cpp:96/269/279 |
| P0-5 | `r.Nanite.Tessellation` 기본값은 1("Whether to enable runtime tessellation")이다. Experimental 표기 여부는 **에디터 Project Settings 확인 대기**. **Lumen Medium:** `GlobalIlluminationQuality@1` = `r.Lumen.FinalGatherMethod=0`("Lumen Irradiance Volume for opaque diffuse GI"), `TraceMeshSDFs.Allow=0`, SurfaceCache Atlas 2048. High(@2)는 FinalGatherMethod=1(Screen Probe)로 로그에서 확인했다. 즉 Medium은 **별도 GI 방식**이며 단순한 저품질판이 아니다. | `[소스]` NaniteCullRaster.cpp:94, BaseScalability.ini:325-; 에디터 로그 |
| P0-6 | **확인.** `UDisplaceMeshTool`(MeshModelingToolset), Geometry Script `ApplyPerlinNoiseToMesh`(MeshDeformFunctions.h). | `[소스]` |

**문서 반영 필요 사항**
- **01/06:** "신규 프로젝트 기본 Substrate"를 "마법사 생성 시"로 한정한다. GBuffer 기본값은 마법사 기준 Blendable(0)이고 엔진 CVar 기준 Adaptive(1)다.
- **05:** Lumen Medium = Irradiance Volume Final Gather. Phase 4의 High=2 vs Medium=1 비교는 이 방식 차이를 전제로 한다.
- **02:** ShadowPassSwitch를 언급할 때 클래스명 `ShadowReplace`를 병기한다.

---

## Phase 1 — 최소 프로토타입 (≈1주 `[추정]`)

**목표:** "점토처럼 보이는가"를 가장 싼 구성으로 먼저 확인한다. 순서가 중요하다 — 비용이 낮고 효과가 큰 것부터.

1. **Clay Sphere Lab**: 구·눌린 구·얇은 귀 형태 메시 + 고정 라이팅 리그(그레이징 키 Rect Light + 필 + 바운스, →05 Q1·Q2).
2. **M_Clay_Master v0** = MF_ClayColor + MF_ClayRoughness + MF_ClayFingerprint(G1: 공용 지문 BC5 1장 + 마스크 1장). SSS 없음, WPO 없음.
   - 지문 소스: cgbookcase "Fingerprints 01"(라이선스 확인 필요 `[미확인]`, →F §1.2) 또는 자체 스캔/스컬프트 Height → 베이크.
3. **음각/양각·Bump 재현 비교**(T-BUMP): BC5 Normal / NormalFromHeightmap / PerturbNormalHQ / PerturbNormalLQ.
4. **동물 캐릭터 1종**(UV 있음, 비-Nanite Skeletal, 걷기 루프) 적용 → 지문 미끄러짐 확인(T-COORD).
5. **12Hz 포즈 룩 프로토타입(60fps 고정 전용)**: C++ 없이 `a.URO.ForceAnimRate 5` + `a.URO.DisableInterpolation 1`(60fps 기준 12Hz) + 애님 `Interpolation=Step` `[추정: →04 §1.2-C]`. 이것은 **룩 확인용**이다. CVar 설명상 "지원 가능한 메시" 조건이 있어 모든 메시의 평가율을 보장하지 않으며(Codex 04 확인 결과), 가변 FPS에서 전역 12Hz 시계와 동기화하는 스케줄러는 Phase 3 과제로 분리한다(Codex 04-01).
6. **boiling v0**: 전역 시계(Blueprint) → MPC `StopMotionStep` → MF_ClayStopMotionSeed → 지문 UV 지터.

**Phase 1 완료 판정:** 내부 블라인드 리뷰에서 "점토로 인식" 다수 + `stat unit` 기준 프레임 예산 내. 실패 시 Phase 2 전에 라이팅(→05)·Roughness 범위(→01)를 먼저 재조정.

---

## Phase 2 — 접근법 A/B/C 정량 비교 (≈1주 `[추정]`)

동일 레벨·카메라·라이팅에서 **같은 메시 세트**(구 3종 + 동물 1 + 바위 1 + 유적 기둥 1)에 세 마스터를 적용한다.

| 구성 | 내용 |
|---|---|
| A | 텍스처 지문 + 기본 PBR, WPO 없음 |
| B | `Noise` 기반 Height → `PerturbNormalHQ`, Noise 색·거칠기 변동, Noise WPO 굴곡 |
| C | 스컬프트/굽기 메시 + 텍스처 지문 + 베이크 노이즈 마스크 + 캐릭터만 소진폭 WPO |

측정 항목: 머티리얼 Stats(instruction 수, 샘플 수), `ProfileGPU` BasePass / ShadowDepths / Velocity / Lumen 패스 시간, 텍스처 메모리(`stat streaming`, `ListTextures`), 근·중·원 스크린샷.

**판정(초기 제안 `[추정]`):** C가 A 대비 GPU 프레임 시간 증가 ≤ 10% 이면서 블라인드 평가에서 우위 → C 확정. 아니면 A + 메시 굽기로 축소.

---

## Phase 3 — 캐릭터 스톱모션 안정성 (≈1~2주 `[추정]`)

| 단계 | 내용 |
|---|---|
| 3-1 | URO 강제를 CVar(전역)에서 **메시별 오버라이드**로 이전 — `OnAnimUpdateRateParamsCreated` 바인딩(C++ 수십 줄 규모 `[추정]`). 대안: `SetComponentTickInterval(1/12)`(Blueprint, 부작용 미검증) |
| 3-2 | 전역 StopMotion 시계와 포즈 스텝 동기화 — **설계·검증 과제**: URO의 UpdateRate/EvaluationRate/ShiftBucket, 누적 delta, tick 순서, 파라미터 재설정 지속성을 기록하며 "MPC 스텝 프레임 = 포즈 평가 프레임"이 실제로 성립하는지 측정(Codex 04-01). 히치 정책: 최신 StepIndex로 점프(04-02) |
| 3-3 | 루트모션 없는 인플레이스 애님 + CharacterMovement 연속 이동, 카메라 추적 기준 = 캡슐 |
| 3-4 | Morph Target(눌림·표정) + PreSkinned 좌표 노이즈 고정 확인 |
| 3-5 | 컷신 경로: Sequencer Constant 키 + Step 자산 + Frame Locked (MRQ 렌더 시 `a.URO.Enable` 강제 off 보고 → 별도 확인) |

---

## Phase 4 — 환경 확장 (≈1주 `[추정]`)

- M_Clay_Env_Lite: World Triplanar 지문(베이크) + 매크로 변이, Nanite 굽기 메시, **WPO 금지**.
- 텍셀 밀도 규칙("세트 스케일 1:N")을 정하고 바위·유적·지형에서 지문 크기 일관성 확인.
- 반복 은폐: 존재 마스크 / 4종 패킹 / Texture Variation(존재 확인 후) 비교.
- Lumen 품질 비교: High(`sg.GlobalIlluminationQuality 2`) vs Medium(`1`, 보도명 Lumen Lite), Epic(`3`)은 별도 조건(Codex 05-01). GI·반사 품질을 같이 바꾼 비교와 GI만 바꾼 비교를 분리하고, **Lumen 패스 시간과 전체 프레임 시간을 따로** 기록. MegaLights on/off, VSM 캐시 상태 비교.

---

## Phase 5 — Go / No-go 및 문서 갱신

- 각 테스트 결과를 01~06에 `[측정]`으로 역반영, `[추정]` 수치 교체.
- 아트 파이프라인 문서(지문 텍스처 규격, 베이크 절차, MI 프리셋, 캐릭터 리그 규칙) 작성 여부 결정.

---

## 기술 검증 테스트 매트릭스 (브리프 7절 항목 대응)

| ID | 브리프 항목 | 방법 | 기록 | 판정 기준 (초기 제안 `[추정]`) |
|---|---|---|---|---|
| T-AB | 동일 카메라·라이팅 A/B | `L_ClayLab` 고정 카메라 3종에서 A/B/C 스크린샷, 순서 무작위 블라인드 평가 | 이미지 + 평가표 | 다수결 선호 |
| T-FEAT | Material Feature On/Off | Static Switch로 지문 / Roughness 변동 / Color 변동 / SSS / WPO / boiling 하나씩 끔 | 기능별 GPU 시간 차이, 시각 차이 | "끄면 눈에 띄는데 비용이 큰" 기능을 식별 |
| T-SC | Shader Complexity | 뷰모드 + 머티리얼 Stats(instruction·sampler 수) | 스크린샷, 수치 | 배경 마스터 < 캐릭터 마스터 |
| T-GPU | GPU Frame Time | `ProfileGPU`, Insights GPU 트랙; 화면 전체를 점토 오브젝트가 덮는 최악 케이스 포함 | 패스별 ms | 플랫폼 예산 내 |
| T-MEM | Texture Memory | `stat streaming`, `ListTextures`, BC5/BC4 압축 확인 | MB | 공용 지문 세트 예산 내 |
| T-WPO | WPO Bounds·Shadow | Max WPO Displacement 0/정확값/과대값, `Shadow Cache Invalidation Behavior` Auto/Rigid, VSM 시각화, 컬링 깜빡임 관찰 | 깜빡임 유무, ShadowDepths ms, 캐시 무효화 페이지 수 | 깜빡임 0, 정적 배경 캐시 유지 |
| T-SKEL | Skeletal 애니메이션 안정성 | 걷기·점프·표정 Morph에서 UV vs PreSkinned 지문 고정, Nanite Skinned on/off(실험용) | 영상 캡처 | 미끄러짐 없음 |
| T-DIST | 근·중·원 디테일 | 3거리에서 지문 가시성, 원거리 specular aliasing, 거리 페이드 on/off | 스크린샷·영상 | 원거리 반짝임 없음 |
| T-STEP | 12Hz 애님 + 60FPS 공존 | (a) Step 자산만 (b) +URO 강제 (c) Tick Interval; 60/45/120fps에서 실제 스텝 간격 측정(Insights 또는 본 위치 로그), 입력→캡슐 반응 지연 | 스텝 간격 분포, 지연 ms | 렌더 60fps 유지, 포즈 스텝 ≈83ms, 입력 반응은 스텝과 무관 |
| T-BOIL | boiling 동기·TSR | 포즈 스텝 프레임과 MPC 시드 변경 프레임 일치 여부; TSR ghosting/flicker를 **Pixel boiling(UV 지터)과 WPO boiling 각각**, 머티리얼 `Has Pixel Animation` on/off, 진폭·주기 3단계로 비교(Codex 04-03) | 프레임 로그, 영상 | 동일 프레임, 고스팅 허용 범위 |
| T-BUMP | Bump/Height→Normal | BC5 / NormalFromHeightmap / PerturbNormalHQ / LQ, Height×−1 vs R·G 반전 vs G만 반전 | 근거리 품질·ms | (Height×−1) = (R·G 반전) ≠ (G만) |
| T-COORD | 좌표계 | World/Local/PreSkinned/UV를 움직이는 소품·캐릭터에 적용 | 영상 | 움직이는 대상에서 World 사용 금지 확인 |
| T-SSS | SSS 필요성 | 없음 / Wrap / Profile, Blendable vs Adaptive(지원 플랫폼만), 역광 얇은 귀 | 시각·ms | 차이가 작으면 SSS 제외 |
| T-LIGHT | 지문 가시 조건 | 키 라이트 각도(15~35°/45°/정면), 광원 크기 3단계, Lumen Short-Range AO on/off | 스크린샷 | 지문 가시성 최대 조건 문서화 |

---

## 구현 전 추가 검증이 필요한 항목 (요약)

1. 5.8 Substrate 기본값과 Blendable GBuffer에서의 SSS 경로별 동작 (P0-1, T-SSS)
2. `PreSkinnedLocalPosition`의 Morph 포함 여부·Nanite Skinned 동작 (T-SKEL)
3. URO 강제 방식의 실제 동작(거리 LOD 상호작용, 가변 FPS, MRQ) 및 Tick Interval 부작용 (T-STEP)
4. WPO + VSM 캐시 동작(5.8 변경 보고 스레드 미확인) (T-WPO)
5. 프로시저럴 vs 베이크의 실측 비용 차이 (T-GPU, T-FEAT)
6. Lumen Medium(Lite)의 실제 이득 — Epic의 "High 대비 2배"는 비용 주장이고, 커뮤니티 수치는 지표·조건 불명이라 비교 불가(Codex 05-06). 우리 장면에서 Lumen 패스 시간으로 직접 측정 (Phase 4)
7. 지문 텍스처 소스의 상업 라이선스 (Phase 1)
8. 레퍼런스 영상의 실제 노드·값(자막 미확보 → 사람이 직접 시청해 기록) (→F §7)
