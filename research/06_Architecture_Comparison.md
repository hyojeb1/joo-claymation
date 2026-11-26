# 06. 통합 아키텍처 & 접근법 비교 — M_Clay_Master

> 작성: 통합 담당(t2) / 2026-11-23 / Research Only
> 입력 자료: 01~05(Agent A~E), `_brief/F_Blender_Mapping.md`(Agent F), `_brief/REVIEW_codex.md`(Codex 교차검증)
> 상태 태그는 개별 문서의 규칙을 따른다: `[확인: URL]` / `[버전차]` / `[추정]` / `[미확인]`. 이 문서의 설계안은 모두 **검증 전 설계 가설**이며, 근거는 각 개별 문서 절을 참조로 단다(예: `→02 Q5`).
> **공통 한계:** 모든 에이전트가 dev.epicgames.com 본문을 Cloudflare 차단으로 직접 열람하지 못했고, 검색 엔진 발췌로 확인했다. 성능 비용은 전부 미측정 `[추정]`이다.

---

## 1. 설계 원칙 (조사 결과에서 도출)

| # | 원칙 | 근거 |
|---|---|---|
| P1 | **주파수 대역별로 처리 수단을 나눈다.** 저주파(덩어리·비대칭)는 메시 → 중주파(눌린 자국)는 베이크 노멀(+선택적 메시) → 고주파(지문)는 Normal/Height 셰이딩 전용 | →03 Q2, →02 Q1 |
| P2 | **런타임 프로시저럴은 "룩 개발용", 출시물은 베이크.** 프로시저럴 Noise는 레벨당 수십~백여 instruction, PerturbNormalHQ는 Height 그래프를 3회 평가 | →02 Q3 `[확인: ENoiseFunction]`, →05 Q4 |
| P3 | **좌표계는 대상별로 고정한다.** 정적 배경 = World(Triplanar), 움직이는 소품 = Local, 스켈레탈 캐릭터 = UV(1순위) / PreSkinnedLocalPosition(2순위) | →02 Q4·Q5, →03 Q4 |
| P4 | **WPO는 "작은 진폭의 동적 성분"에만 쓴다.** WPO는 법선·Collision·Distance Field(Lumen SW RT)에 반영되지 않고 VSM 캐시를 무효화한다 | →03 Q5·Q6 `[확인: VSM 문서, Lumen Technical Details]` |
| P5 | **스톱모션은 "표현만 스텝, 시뮬레이션은 연속".** 렌더·입력·캡슐·카메라 60fps, 캐릭터 포즈·표면 boiling만 12Hz | →04 요약, →F §3.1(Aardman: 캐릭터 on twos, 카메라 on ones `[확인: Post Magazine 인터뷰]`) |
| P6 | **단일 시계.** 포즈 스텝과 표면 boiling은 같은 전역 StopMotion 시계(MPC 스칼라)를 본다. Time 노드 양자화는 정적 소품에만 | →04 §2.3 |
| P7 | **PBR은 유지한다.** Base Color·Roughness 변동 + 미세 노멀이 점토 인상의 주된 단서이며, SSS는 캐릭터에만 선택적(Wrap 우선) | →01 Q3~Q5 (Codex 리뷰 01-03, 01-06 반영해 "작업 가설"로 취급) |
| P8 | **비-Nanite 스켈레탈 캐릭터.** Nanite Skeletal Mesh는 Morph Target 미지원 보고, 5.8에서도 skinning 관련 기능 다수 미지원이라는 Epic 포럼 답변 | →03 Q6 `[확인: forums 2835575]` |

---

## 2. M_Clay_Master 구조 제안

### 2.1 함수 구성 변경 (브리프 원안 대비)

브리프 원안: MF_ClayColor / MF_ClayRoughness / MF_ClayFingerprint / MF_ClaySurface / MF_ClayDeformation / MF_ClayAnimation

| 원안 | 제안 | 이유 |
|---|---|---|
| MF_ClayColor | **유지** | 독립 출력(Base Color) |
| MF_ClayRoughness | **유지** | Fingerprint Height를 입력으로 받아 홈 안쪽 거칠기를 바꾸므로 Fingerprint 뒤에 둔다 |
| MF_ClayFingerprint | **유지 (Height 출력 포함)** | Normal 하나만 내보내면 Roughness·AO가 같은 소스를 못 쓴다 →02 Q2 |
| MF_ClaySurface | **역할 변경 → `MF_ClayCoords`** (좌표·투영 공급자) | "Surface"는 Color/Roughness/Fingerprint와 범위가 겹친다. 대신 모든 함수가 공유해야 할 **좌표계 선택(UV / Local / PreSkinned / World)과 스케일 정규화**를 한곳에 모은다. 이것이 미끄러짐·텍셀 밀도 불일치를 막는 핵심 →02 Q5, →05 Q3 |
| MF_ClayDeformation | **유지, 단 기본 Off** | 정적 굴곡은 메시에 굽는 것이 1순위 →03 요약. 캐릭터 저주파 동적 성분 전용 |
| MF_ClayAnimation | **역할 축소 → `MF_ClayStopMotionSeed`** | 포즈 스텝은 머티리얼이 할 수 없다(→04 §2.3). 머티리얼이 담당할 것은 "MPC 전역 스텝 + CPD 개체 위상 → 해시 시드" 뿐이다 |

결과 구조:

```
M_Clay_Master (Opaque, Default Lit 입력 작성 → Substrate 프로젝트에서는 자동 변환)
 ├─ MF_ClayCoords          : 좌표/투영 선택, 텍셀 밀도 정규화
 ├─ MF_ClayStopMotionSeed  : 12Hz 스텝 시드 (MPC + CPD)
 ├─ MF_ClayFingerprint     : 지문 Normal + Height (+ boiling UV 지터)
 ├─ MF_ClayColor           : Base Color 변동 / 오염
 ├─ MF_ClayRoughness       : Roughness 변동 / 홈 무광 / (선택) Specular occlusion
 └─ MF_ClayDeformation     : (StaticSwitch) 저주파 WPO + boiling WPO
M_Clay_Env_Lite (배경 전용 경량 마스터: Coords(World) + Fingerprint(베이크) + Color + Roughness, WPO 없음)
```

마스터를 2개로 나누는 이유: 배경은 수량이 많고 WPO 금지가 원칙이라(→05 Q5), Static Switch 퍼뮤테이션을 하나의 마스터에 몰아넣는 것보다 경량 마스터를 분리하는 편이 유지보수·셰이더 수 측면에서 단순하다 `[추정]`.

### 2.2 함수별 명세

> 노드·핀 이름 중 `[미확인]` 표시는 5.8 에디터에서 직접 열어 확인해야 한다(→07 Phase 0).

#### MF_ClayCoords

| 항목 | 내용 |
|---|---|
| 입력 | `CoordMode`(Static Switch 계열: UV / Local / PreSkinned / World), `WorldTexelScale`(cm당 타일 수), `UVTiling`, `ObjectScaleCompensate`(bool) |
| 출력 | `UV`(2D), `TriplanarPos`(3D, 선택), `TriplanarNormal`(3D, 선택), `ScaleFactor` |
| 노드 | `TextureCoordinate`; `LocalPosition`; Pre-Skinned Local Position / Pre-Skinned Local Normal(UI 이름; API 클래스는 `UMaterialExpressionPreSkinnedPosition` / `UMaterialExpressionPreSkinnedNormal` — Codex 02-01) → **`VertexInterpolator`** 로 픽셀 단계 전달 `[확인: vector-material-expressions 문서 발췌, →02 Q5]`; `AbsoluteWorldPosition`; `ObjectBounds`/`PreSkinnedLocalBounds`로 스케일 정규화 `[추정]` |
| 주의 (Codex X-05) | **스칼라 패턴 고정**(노이즈·마스크를 참조 포즈 좌표로 샘플)과 **방향 벡터 변환**(참조 포즈에서 만든 Triplanar Normal을 현재 포즈로 회전)은 다른 문제다. 전자는 PreSkinned 좌표로 해결되지만, 후자는 별도의 공간 변환이 필요하다. 따라서 캐릭터 지문 Normal의 기본안은 **UV 경로**이고, PreSkinned 경로는 마스크·노이즈 같은 스칼라에 우선 사용한다 |
| 좌표계 | 대상별 고정(P3). World 모드는 정적 배경 전용(움직이면 텍스처가 흐름 `[확인: texturing-material-functions 발췌]`) |
| 텍스처 | 없음 |
| 비용 | 낮음. PreSkinned는 보간기 슬롯 사용 `[추정]` |
| 한계 | PreSkinned가 Morph Target 델타를 포함하는지 `[미확인]`; 5.8 Nanite Skinned에서 동작 `[미확인]` →07 T-COORD |

#### MF_ClayStopMotionSeed

| 항목 | 내용 |
|---|---|
| 입력 | MPC `StopMotionStep`(정수 증가 스칼라), CPD 슬롯 `Phase`(개체 위상), `BoilAmount` |
| 출력 | `Seed`(float), `SeedVec2`(UV 지터), `StepChanged`(선택) |
| 노드 | `CollectionParameter` → `Add`(`PerInstanceCustomData`/CustomPrimitiveData 값) → 해시(`Frac(Sin(x·k)·c)` 류 ALU 몇 개) `[추정]` |
| 좌표계 | 없음(스칼라) |
| 텍스처 | 없음 |
| 비용 | 무시 가능 수준 `[추정, →04 §8]` |
| 한계 | MPC 값을 갱신하는 전역 시계(Blueprint/C++)가 필요 — **머티리얼만으로는 포즈 스텝과 동기화 불가**. MPC 갱신은 머티리얼 값만 바꾸며 AnimGraph 평가 프레임을 제어하지 않는다(Codex 04-01) → 포즈 평가를 같은 시계에 묶는 스케줄러는 별도 검증 과제(→07 T-STEP). 정적 소품은 `Time`→`Floor(Time×12)/12`로 대체 가능 →04 §2.1. 히치 시 밀린 스텝을 하나씩 처리하지 말고 최신 StepIndex로 점프하는 정책 필요(Codex 04-02). **Pixel 단계 boiling도 TSR ghosting/flicker를 유발할 수 있다** — 머티리얼 `Has Pixel Animation` 설정과 함께 테스트(Codex 04-03, `[확인(발췌): temporal-super-resolution 문서]`) |

#### MF_ClayFingerprint

| 항목 | 내용 |
|---|---|
| 입력 | `T_FP_Normal`(BC5 Detail Normal), `T_FP_Mask`(RGBA 패킹: R=Height/Cavity, G=Roughness 변조, B=존재 마스크, A=도구자국), `FP_Strength`, `FP_Invert`(Static Switch), `FP_FadeStart/End`(거리), `Coords`(MF_ClayCoords 출력), `Seed` |
| 출력 | `NormalTS`(탄젠트 공간), `Height`(0~1), `Cavity`, `PresenceMask` |
| 노드 (권장 경로 G1) | `TextureSample`(Normal, UV + SeedVec2 지터) → `FlattenNormal`(Strength × PresenceMask × 거리 페이드) → `BlendAngleCorrectedNormals`(베이스 노멀과 합성). 음각/양각 전환: 베이크 단계에서 결정하거나 Normal의 **R·G를 함께** ×(-1) (G만 뒤집는 것은 DirectX↔OpenGL 규약 변환일 뿐) →02 §2.3, →F #11 |
| 노드 (룩 개발 경로 G3) | 세 가지 경로를 구분한다(Codex X-04, F-03). **(a) Texture Object 기반:** `NormalFromHeightmap`(공식 Procedurals 함수 문서에 TextureObject/Coordinates/Height Bias 입력 기재 — Codex 02-05) — 스칼라 Noise 합성 Height에는 쓸 수 없다. **(b) 세 위치 평가:** `PreparePerturbNormalHQ`로 center/right/down 샘플 위치를 만들고 → 각 위치에서 **같은 Height 함수를 3번 평가** → `PerturbNormalHQ`의 대응 입력으로 연결(월드 공간 출력, 머티리얼 `Tangent Space Normal` 해제) `[확인(발췌): bump-mapping-without-tangent-space]`, 정확한 핀은 5.8에서 확인 `[미확인]`. **(c) DDX/DDY:** `PerturbNormalLQ`는 공식 설명상 Material Function Library에 노출되지 않는다고 하므로(Codex 02-04) 일반 DDX/DDY 수식으로 구성. Height 공통 처리: × `BumpDistance` × (Invert ? −1 : 1). Blender Bump Strength = 기본 노멀과 `Lerp` 후 `Normalize` |
| 좌표계 | MF_ClayCoords 결과(UV 기본, 배경은 World Triplanar → `WorldAlignedNormal` 계열). **`WorldAlignedNormal`/HQ의 출력 공간(tangent/world)을 5.8에서 먼저 확인한 뒤** tangent면 `FlattenNormal` 경로, world면 표면 월드 노멀과의 보간 경로로 강도를 제어한다(Codex 02-07) |
| 텍스처/샘플러 | Normal 1 + Mask 1 (Triplanar면 각 ×3). 공용 512²~1024² 타일 `[추정, →05 Q7]`. 샘플러는 Shared: Wrap 권장 `[추정]` |
| 비용 | G1: 샘플 2~3, ALU 낮음 / G3: Height 그래프 ×3 `[추정, →02 §4]` |
| 한계 | 노멀맵만으로는 자기 그림자·시차가 없음 → 그레이징 조명에서 "그려진" 느낌 가능(→05 Q2). 원경 specular aliasing → 거리 페이드 필수. `NormalFromHeightmap`의 5.8 핀 구성 `[미확인]` |

#### MF_ClayColor

| 항목 | 내용 |
|---|---|
| 입력 | `BaseTint`(V3), `VariationAmount`, `T_Macro`(저주파 변이, 마스크 텍스처 B채널 공유 가능), `SmudgeColor`, `SmudgeAmount`, `Cavity`(Fingerprint 출력) |
| 출력 | `BaseColor` |
| 노드 | `Lerp`(BaseTint, BaseTint×(1−Var), Macro) → `Lerp`(…, SmudgeColor, Mask.A×SmudgeAmount) → (선택) `Multiply`(Lerp(1, 0.9, Cavity)) |
| 좌표계 | 매크로는 큰 스케일 UV/World, 지문과 다른 스케일로 반복 은폐 →02 Q6 |
| 텍스처 | 0~1(마스크 텍스처 공유 시 추가 샘플 없음) |
| 비용 | 낮음 |
| 한계 | 색 변동 폭(±3~8%) 등 수치는 `[추정]` →01 §3 |

#### MF_ClayRoughness

| 항목 | 내용 |
|---|---|
| 입력 | `RoughBase`, `RoughPolished`, `RoughCavity`, `PolishMask`(Mask.G), `Height/Cavity`, `SpecOcclusion`(bool) |
| 출력 | `Roughness`, (선택) `Specular` |
| 노드 | `Lerp`(RoughBase, RoughPolished, PolishMask) → `Lerp`(…, RoughCavity, Power(OneMinus(Height),2)) → `Clamp` |
| 비용 | 낮음 |
| 한계 | Epic 문서는 표면 변동을 Specular가 아닌 Roughness로 넣으라고 권장 `[확인(발췌): physically-based-materials]` → Specular는 0.5 고정 기본, spec occlusion은 선택. 권장 범위(0.35~0.9)는 `[추정]` |

#### MF_ClayDeformation (캐릭터·특수 소품 전용, 기본 Off)

| 항목 | 내용 |
|---|---|
| 입력 | `LowFreqAmp`(cm), `LowFreqScale`, `BoilAmp`(mm 수준), `T_Noise3D` 또는 2D 노이즈 텍스처, `VertexColor.R` 마스크, `Seed`, `Coords`(Local/PreSkinned) |
| 출력 | `WPO`(World Position Offset) |
| 노드 | `TextureSample`(노이즈, PreSkinned/Local 좌표 + Seed 오프셋) → `Subtract(0.5)` → `Multiply(Amp)` → `Multiply(VertexNormalWS)` → `Multiply(VertexColor.R)` → (선택) `ShadowPassSwitch`로 그림자 패스 오프셋 0 `[추정]` |
| 좌표계 | 노이즈 샘플은 PreSkinned/Local, 방향은 현재 `VertexNormalWS` →03 Q4 |
| 텍스처 | 노이즈 1장(Noise 노드 대신 베이크 텍스처 — WPO는 Depth/Shadow/Velocity 패스에서도 재평가되므로 ALU 노이즈 비용이 배가됨 `[추정, →03 Q7]`) |
| 비용 | 낮음~중간 `[추정]`. VSM 캐시 무효화 동반 |
| 필수 설정 | 머티리얼 `Max World Position Offset Displacement`를 진폭 최댓값으로 지정 `[확인: working-with-nanite-content 발췌]`, 컴포넌트 `World Position Offset Disable Distance`(5.8에서 Skinned Mesh에도 추가 `[확인: tomlooman 5.8 정리]`) |
| 한계 | 법선 미갱신 → 굴곡이 셰이딩에 안 보임(같은 노이즈를 Pixel 단계 Height로 재사용하거나 진폭을 작게 유지). Collision·Lumen SW RT 미반영. 12Hz 스텝 boiling은 스텝 프레임에 큰 속도 벡터 → TSR/모션블러 영향 →04 §2.2 |

### 2.3 마스터 머티리얼 결선 (요약)

```
MF_ClayCoords ──┬──────────────► MF_ClayFingerprint ─┬─ NormalTS ───────────────► Normal
                │                      ▲              ├─ Height/Cavity ─┬──────► MF_ClayRoughness ─► Roughness
                │  MF_ClayStopMotionSeed┘(UV 지터)      │                 └──────► MF_ClayColor ─────► Base Color
                │                                      └─ Cavity ──────────────► Ambient Occlusion (Lumen 조건 확인 필요, Codex 01-11)
                └──(Static Switch: UseDeformation)───► MF_ClayDeformation ─────► World Position Offset
Const 0 ─► Metallic ;  Param Specular(0.5) ─► Specular
(캐릭터 MI 전용) Shading Model = From Material Expression + Shading Model 노드(StaticSwitch: Default Lit / Subsurface) — Codex 01-02 지적 반영
```

- SSS: Substrate Blendable GBuffer(신규 프로젝트 기본으로 보고됨)에서 **Profile 없는 per-pixel MFP Diffusion은 제한**, Wrap·Profile은 별도 경로라는 Epic 개발자 답변 `[확인(포럼): 2838173, 2719356 / Codex 01-03]`. 캐릭터는 Wrap(레거시 `Subsurface`)부터 시작하고 Profile은 히어로 클로즈업에서 A/B 후 결정.
- Material Layers는 Substrate와 결합 시 Experimental → 사용하지 않음 →01 §3.

---

## 3. 접근법 비교 (A / B / C)

정의(브리프):
- **A — Texture-based**: 텍스처 지문·노멀 + 기본 PBR + 최소 WPO
- **B — Procedural**: 프로시저럴 노이즈 + 파라미터 기반 표면 변화 + WPO 형상 변형
- **C — Hybrid**: 수작업 텍스처 + 프로시저럴 디테일(베이크 포함) + 사전 조형 메시 + 제한적 WPO·Morph Target

> 아래 평가는 개별 문서의 정성 분석을 합친 것이다. **GPU 비용 서열은 미측정 `[추정]`** 이며 07 Phase 2에서 측정해 확정한다.

| 항목 | A Texture | B Procedural | C Hybrid |
|---|---|---|---|
| 시각적 품질(근거리) | 중상: 스캔/스컬프트 지문의 불규칙성이 좋음(→02 Q3). 실루엣은 단조로울 수 있음 | 중: 무한 해상도지만 "손으로 누른" 불규칙성 재현이 어렵고, WPO 굴곡은 법선 미갱신으로 셰이딩에 덜 보임(→03 Q1) | **상**: 메시 굴곡 + 텍스처 지문 + 동적 boiling을 대역별로 분담 |
| 시각적 품질(원거리) | 상: 밉맵으로 안정적 | 하~중: 고주파 노이즈 앨리어싱, DDX/DDY 아티팩트 | 상 (A와 동일 + 거리 페이드) |
| 구현 난이도 | 낮음 | 중~높음 (노이즈 튜닝, WPO 부작용 처리, 노멀 재구성) | 중 (파이프라인 설계 1회, 이후 반복) |
| 필요한 아트 리소스 | 중: 지문 텍스처 세트(공용 몇 장) + 에셋별 UV | **낮음**: UV 없이도 가능 | 중: 공용 지문 세트 + 대략적 스컬프트/굽기(Modeling Mode Displace, Geometry Script `Apply Perlin Noise To Mesh` 활용 가능 `[확인: Geometry Script API 문서, 버전차 5.1~5.3]`) |
| 런타임 GPU 비용 | **낮음** `[추정]` | **높음** `[추정]` — Noise 레벨당 ~53~143 instr `[확인: ENoiseFunction]`, PerturbNormalHQ ×3, WPO가 여러 패스에서 재평가, VSM 캐시 무효화 | 낮음~중간 `[추정]` — 출시물은 베이크, WPO는 캐릭터만 |
| 메모리 | 중 (텍스처) | 낮음 | 중 (A와 비슷 + 노이즈 텍스처 1~2장) |
| 캐릭터·환경 확장성 | 중: 에셋마다 UV·텍스처 작업 | 상: 파라미터만으로 확장 | 상: 공용 MF + MI 프리셋 + 좌표 모드 |
| Lumen/VSM/Nanite 호환 | 상 | 하 (WPO→DF 미반영, VSM 무효화) | 상 (배경 WPO 금지, 캐릭터만 동적) |
| 스톱모션 boiling | UV 지터/텍스처 플립으로 가능 | 쉬움 | 쉬움 (시드 UV 지터 + 선택적 소진폭 WPO) |
| 유지보수성 | 상 (단순) | 중 (노드 그래프 복잡, 성능 회귀 위험) | 중상 (함수 분리로 관리, 베이크 파이프라인 유지 필요) |
| 주된 위험 | 반복 패턴, 에셋별 UV 부담, 실루엣 단조 | 성능, 그림자/GI 불일치, 품질 편차 | 파이프라인 복잡도, 베이크 갱신 누락 |

### 3.1 판단

- B를 **출시 파이프라인으로 단독 채택하는 근거는 찾지 못했다.** Epic도 고비용 Noise는 룩 개발 후 베이크하라고 권고한다 `[확인: Epic tech blog 2016, 버전차 UE4]`. 단, B는 **룩 개발 도구로서 가치가 크다**(UV 없이 즉시 검증, 파라미터 탐색).
- A는 가장 싸고 안전하지만 손으로 빚은 실루엣(저주파)이 비어 있다. 이 공백을 메시 굽기로 채우면 사실상 C가 된다.
- 따라서 결론은 **"C(Hybrid)를 기본, B를 룩 개발·베이크 소스, A를 배경 경량 마스터"** 의 조합이다. 이것은 사전 가정이 아니라 위 표의 비용·호환성 항목에서 도출한 것이며, **07 Phase 2의 A/B/C 측정에서 C가 A 대비 유의한 GPU 증가 없이 품질 이득을 보이는지로 확정**한다.

### 3.2 대상별 적용 매트릭스

| 대상 | 마스터 | 좌표 | 지문 | 굴곡 | boiling | SSS | Nanite |
|---|---|---|---|---|---|---|---|
| 주인공 동물 | M_Clay_Master | UV | 베이크 BC5 + 마스크 | 스컬프트 메시 + Morph + 소진폭 WPO(선택) | UV 지터(+WPO 선택) | Wrap 선택 | ✕ |
| NPC 동물 | M_Clay_Master | UV / PreSkinned | 공용 | 메시 + Morph | UV 지터 | 없음 | ✕ |
| 움직이는 소품/퍼즐 기믹 | M_Clay_Master | Local | 공용 | 메시 굽기 | UV 지터 | 없음 | 상황별 |
| 정적 소품·유적 | M_Clay_Env_Lite | World Triplanar | 베이크 | **메시 굽기(Nanite)** | 없음 또는 매우 느림 | 없음 | ○ |
| 지형·자연환경 | M_Clay_Env_Lite (+Landscape 레이어) | World | 베이크 + 매크로 변이 | 메시/Landscape | 없음 | 없음 | ○ |
| 식생 | 경량 | World/Local | 약하게 | 메시 | 바람 WPO 입력을 12Hz 스텝으로 교체(→04 §3) | 없음 | 5.7+ Nanite Foliage는 Experimental `[버전차: 5.7 RN]` |

---

## 4. 에이전트 결과 간 중복·모순 정리

| 주제 | 상충/중복 내용 | 정리 |
|---|---|---|
| 5.8 핫픽스 | A·B·E: 5.8.1 확인 / C·D: 5.8.2도 언급(D는 원문 미확인 표시) | **5.8.1은 확인, 5.8.2는 [미확인]**으로 통일 |
| "Lumen Lite" 명칭 | 보도명 Lumen Lite / E: 공식 문서상 Lumen **Medium** 품질(Beta) | 공식 용어 "Lumen Medium(보도명 Lumen Lite), Beta"로 통일 `[확인: tomlooman 5.8 정리, lumen-performance-guide 발췌]` |
| Blender Stepped F-Modifier 대응 (Codex X-07, F-01) | F: "불가(우회)" / D: "근사" | **근사 가능**으로 통일: Curve Editor **Bake Filter**(`UCurveEditorBakeFilter`, 5.8 API `[확인: Codex 리뷰 인용]`)로 일정 간격 bake → 생성 키 Constant. Blender 같은 **비파괴 modifier 스택**의 직접 동등물은 `[미확인]`. 런타임은 Step 자산·스로틀로 근사 |
| Normal Map 음각 반전 (Codex X-02) | F: "Height 단계에서만" / B: Normal R·G 반전 | 통일: Height 반전이 원칙이며, **높이장에서 파생된 Normal에 한해** 디코딩된 XY 동시 반전도 수학적으로 같은 결과. G만 반전은 규약 변환 |
| WPO와 그림자 (Codex X-01) | F: "WPO는 기본 그림자에 반영 안 됨" / C·E: VSM이 WPO 때문에 재렌더 | 통일: **래스터 그림자(VSM 포함)는 WPO를 반영해 다시 그린다(그래서 캐시가 무효화됨).** 반영되지 않는 것은 Collision, Mesh Distance Field(Lumen SW RT·DF 그림자/AO), 그리고 Rigid/Static 캐시 설정 시의 그림자 갱신 `[확인(발췌): VSM 문서, lumen-technical-details]` |
| Height→Normal 입력 타입 (Codex X-04) | C·F: 스칼라 Noise를 `NormalFromHeightmap`에 / B: TextureObject 전용 | `NormalFromHeightmap`은 TextureObject 전용. 스칼라 Height는 PerturbNormalHQ(3위치 평가) 또는 DDX/DDY |
| Pre-skinned Normal 이름 (Codex X-05) | B: `UMaterialExpressionPreSkinnedLocalNormal` / C: `...PreSkinnedNormal` | 공식 클래스는 `UMaterialExpressionPreSkinnedNormal`(UI: Pre-Skinned Local Normal) |
| "베이크하면 런타임 0" (Codex X-06) | B·C 일부 표현 / E: 텍스처 샘플 대역폭 인정 | "**런타임 생성·변위 평가 비용이 사라질 뿐**, 텍스처 조회·지오메트리 렌더·스트리밍 비용은 남는다"로 통일 |
| Noise 비용 수치 (Codex X-03) | B: 현행 ENoiseFunction 문서 / F: 4.26 문서 / E: "Noise는 메모리·대역폭 없음" | 출처는 **ENoiseFunction 현행 문서**로 통일. ALU 전용(Gradient/Value/Voronoi)과 **Texture Based(Simplex ~77 instr + 4 lookup, Fast Gradient 3D Texture ~16 instr + 1 lookup)를 분리** — 후자는 텍스처 대역폭 비용이 있다. 5.8 셰이더 컴파일러 실측 아님 |
| "Improved Perlin" | 브리프 개요: Blender 4.x Noise 변경 / F: 2.8 영상의 레거시 Noise Basis | F의 해석 채택: 영상은 Blender 2.8(2019) 튜토리얼이므로 4.x 변경과 무관 `[확인: YouTube 메타데이터, Blender 4.0 릴리스 노트]` (영상 내부 사용은 `[추정]`) |
| Nanite Tessellation | C: Experimental로 간주 / E: 5.8에 VSM 관련 Tessellation CVar 추가 | 모순 아님. 5.8에서 관련 CVar 추가는 확인, Production Ready 근거 없음 → **Experimental 간주** |
| Substrate 기본값 | A: 5.7부터 기본, 5.8 변경 근거 없음 | 5.8 신규 프로젝트에서 직접 확인 필요(→07 Phase 0) |
| SSS의 필요성 | A 원문의 "80~90%", "MFP SSS 미지원" | Codex 01-03·01-07 지적 수용: 정량 표현 삭제, Blendable 제한은 per-pixel MFP Diffusion에 한정 |

---

## 5. Blender(SouthernShotty) → Unreal 핵심 대응 요약

전체 표는 `_brief/F_Blender_Mapping.md` §2(22항목). 브리프가 특히 요구한 5개 항목:

| Blender | Unreal 5.8 | 정확도 | 핵심 차이 |
|---|---|---|---|
| **Bump Node** (Strength/Distance/Invert) | Height × Distance → `PreparePerturbNormalHQ`→`PerturbNormalHQ`(World normal) 또는 `NormalFromHeightmap`(Texture Object 전용) / Strength = 기본 노멀과 `Lerp` + `Normalize` | 근사 | Distance는 단위가 달라 값 복사 불가, 시각 재조정 |
| **Height → Normal** | 런타임: `PerturbNormalLQ`(DDX/DDY, 블록 아티팩트) / `PerturbNormalHQ`(3회 평가) / `NormalFromHeightmap`(오프셋 샘플) · 오프라인: 베이크 → BC5 | 근사 | 출시물은 베이크 권장 |
| **Inverted Fingerprint Height** | Height × −1 (또는 `OneMinus`); 베이크된 노멀이면 R·G 동시 반전 | 동일(결과) | G만 반전 ≠ 음각 |
| **Displacement Modifier vs WPO** | Modifier = CPU 실제 형상, 법선 재계산 / WPO = GPU 정점 오프셋, 법선·Collision·DF 미반영, VSM 무효화. 정적 대응은 Modeling Mode **Displace** 툴(Perlin 레이어) 또는 Geometry Script 굽기 `[확인(발췌): displace-tool 문서]` | 정적: 동일 / 동적: 근사 | 정점 밀도 의존 |
| **Constant Interpolation** | Sequencer 키 `Constant` / AnimSequence `Interpolation = Step` `[확인(발췌): EAnimInterpolationType]` | 동일에 가까움 | FBX 임포트 커브는 Linear 가정 → Step 지정 필수, **URO의 skipped-frame 보간이 Step을 다시 매끈하게 만들 수 있음** `[확인: Epic 직원 포럼 답변 2543609]`. 24fps 자산 + Step은 그 자체로는 초당 24포즈 — on twos가 되려면 12fps 샘플이거나 두 샘플씩 같은 포즈여야 함(Codex 04-09) |
