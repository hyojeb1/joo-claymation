# 04 — Stop-motion Rendering & Animation (UE 5.8)

> Agent D / 작성일 2026-11-23 / Research Only (코드·프로젝트 수정 없음)
> 태그 규칙: `[확인: URL]` 직접 확인 · `[버전차: 5.x 문서]` · `[추정]` · `[미확인]`
> **검증 방식 주의:** dev.epicgames.com 문서는 Cloudflare 챌린지로 직접 다운로드가 차단되어, Epic 공식 문서는 **검색 엔진 발췌문**으로 확인했다(`[확인(발췌): URL]`로 표기). Epic 포럼(Discourse JSON)과 서드파티 CVar 위키는 원문을 직접 읽었다. UE 소스코드(GitHub 비공개 저장소)는 직접 열람하지 못했다 → 소스 수준 주장은 포럼 내 Epic 직원 인용·CVar 위키 발췌에 의존.

---

## 요약

1. **UE 5.8은 정식 출시됨**(2026-06-17 포럼 공지, 5.8.1/5.8.2 핫픽스 존재). "12fps·스텝 애니메이션" 전용 신기능은 **직접 확인한 자료(출시 공지 원문·릴리스 노트 검색 발췌)에서 발견하지 못했다**(릴리스 노트 전문은 미열람이므로 부재를 단정하지 않음). 관련 변화는 Sequencer/Curve Editor 통합 선택·필터, 실험적 Sequencer animation mixer, Control Rig Physics/Dynamics, Direct Mesh Controls(Experimental), Skeletal Editor 확장 정도. [확인: https://forums.unrealengine.com/t/unreal-engine-5-8-released/2729274]
2. 스톱모션은 4개 층으로 분리해서 다뤄야 한다: **(1) 포즈 홀드**(스켈레탈 애니메이션 스텝), **(2) 표면 boiling**(머티리얼/형상 미세 변동), **(3) 카메라·배경**, **(4) 실제 렌더 FPS**. 렌더는 60FPS 유지, 시각 요소만 12Hz로 "샘플링"하는 것이 게임에 맞는 구조다. [추정 — 설계 판단]
3. 포즈 홀드의 기본 도구는 **`UAnimSequence::Interpolation = Step`**(`EAnimInterpolationType::Step`)이다. 단, **블렌드/상태 전환·IK 등 그래프 후처리는 여전히 매 프레임 연속**이고, **URO(Update Rate Optimizations)가 켜져 있으면 Step이 다시 보간되어 무너진다**(Epic 직원 확인). [확인: https://forums.unrealengine.com/t/making-bones-teleport-in-an-exporter-skeletal-animation/2543609]
4. 최종 포즈 전체를 "멈추는" 후보는 **컴포넌트 수준 업데이트 스로틀**(URO 파라미터 조정 또는 `SetComponentTickInterval`)이다. 단 두 단계를 **분리**해야 한다: **(a) 60fps 고정 환경의 URO 룩 프로토타입**(`a.URO.ForceAnimRate`+`a.URO.DisableInterpolation` — "지원 가능한 메시"에만 적용, 즉시 검증 가능)과 **(b) 가변 FPS에서도 전역 12Hz 시계와 포즈 평가 프레임을 동기화하는 스케줄러**(URO는 **프레임 단위** `UpdateRate`/`EvaluationRate`/`ShiftBucket`로 동작하므로 시간 기반 OnStep과의 연결 절차가 **미설계·미검증** — 검증 과제 T12). MPC 갱신은 머티리얼 값만 바꾸며 AnimGraph 평가 프레임을 제어하지 않는다. [확인(발췌)/미확인 — 1.3 참조]
5. 단순 `Time` 노드 양자화(`Floor(Time*12)/12`)는 머티리얼 boiling에는 쓸 수 있지만 **스켈레탈 포즈에는 적용 불가**, 캐릭터별 위상·애니 스텝과의 동기화도 안 된다. 권장: **전역 스텝 시계 → Material Parameter Collection(MPC) 스칼라 1개**, 개체별 위상은 **Custom Primitive Data**. [확인(발췌)/추정]
6. **Animation Budget Allocator**는 실재하지만 성능용(중요도 기반 스킵·보간)이라 스타일 도구로 부적합. **Pose Snapshot**은 실재하나 스톱모션 홀드엔 우회적. Sequencer는 Constant 키 + `Frame Locked` 평가/`Lock to Display Rate`로 시네마틱에만 권장(후자는 `SetMaxFPS`로 게임 FPS 자체를 제한). [확인(발췌)/확인]
7. **Motion Blur는 사실상 끄는 것을 권장**(아트 선택): 스텝 순간 본 변형 속도가 1프레임에 몰려 스텝 프레임에만 번짐이 튈 수 있다. 단 캡슐/컴포넌트 이동·카메라 이동은 60Hz로 계속 속도를 만들므로 "홀드 프레임 속도 = 0"은 정지 컴포넌트·정지 카메라일 때만 성립. 일반 opaque 캐릭터에 대해 **검증된 오브젝트별 모션블러 opt-out은 확보하지 못했다**(전역 `Motion Blur Amount = 0` 권장과는 별개 문제). 픽셀 단계 boiling도 TSR 고스팅 위험이 있어 `Has Pixel Animation` 비교 테스트가 필요. [확인(발췌)/추정]
8. 게임플레이(캡슐 이동·충돌·입력)는 풀 레이트, **메시 표현만 스텝**. 루트모션·물리(Physics Asset/cloth)·AnimNotify 타이밍은 스로틀과 충돌하므로 캐릭터 설계 단계에서 "루트모션 최소화, 물리 시뮬 본 최소화"를 권장. [추정 — 근거는 본문 포럼 사례]

---

## 0. UE 5.8 존재 및 관련 변화 확인

| 항목 | 내용 | 상태 |
|---|---|---|
| 5.8 출시 | 2026-06-17 Epic 포럼 공지 "Unreal Engine 5.8 Released" | [확인: https://forums.unrealengine.com/t/unreal-engine-5-8-released/2729274] |
| 릴리스 노트 | `unreal-engine-5-8-release-notes` 페이지 존재(검색 확인). 본문은 Cloudflare로 직접 열람 실패 | [확인(발췌): https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes] |
| 핫픽스 | 5.8.1(260+ 수정), 5.8.2 — 5.8.2에서 "Animation Sequence/Montage 에디터 타임라인 클릭 시 해당 프레임으로 스크럽되지 않던 문제" 수정(검색 발췌) | [확인(발췌): https://forums.unrealengine.com/t/5-8-1-hotfix-released/2738864] / 5.8.2 항목은 [미확인 원문] |
| 애니메이션 관련 5.8 | Skeletal Editor 확장, Control Rig Physics + 새 Dynamics solver, Direct Mesh Controls | [확인: 포럼 공지 원문] |
| Sequencer 관련 5.8 | 자동 애니메이션 bake/rebake, Curve Editor·Sequencer 통합 선택/필터/탐색, 실험적 animation mixer(AnimBP 슬롯 지정 가능), 실험적 Animation Layering 플러그인 | [확인(발췌): 5.8 릴리스 노트/공지 검색 발췌] |
| Toon Shader | 5.8 공지에 "new Toon Shader"(보도상 Substrate Toon Shading, Experimental) — 본 과제(애니메이션)와 직접 관련 없음 | [확인: 포럼 공지 원문] |
| 스텝 애니메이션 전용 기능 | 직접 확인한 자료에서 5.8 신규 항목 **발견 못함**(부재 단정 아님) | [미확인 — 릴리스 노트 전문 미열람] |
| Curve Editor Bake Filter | `UCurveEditorBakeFilter`(Bake Interval / `bUseSnapRateForInterval` / `custom_range_override`) — 5.8 API 페이지 존재는 교차리뷰가 제시, 본 재확인은 4.26 API·현행 Python API 발췌 | [버전차: 4.26 API https://docs.unrealengine.com/4.26/API/Editor/CurveEditor/Filters/UCurveEditorBakeFilter/index.html], [확인(발췌): https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/CurveEditorBakeFilter] |
| UAF(Unreal Animation Framework/AnimNext) 5.8 상태 | 검색 결과 없음 | [미확인] |

> 이하 본문에서 인용하는 API 문서는 대부분 버전 무관 경로(`/API/Runtime/...`, 현재 최신판) 또는 4.26/4.27/5.0/5.1 문서다. 5.8에서 시그니처가 바뀌었는지는 확인하지 못했으므로 4.x/5.0~5.1 문서 인용은 `[버전차]`로 표기한다.

---

## 1. 포즈를 일정 프레임 유지 (Pose Hold, "on twos/threes")

### 1.1 실재 여부 점검표

| 수단 | 실재 | 근거 | 스톱모션 적합도 |
|---|---|---|---|
| `UAnimSequence::Interpolation` (`EAnimInterpolationType::Linear / Step`) | ✅ | [확인(발췌): https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EAnimInterpolationType] | ★★★ 자산 단위. 가장 단순 |
| `UAnimationBlueprintLibrary::SetAnimationInterpolationType` (에디터 스크립팅) | ✅ | [버전차: 4.27 문서 https://docs.unrealengine.com/4.27/en-US/BlueprintAPI/AnimationBlueprintLibrary/Interpolation/SetAnimationInte-/] — Editor 모듈(AnimationModifiers)이라 **런타임용 아님**. 포럼에서도 런타임 그래프에서 노드를 찾지 못했다는 보고 [확인: https://forums.unrealengine.com/t/set-animation-interpolation-type-for-a-stepped-animation-look/156453] | 일괄 변환(에디터 유틸)용 |
| FBX Import `Custom Sample Rate` / `Snap to Closest Frame Boundary` / `Use Default Sample Rate` | ✅ | 포럼·이슈 트래커·CVar 위키 [버전차: UE4~5.4 커뮤니티 자료, https://forums.unrealengine.com/t/reimport-for-animation-sequence-does-not-respect-use-default-sample-rate-checkbox/381667] | 12fps로 재샘플링해 키 자체를 줄이는 용도 |
| Sequence Evaluator (`FAnimNode_SequenceEvaluator`, `Explicit Time`, `Teleport To Explicit Time`) + `USequenceEvaluatorLibrary::SetExplicitTime` | ✅ | [확인(발췌): https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/AnimGraphRuntime/FAnimNode_SequenceEvaluator], [버전차: 5.1 Python https://docs.unrealengine.com/5.1/en-US/PythonAPI/class/AnimNode_SequenceEvaluator.html], 라이브러리는 "Experimental" 표기 [확인(발췌): https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/AnimGraphRuntime/USequenceEvaluatorLibrary] | AnimBP 시간 양자화 |
| URO — `USkinnedMeshComponent::bEnableUpdateRateOptimizations`, `FAnimUpdateRateParameters`(`SetTrailMode`, `SetLookAheadMode`, `bInterpolateSkippedFrames`, `MaxEvalRateForInterpolation`), `OnAnimUpdateRateParamsCreated` | ✅ | [확인(발췌): https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FAnimUpdateRateParameters], [버전차: 4.26 https://docs.unrealengine.com/4.26/en-US/API/Runtime/Engine/Components/USkinnedMeshComponent/bEnableUpdateRat-/index.html], Epic 직원 예제 [확인: https://forums.unrealengine.com/t/making-bones-teleport-in-an-exporter-skeletal-animation/2543609] | ★★★ 최종 포즈 전체 홀드(C++ 필요) |
| CVar `a.URO.Enable`, `a.URO.Draw`, `a.URO.ForceAnimRate`, `a.URO.ForceInterpolation`, `a.URO.DisableInterpolation` | ✅ | [버전차: 5.4.4 CVar 위키(서드파티, 소스 발췌 포함) https://indxzero.github.io/ue544cvarwiki/articles/a.uro.forceanimrate 외] | 디버그/프로토타입용(전역 적용) |
| `UActorComponent::SetComponentTickInterval` / `FTickFunction::TickInterval` | ✅ | [확인(발췌): https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UActorComponent/SetComponentTickInterval], [버전차: 4.27 https://docs.unrealengine.com/4.27/en-US/API/Runtime/Engine/Engine/FTickFunction/TickInterval/] | Blueprint만으로 가능한 시간 기반 스로틀(스켈레탈 메시에서의 동작은 [미확인 → 테스트 T2]) |
| Animation Budget Allocator (`USkeletalMeshComponentBudgeted`, `a.Budget.*`, `FAnimationBudgetAllocatorParameters`) | ✅ (플러그인) | [확인(발췌): https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-budget-allocator-in-unreal-engine], Epic 직원 답변 [확인: https://forums.unrealengine.com/t/animationbudgetallocator-doesnt-utilize-interpolation-on-registered-components-and-it-feels-like-framerate-drop-what-is-a-proper-way-to-address-it/2663219] | ✗ 성능 도구. 고정 레이트 아님 |
| Pose Snapshot (`UAnimInstance::SavePoseSnapshot`, `SnapshotPose`, `FPoseSnapshot`, AnimGraph `Pose Snapshot` 노드) | ✅ | [확인(발췌): https://dev.epicgames.com/documentation/unreal-engine/animation-pose-snapshot-in-unreal-engine] | △ 우회적 |
| Sequencer Constant 키 / `EMovieSceneEvaluationType::FrameLocked` / `Lock to Display Rate` | ✅ | [확인(발췌): https://dev.epicgames.com/documentation/unreal-engine/keys-and-curves-in-unreal-engine], [버전차: 4.26/5.0 Python `MovieSceneEvaluationType` https://docs.unrealengine.com/5.0/en-US/PythonAPI/class/MovieSceneEvaluationType.html], Lock to Display Rate 동작 Epic 직원 설명(2026-03) [확인: https://forums.unrealengine.com/t/sequencer-lock-to-display-rate/2713942] | 시네마틱 전용 |
| 서드파티: Fab "Stepped Animation Primer", NESteppedAnimation | 존재(검색 확인) | 업데이트 레이트 스로틀 + 보간 비활성 방식이라고 설명(기본 8fps) [확인(발췌): https://www.fab.com/listings/9bb88393-603e-457f-9296-0b77715e7b6e] | 참고용. 5.8 호환 [미확인] |

### 1.2 방식별 상세

#### A. 자산 단계: `Interpolation = Step` (+ 12fps 키)
- 방법: Animation Sequence 에디터 → Asset Details → Animation → `Interpolation: Step`. 키는 12fps(또는 24fps on twos)로 작성. 포럼 사례: 30fps 자산을 Step + `Rate Scale` 조정, 또는 `Custom Sample Rate = 12` 재임포트. [확인: https://forums.unrealengine.com/t/animation-framerate-make-it-jagged/453045]
- **왜 Step이 필수인가:** Blender에서 Constant로 홀드한 키를 FBX로 내보내면 UE는 **임포트 커브를 Linear로 가정**한다(Epic 직원 답변). 동일 값 홀드 키 사이는 문제없지만, 홀드 끝→다음 포즈로 넘어가는 마지막 1프레임 구간이 선형 보간되어 "번짐"이 생긴다. [확인: https://forums.unrealengine.com/t/making-bones-teleport-in-an-exporter-skeletal-animation/2543609]
- 한계
  - Interpolation은 **시퀀스 전체 단위**. 한 시퀀스 안에서 Linear/Step 혼합 불가(Epic 직원: 혼합 필요 시 Control Rig로 bake 후 커브 탄젠트 편집). [확인: 동 URL]
  - **URO와 충돌**: URO가 켜지면 스킵 프레임 보간 때문에 Step이 다시 매끈해짐 → `a.URO.DisableInterpolation 1`(전역) 또는 메시별 URO 파라미터 오버라이드 필요. [확인: 동 URL, https://forums.unrealengine.com/t/update-rate-optimizations-smoothing-out-step-interpolations/2456347]
  - **블렌드는 여전히 연속**: Blend Space, 상태 전환 크로스페이드, Montage blend in/out, Layered blend, IK/Look-At/Control Rig 후처리는 매 프레임 연속값이 나오므로 "스텝된 두 포즈 사이를 매끈히 블렌드"하는 중간 포즈가 보인다. [추정 — AnimGraph 평가 구조상]
  - Sequencer에서 표시 레이트 ≠ 자산 레이트일 때 Step 프레임 드롭(1-1-2 패턴) 보고(UE4.25 시절). [버전차: UE4 포럼 https://forums.unrealengine.com/t/sequencer-drops-stepped-limited-animation-frames/151128]
- 가능 여부: ✅ / 구현 난이도: **낮음**(에디터 설정만). 단, 그 자체로는 "완전한" 스톱모션이 아님.

#### B. AnimBP 시간 양자화 (Sequence Evaluator)
- 방법: `Sequence Player` 대신 `Sequence Evaluator`(또는 `Blend Space Evaluator`)를 쓰고 `Explicit Time ← QuantizedTime` 입력. `QuantizedTime = Floor(AccumTime * StepRate) / StepRate`.
- `Teleport To Explicit Time = true`면 시간을 "진행"시키지 않아 **노티파이·루트모션이 스킵**된다(5.1 문서 설명). false면 PlayRate를 역산해 진행. [버전차: 5.1 Python 문서 https://docs.unrealengine.com/5.1/en-US/PythonAPI/class/AnimNode_SequenceEvaluator.html], 루트모션 관련 포럼 보고 [확인(발췌): https://forums.unrealengine.com/t/single-frame-animation-does-not-extract-root-motion/2507015]
- 한계: 노드 단위라 **상태머신 전환·블렌드·IK는 여전히 연속**. 모든 재생 노드를 Evaluator로 바꾸면 Sync Group/Montage 등 표준 기능을 상당 부분 포기. [추정]
- 가능 여부: ✅ / 구현 난이도: **중**(AnimBP 구조 재설계 필요, Blueprint만으로 가능).

#### C. 컴포넌트 수준 스로틀 — URO 강제 (권장 본안)
- 원리: URO는 "N 프레임마다 애님 평가, 그 사이는 보간 또는 정지(freeze)". `FAnimUpdateRateParameters::bInterpolateSkippedFrames`의 문서 설명이 바로 "스킵 프레임을 보간할지 **얼릴지**"이다. [확인(발췌): https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FAnimUpdateRateParameters]
- **Update와 Evaluation은 별개 레이트**: `UpdateRate`(애님 Update/틱 주기, 1=매 프레임, 2=2프레임마다…)와 `EvaluationRate`(포즈 평가 주기, `UpdateRate`의 배수여야 함)가 분리되어 있고, `ShiftBucket`(`EUpdateRateShiftBucket`)이 어느 카운터로 위상(shift)을 계산할지 정한다. 즉 "포즈 평가 12Hz"가 곧 "Update(시간 진행·Notify·루트모션 추출) 12Hz"를 뜻하지 않는다. [확인(발췌): https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FAnimUpdateRateParameters?lang=en-US], [버전차: 4.26 https://docs.unrealengine.com/4.26/en-US/API/Runtime/Engine/Engine/FAnimUpdateRateParameters/EvaluationRate/index.html]
- `SetTrailMode`: "원래 동작 — 프레임을 스킵하고 스킵한 시간을 추적했다가 따라잡음". `SetLookAheadMode`: "루트모션을 처리"하는 모드. [버전차: 4.26 문서 https://docs.unrealengine.com/4.26/en-US/API/Runtime/Engine/Engine/FAnimUpdateRateParameters/index.html]
- 구현 경로(Epic 직원 제시): `USkeletalMeshComponent::OnAnimUpdateRateParamsCreated` 델리게이트에 바인딩 → 파라미터 오버라이드(예시는 `MaxEvalRateForInterpolation` 설정), 또는 `RefreshBoneTransforms`의 `bShouldInterpolateSkippedFrames` 조건 수정. **C++ 필요.** [확인: https://forums.unrealengine.com/t/making-bones-teleport-in-an-exporter-skeletal-animation/2543609]
  - 주의: 이 예시는 **보간 억제용**이지 전역 시계 동기화 구현이 아니다. Created 델리게이트에서 한 번 설정한 값이 이후 엔진의 매 프레임 레이트 재계산(`SetTrailMode` 호출 등)에 덮어쓰이지 않고 유지되는지 [미확인 → T12].
- 디버그: `a.URO.ForceAnimRate N`(“N 프레임마다 평가… **그렇게 할 수 있는 메시에 한해**(for those meshes that can do it)… 일부 경우 1프레임을 30fps로 간주”), `a.URO.Draw 1`(색 박스 시각화), `a.URO.DisableInterpolation 1`. 이 CVar들은 Epic 공식 Console Variables Reference에도 실재(리뷰 확인, 현재 페이지는 5.9 기준). [버전차: 5.4.4 CVar 위키 https://indxzero.github.io/ue544cvarwiki/articles/a.uro.forceanimrate]
  - → **프로토타입(60fps 고정 환경 한정)**: C++ 없이 `a.URO.ForceAnimRate 5` + `a.URO.DisableInterpolation 1`로 룩을 즉시 검증할 수 있다. 단 "지원 가능한 메시" 조건이 있어 모든 메시의 최종 평가율이 보장되지 않으며, 전역 명령이라 제품 해법이 아니다. [추정 — 테스트 T1]
- 핵심 장점: AnimGraph **최종 출력 포즈(블렌드·IK 포함)** 자체가 홀드됨 → 진짜 스톱모션 느낌. 동시에 애님 CPU 비용이 줄어듦(평가 횟수 1/5). [추정]
- 핵심 한계
  - URO 레이트는 **프레임 수 단위**. 60fps에서 5프레임=12Hz지만, 45fps로 떨어지면 9Hz, 120Hz 모니터면 24Hz. 시간 고정이 필요하면 매 프레임 현재 FPS로 레이트를 재계산하거나(D안) 자체 누산기 필요. [추정; CVar 설명 "In some cases a frame is considered to be 30fps"는 확인]
  - URO는 원래 거리/가시성 기반 LOD 시스템이라 원거리 캐릭터에서 엔진이 레이트를 다시 바꿀 수 있음 → 오버라이드 시 `BaseVisibleDistanceFactorThesholds`(실제 식별자 철자 그대로 "Thesholds") 등과의 상호작용 확인 필요. [확인(발췌): FAnimUpdateRateParameters API] / 상호작용은 [미확인]
  - URO + Offset Root Bone/Motion Matching 문제 보고(2025). [확인(발췌): https://forums.unrealengine.com/t/update-rate-optimization-break-the-rotation-of-motion-matching/2577470] UE-42117(URO가 루트모션 동작을 바꿈)은 **4.14.3/4.15 영향, 4.19 수정 목표**로 기록된 오래된 이슈라 5.8 재현 증거로 쓰지 않는다. [버전차: UE4 — 버전 정보는 서드파티 미러 https://unreal-engine-issues.herokuapp.com/issue/UE-42117 기준, 공식 페이지 버전 필드 미확인]
  - Movie Render Pipeline은 렌더 시 `a.URO.Enable`을 0으로 강제한다(소스 발췌) → **시네마틱 렌더에서 이 방식은 꺼진다**. Sequencer 측 별도 처리(1.2-F) 필요. [버전차: 5.4.4 CVar 위키 https://indxzero.github.io/ue544cvarwiki/articles/a.uro.enable]
- 가능 여부: ✅ / 구현 난이도: **중**(C++ 서브클래스 또는 액터에서 델리게이트 바인딩, 수십 줄 수준 [추정]).

#### D. 컴포넌트 Tick Interval (시간 기반, Blueprint 가능)
- `SetComponentTickInterval(SkeletalMesh, 1/12)` → 스켈레탈 메시 컴포넌트의 주 틱(애님 업데이트+본 갱신)을 1/12초마다만 실행. 값 ≤0이면 매 프레임. [확인(발췌): API 문서]
- 장점: 시간 기반이라 FPS 변동에도 12Hz 근사 유지. Blueprint만으로 가능.
- 위험: 틱 간격 사용 시 전달되는 DeltaTime이 누적 시간인지, 스킨드 메시의 Render State/Bounds 갱신·루트모션 소비·Physics Asset 동기화가 정상인지 **확인하지 못함**. Character의 `CharacterMovementComponent`는 메시 틱에 의존해 루트모션을 가져오므로 루트모션 캐릭터에서는 문제 가능성 높음. [미확인 → 테스트 T2]
- 위상 문제: 캐릭터마다 첫 틱 시점이 달라 스텝 위상이 제각각이 됨(오히려 "손으로 한 장씩 찍은" 느낌으로 장점일 수도). 전역 동기화가 필요하면 E안의 전역 시계 사용. [추정]
- 가능 여부: ✅(API 존재) / 구현 난이도: **낮음**, 단 부작용 검증 필요.

#### E. Pose Snapshot
- `SavePoseSnapshot(Name)`을 1/12초마다 호출, AnimGraph 최종 출력을 `Pose Snapshot` 노드로 대체(사이 프레임). 스냅샷은 현재 LOD 기준 저장. [확인(발췌): https://dev.epicgames.com/documentation/unreal-engine/BlueprintAPI/Animation/Pose/SnapshotPose]
- 문제: 스냅샷을 찍으려면 그 프레임에 라이브 포즈를 평가해야 하고, 그래프 분기(라이브/스냅샷) 전환이 필요 → 평가 비용 절감이 없고 구조가 복잡. 원래 용도는 래그돌→기상 블렌드. [추정]
- 결론: 가능하나 C안 대비 이점 없음. 비권장.

#### F. Animation Budget Allocator
- 실재(플러그인). 게임 스레드 애님 예산(ms)에 맞춰 메시들을 "매 프레임 틱 / 보간 / 스킵" 3개 버킷으로 나누는 **성능 도구**. [확인: Epic 직원 답변 https://forums.unrealengine.com/t/animationbudgetallocator-doesnt-utilize-interpolation-on-registered-components-and-it-feels-like-framerate-drop-what-is-a-proper-way-to-address-it/2663219]
- 스킵 여부가 중요도·예산으로 동적으로 결정되어 **고정 12Hz 스타일을 보장하지 못함**. 스톱모션 캐릭터와 함께 쓰면 오히려 위상/레이트가 흔들림. [추정]
- 두 선택지를 구분할 것:
  - **allocator에서 제외**: 스톱모션 캐릭터는 `USkeletalMeshComponentBudgeted`로 등록하지 않고(또는 자동 등록 off) 자체 고정 스케줄러로 관리 — 권장. [추정]
  - **allocator 안에서 skip 제한**: `FAnimBudgetAllocatorComponentData::bNeverThrottle`(C++ `USkeletalMeshComponentBudgeted::SetComponentSignificance`로 설정)은 Epic 직원 설명상 "**최소한 보간(interpolate)은 하게**" 하는 플래그 — 매 프레임 full update 보장도, 등록 제외도 아니며, 스톱모션에서는 그 보간 자체가 원치 않는 결과일 수 있다. [확인: https://forums.unrealengine.com/t/animationbudgetallocator-doesnt-utilize-interpolation-on-registered-components-and-it-feels-like-framerate-drop-what-is-a-proper-way-to-address-it/2663219]

#### G. Sequencer (컷신)
- 키 보간 타입: Auto/User/Break/Linear/**Constant**. Constant는 다음 키까지 값 유지. [확인(발췌): https://dev.epicgames.com/documentation/unreal-engine/keys-and-curves-in-unreal-engine]
- 평가 타입 `Frame Locked`: "재생 레이트로 재생, 틱 해상도에 스냅, 서브프레임 없음" vs `With Sub Frames`. [버전차: 4.26 Python 문서 https://docs.unrealengine.com/4.26/en-US/PythonAPI/class/MovieSceneEvaluationType.html]
- `Lock to Display Rate`: 내부적으로 `GEngine->SetMaxFPS()`로 **게임 FPS 자체를 표시 레이트로 제한**. 고정 프레임 틱 환경에서는 무시됨. Epic은 "모든 Sequencer 기능을 지원하지 않아 권하지 않는 편"이라고 답변(2026-03). [확인: https://forums.unrealengine.com/t/sequencer-lock-to-display-rate/2713942]
- → **게임플레이 중에는 Lock to Display Rate를 쓰면 안 됨**(입력 반응성까지 12fps가 됨). 컷신은 "Display Rate 12 또는 24 + 모든 키 Constant + 애님 섹션은 Step 자산" 조합이 안전. [추정]
- MPC 파라미터 트랙에서 선택한 키 타입이 반영되지 않는 버그 보고. [확인(발췌): https://forums.unrealengine.com/t/mpc-parameter-inside-a-sequence-creates-a-key-that-doesnt-respect-the-selected-key-type/2653963]

#### H. Control Rig
- Control Rig 자체에 "스텝 재생" 옵션은 확인되지 않음. [미확인]
- 용도: (1) 임포트 애님을 Control Rig에 bake → 일부 키만 Constant 탄젠트로 바꿔 혼합(Linear+Step) 구현(Epic 직원 권고 경로). (2) 5.8 Control Rig Physics/Dynamics는 연속 시뮬레이션이므로 스톱모션 캐릭터엔 부적합하거나 스로틀 대상에 포함시켜야 함. [확인: 2543609 스레드 / 5.8 공지] / 상호작용은 [추정]

### 1.3 60FPS 게임에서의 권장안 (12fps 캐릭터)

두 단계를 **분리**한다. (a)는 지금 바로 룩을 검증하는 수단이고, (b)는 제품용이지만 아직 **설계 과제**다.

#### 1.3a — 60fps 고정 환경 URO 룩 프로토타입 (즉시 가능)

```
전제: t.MaxFPS 60 + VSync 등으로 60fps 고정 (프레임 기반 URO이므로 FPS가 변하면 레이트도 변함)
애님 자산: 12fps 키(또는 24fps 키 중 연속 2샘플 동일 포즈) + Interpolation = Step
콘솔: a.URO.ForceAnimRate 5        ; 60/5 = 12Hz 평가 (지원 가능한 메시만)
      a.URO.DisableInterpolation 1 ; 스킵 프레임 보간 끔 (전역)
      a.URO.Draw 1                 ; 적용 여부 시각 확인
캡슐/CharacterMovement/카메라: 그대로 60Hz
목적: 블렌드·IK 포함 최종 포즈 홀드의 "룩"과 플레이 감각 평가 (T1)
한계: 전역 CVar, 위상 제어 없음, 가변 FPS 미대응, boiling(MPC)과 위상 불일치 가능
```

#### 1.3b — 전역 12Hz 동기 스케줄러 (설계안 · 미검증)

```
[전역] StopMotionClock (WorldSubsystem 또는 GameState 컴포넌트 — 설계안)
   Elapsed += DeltaTime            (게임 시간; 일시정지·TimeDilation 정책 별도 결정)
   NewStep  = Floor(Elapsed * StepRate)        ; 경과 스텝 전체를 한 번에 계산
   if NewStep != StepIndex:
       Skipped = NewStep - StepIndex - 1       ; 히치로 건너뛴 스텝 수
       StepIndex = NewStep                     ; ★ 렌더용은 "최신 스텝" 하나만 채택 (catch-up 연속 갱신 금지)
       Broadcast(OnStep(StepIndex, Skipped))   ; 게임 이벤트가 모든 스텝을 필요로 하면 Skipped로 별도 처리
   → MPC.StopMotionStep = StepIndex   (머티리얼 boiling — 머티리얼 값만 바뀜, 포즈 평가는 제어 못함)

[캐릭터 메시] — 연결 방식 미정 (검증 과제 T12)
   후보 1: OnStep 프레임에만 애님 Update/Evaluate가 일어나도록 URO 파라미터를
           매 프레임 재설정 (UpdateRate/EvaluationRate/ShiftBucket, bInterpolateSkippedFrames=false)
   후보 2: Tick 비활성 + OnStep에서 수동 틱/평가 (C++), 누적 delta를 한 번에 전달
   후보 3: 시간 진행은 매 프레임(Notify·루트모션 정상), "최종 시각 포즈"만 OnStep 사이 홀드
           → 시간 진행과 시각 홀드를 분리하는 설계를 우선 검토
   검증 항목: 실제 평가 프레임 번호, 전달된 누적 delta, 보간 여부, Shift 위상,
             틱 순서(StopMotionClock 틱이 메시 틱보다 먼저인지 — TickGroup/Prerequisite)
   (선택) 메시 월드 이동도 스텝: Mesh RelativeLocation 에 "홀드 오프셋"을 넣어
          OnStep 사이에는 메시가 월드에서 멈춰 있도록 보정 → 캡슐과 최대 1/12s 어긋남
```
- 원판의 `if accumulator >= step: StepIndex++` 단일 증가 방식은 히치 후 여러 프레임에 걸쳐 밀린 스텝을 한 칸씩 따라잡아 **boiling이 연속 프레임마다 바뀌는 오류**가 있어 위 방식으로 교체했다. 렌더할 포즈(최신 스텝)와 Notify/게임 이벤트(필요 시 전 스텝 처리)의 catch-up 정책을 분리한다. [추정 — 산술 판단]
- "MPC 업데이트로 포즈가 동기화된다"는 뜻이 아니다. MPC는 머티리얼 전용이며, 포즈 동기화는 후보 1~3 중 하나를 구현·검증해야 성립한다.
- 이동(translation)까지 스텝할지는 아트 결정. 실제 스톱모션은 위치도 스텝이지만, 게임에서는 카메라가 캐릭터를 추적하므로 위치 스텝 시 화면 전체가 떨려 보일 수 있다 → **포즈만 스텝, 위치는 연속**을 기본으로 하고 위치 스텝은 테스트(T4)로 결정. [추정]
- 스텝 레이트: 60/12 = 정확히 5프레임. 30fps 플랫폼에서는 2.5프레임 → 2/3 프레임 교대 jitter. 12 대신 **10Hz(30fps에서 3프레임) 또는 15Hz** 같은 약수 레이트도 후보. [추정 — 산술]

---

## 2. 표면이 프레임별로 미세하게 바뀜 ("Boiling")

실제 클레이 스톱모션은 매 컷마다 손으로 만지므로 지문·요철이 프레임마다 미세하게 변한다(시각적 특징 출처는 Agent F 문서 참조). 게임에서는 **"StopMotionStep이 바뀔 때만" 표면 변동값을 바꾸는 것**이 핵심.

### 2.1 시간 소스 비교

| 시간 소스 | 장점 | 한계 | 상태 |
|---|---|---|---|
| `Time` 노드 + `Floor(Time*Rate)/Rate` | 노드 2~3개, 즉시 | 애니 스텝(CPU)과 위상 불일치, 캐릭터별 제어 불가, 일시정지/Time Dilation 정책은 `Ignore Pause`/`Period` 옵션 정도만 | `Ignore Pause`, `Period` 옵션 존재 [확인(발췌): https://dev.epicgames.com/documentation/unreal-engine/constant-material-expressions-in-unreal-engine] |
| **MPC 스칼라 `StopMotionStep`** (전역 시계가 기록) | 애니 스텝과 동일 이벤트로 동기, 전 머티리얼 공유, 일시정지·컷신 제어 용이 | 갱신용 Blueprint/C++ 필요(경량) | MPC는 스칼라/벡터 각 최대 1024개, 런타임 Set 가능 [확인(발췌): https://dev.epicgames.com/documentation/unreal-engine/using-material-parameter-collections-in-unreal-engine] |
| **Custom Primitive Data** (개체별 위상/시드/세기) | Dynamic Material Instance 없이 개체별 값 전달(MID 대비 머티리얼 인스턴스 증가 없음; 모든 Skeletal Mesh의 draw call 병합을 보장하는 기능은 아님) | 런타임 값은 직렬화 안 됨(`SetCustomPrimitiveDataFloat`), 머티리얼 기본값 0 | [확인(발췌): https://dev.epicgames.com/documentation/unreal-engine/storing-custom-data-in-unreal-engine-materials-per-primitive, https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UPrimitiveComponent/SetCustomPrimitiveDataFloat] |
| Dynamic Material Instance 스칼라 | 개체별 완전 제어 | 인스턴스마다 MID 생성, 배칭 이점 감소 | 일반 기능 [추정] |
| ISM/HISM `PerInstanceCustomData` | 소품·식생 대량 boiling 위상 분산 | Agent C/E 문서 참고 | [미확인 — 본 과제에서 미조사] |

### 2.2 Boiling 구현 수단 (비용 순)

1. **UV/노이즈 시드 오프셋 (Pixel only)**: `StepIndex + Phase` → 해시 → 지문 Detail Normal의 UV 오프셋 또는 프로시저럴 노이즈 시드 이동. 형상 불변이라 **기하 변위로 인한 속도 오류·모션블러 번짐은 줄지만**, 속도 벡터 없이 픽셀이 바뀌는 "pixel animation"은 TSR 히스토리 누적과 충돌해 **고스팅/잔상이 생길 수 있다**(텍스처 패닝 스미어 보고 다수). 머티리얼의 **`Has Pixel Animation`** 옵션(5.4 이후 포럼 언급, opaque/masked에서 사용, Translucent에선 비활성)이 1차 대응이나 효과 없었다는 보고도 있음 → boiling 진폭·주기별 on/off 비교 테스트 필요(T11). 그래도 비용·안정성 면에서 가장 권장. [확인(커뮤니티): https://forums.unrealengine.com/t/ue-5-1-1-texture-pan-results-in-horrible-smearing/784522, https://forums.unrealengine.com/t/ue-5-4-has-pixel-animation-not-working/1877022, https://forums.unrealengine.com/t/understanding-the-tsr-pipeline-re-has-pixel-animation/2679034] / Epic TSR 문서의 해당 섹션은 교차리뷰가 제시(https://dev.epicgames.com/documentation/en-us/unreal-engine/temporal-super-resolution-in-unreal-engine), 본 재확인에서는 원문 열람 실패 [미확인]. 5.7에서 `Motion Vector Offset Per Pixel`, `Temporal Responsiveness` 노드가 추가됐다는 커뮤니티 언급도 있으나 [미확인].
2. **노멀 변형 텍스처 N장 플립**: 지문 노멀 3~4 변형을 `StepIndex mod N`으로 선택(Texture2DArray 또는 아틀라스). 텍스처 메모리 ×N. [추정]
3. **WPO 미세 변위 (Vertex)**: 노이즈 진폭 0.5~2mm 수준을 스텝마다 재시드. 실루엣까지 꿈틀거려 가장 "클레이"답지만 —
   - 스텝 프레임마다 정점이 점프 → `r.Velocity.EnableVertexDeformation`(0/1/2=Auto) 설정에 따라 속도 출력 → TSR가 1프레임짜리 큰 속도를 받음. 끄면 고스팅, 켜면 스텝 프레임에 모션블러 번짐. [버전차: 5.4.4 CVar 위키 https://indxzero.github.io/ue544cvarwiki/articles/r.velocity.enablevertexdeformation] / 영향은 [추정]
   - WPO는 노멀을 자동 갱신하지 않으므로 큰 변위는 셰이딩 불일치. VSM 캐시 무효화·Bounds 문제는 Agent C 문서 참조.
4. **Morph Target 셔플**: "boil_A/B/C" 미세 형상 모프 2~3개를 스텝마다 가중치 교체(AnimBP 커브 또는 `SetMorphTarget`). 스켈레탈 캐릭터에 자연스럽고 C안의 포즈 홀드와 같은 이벤트로 바뀌므로 동기화 쉬움. 모프 작성 부담·GPU 모프 비용 있음. 5.8 Skeletal Editor/Control Rig의 morph target 편집 확장(보도)으로 에디터 내 작성 가능성 [확인: 5.8 공지 "Expanded Skeletal Editor tools… sculpt faces, correct poses"] / 모프 편집 세부는 [미확인].
   - 주의: 모프 커브가 `Interpolation=Step`을 따르는지, URO 정지 시 모프도 같이 정지되는지는 [미확인 → 테스트 T5].

### 2.3 단순 Time 양자화의 한계 정리
- 머티리얼 Time 기반 스텝과 애니 스텝(URO/틱 간격 기반)은 **서로 다른 시계** → 포즈는 바뀌었는데 표면은 2프레임 뒤에 바뀌는 식의 어긋남. [추정]
- 스켈레탈 포즈에는 원천적으로 적용 불가(머티리얼은 본 변환을 바꿀 수 없음; WPO로 포즈를 덮을 수 없음).
- 히치(프레임 드랍) 시 `Floor` 경계를 건너뛰어 스텝이 누락·중복 — 스톱모션에선 큰 문제는 아님. [추정]
- **결론:** 정적 소품·배경의 boiling은 Time 양자화로 충분. 캐릭터는 MPC 전역 스텝 + CPD 위상 사용.

---

## 3. 카메라/배경 애니메이션

| 대상 | 권장 | 이유 |
|---|---|---|
| 게임플레이 카메라 | **풀 레이트(60)** | 플레이어 입력과 직결. 스텝 카메라는 멀미·조작감 저하 [추정] |
| 컷신 카메라 | 선택적으로 Constant 키 / Display Rate 12·24 | 실제 스톱모션 카메라 무빙도 프레임 단위 이동. 단 `Lock to Display Rate`는 게임 FPS 제한 부작용 [확인: 2713942 스레드] |
| 배경 정적 지오메트리 | 기본 정지 + 약한 MPC 기반 boiling(픽셀만) | 전체 배경 WPO boiling은 VSM 캐시 무효화 비용(Agent C/E) [추정] |
| 식생 바람/물 | WPO 시간 입력을 `MPC.StopMotionStep/StepRate`로 교체해 12Hz 스텝 | 클레이 미니어처에서 연속적인 바람은 이질적 [추정] |
| 이동 플랫폼/퍼즐 기믹 | 충돌체는 연속, 메시 표현만 스텝(포럼의 "movement accumulator" 패턴) | 물리 충돌 안정성 유지 [확인(커뮤니티): https://forums.unrealengine.com/t/simulating-low-framerate-for-an-anime-style-game/2675014] |
| Niagara 파티클 | 스텝 여부 아트 결정. Niagara 고정 틱 옵션 존재 여부는 | [미확인] |

---

## 4. 실제 렌더 FPS

- **렌더/게임 루프는 60FPS(또는 플랫폼 최대) 유지**. 12fps 렌더 제한(`t.MaxFPS 12`)은 입력 지연·UI·카메라 모두 12fps가 되어 게임에 부적합. [추정]
- 스텝 레이트는 "렌더 FPS의 약수"가 이상적(60→12/15/20/30). 가변 FPS 대응은 시간 누산기 기반(전역 시계)이어야 하며, 프레임 기반(URO)이면 FPS 변화에 레이트가 따라 변함. [추정]
- **Motion Blur**
  - 속도 성분을 분리해서 봐야 한다: **(i) 본 변형 속도**(포즈 홀드 시 홀드 프레임 0, 스텝 프레임에 집중), **(ii) 컴포넌트/캡슐 트랜스폼 속도**(60Hz 이동이면 매 프레임 발생), **(iii) 카메라 이동**(정적 지오메트리도 카메라·깊이로 속도 산출). 따라서 "나머지 4프레임은 블러 0"은 **정지 컴포넌트 + 정지 카메라**일 때만 성립. 이동 중에는 (ii)(iii)로 연속 블러 + 스텝 프레임의 (i) 스파이크가 겹친다. [추정], 정적 지오메트리 속도 산출 방식 [확인(발췌): https://dev.epicgames.com/documentation/unreal-engine/temporal-upscalers-in-unreal-engine]
  - 실제 스톱모션은 노출 중 피사체가 정지해 있으므로 **모션블러가 원래 없다**(Aardman 등 일부는 의도적 블러 사용 가능성 — Agent F 확인 필요). → 모션블러 끄기는 **유효한 아트 선택**이지 "홀드 프레임 속도가 0이라서"가 근거는 아니다. [추정]
  - 오브젝트별 제어: 인용 스레드는 "카메라 블러만 끄고 오브젝트 블러 유지" 문제(2022~2023 논의)로, **UE 5.8 전체 렌더 경로에서 per-object 제어가 불가능하다는 증명은 아니다**. 본 조사에서는 일반 opaque 캐릭터에 대해 **검증된 per-object opt-out을 확보하지 못했다**. 속도 출력을 임의로 끄는 우회는 TSR 재투영도 망가뜨리므로 해결책으로 단정하지 않는다. [버전차: 2022~2023 포럼 https://forums.unrealengine.com/t/is-it-possible-to-disable-camera-motion-blur-but-leave-object-motion-blur-intact/530067]
  - `Motion Blur Target FPS`(PPV) / `r.MotionBlur.TargetFPS`(-1=PPV 따름, 0=현재 FPS 이동평균, 1~120=고정) 존재. [확인: CVar 위키 원문 https://indxzero.github.io/ue544cvarwiki/articles/r.motionblur.targetfps ([버전차: 5.4.4])], PPV 속성 [버전차: 4.26 API https://docs.unrealengine.com/4.26/en-US/API/Runtime/Engine/Engine/FPostProcessSettings/MotionBlurTargetFPS/index.html]
  - **권장: Post Process Volume `Motion Blur Amount = 0`**(전역). 카메라 패닝 블러가 필요하면 별도 테스트(T6).
- **TSR/TAA**: 스텝 시 대량 디스오클루전 발생 → 스텝 프레임 1~2프레임 동안 히스토리 재수렴 노이즈 가능. 스켈레탈 메시는 이전 본 행렬로 속도를 내므로 홀드 프레임은 속도 0, 스텝 프레임에 점프. [추정 → 테스트 T6]

---

## 5. 게임플레이 반응성·물리·루트모션과의 충돌

| 충돌 지점 | 문제 | 대응 | 상태 |
|---|---|---|---|
| 입력 반응성 | 포즈 스텝으로 시각 반응이 최대 1/12s(≈83ms) 지연 | 이동·카메라·히트판정 풀 레이트. 입력 직후 즉시 1스텝 강제(OnStep 즉시 발행)로 체감 지연 축소 | [추정] |
| 루트모션 | URO는 Update(`UpdateRate`)와 Evaluation(`EvaluationRate`)을 구분하고, `SetLookAheadMode`가 루트모션을 처리하는 별도 모드 → "포즈 평가 12Hz"만으로 루트모션 소비/캡슐 이동이 반드시 12Hz 계단식이 된다고 **단정할 수 없음**. 조합(Update·Evaluation·보간·`RootMotionMode`)별 확인 필요. UE-42117은 4.14~4.15 시절 이슈라 5.8 근거 아님. Epic 문서: 루트모션 캐릭터는 병렬 애님 업데이트 불가(CMC가 멀티스레드 아님) | (1) 인플레이스 애님 + CMC 이동을 기본으로 (2) 루트모션 필요 시 시간 진행은 매 프레임 두고 시각 포즈만 홀드(1.3b 후보 3) 또는 LookAhead 모드 검토 (3) Evaluator 사용 시 `Teleport To Explicit Time=false` | [확인(발췌): FAnimUpdateRateParameters API, https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-optimization-in-unreal-engine], [버전차: UE4 UE-42117] / 조합별 동작 [미확인 → T12] |
| 물리(Physics Asset/래그돌/Rigid Body 노드/Cloth/Control Rig Physics) | 애님이 홀드되어도 물리 본은 물리 레이트로 연속 → 몸은 멈추고 귀·꼬리만 매끈히 흔들림 | 클레이 캐릭터는 물리 보조 본 최소화(점토는 원래 출렁이지 않음 — 아트적으로도 합치). 필요하면 물리 결과도 스텝 홀드 대상에 포함(최종 포즈 홀드 C안이면 자동 포함 여부 [미확인]) | [추정], 커뮤니티 동일 고민 [확인: 2675014 스레드] |
| AnimNotify (발소리·이펙트) | Notify는 Update(시간 진행) 쪽에서 발생하므로 `UpdateRate`가 1이고 `EvaluationRate`만 낮으면 매 프레임 정상 발화할 수 있고, Update까지 낮추면 지연·묶음 발화 가능 → 설정 조합에 따라 다름. Evaluator `Teleport=true`면 노티파이 스킵(단 Sync Group 사용 시 진행이 강제되는 예외) | 사운드는 지연 허용 범위인지 테스트. 게임 로직 노티파이는 지양 | [추정]/[버전차: 5.1 Python 문서] |
| Montage·블렌드 타임 | 블렌드 중간 포즈가 연속값 → A/B안에선 매끈한 블렌드가 보임 | C안(최종 포즈 홀드)이면 자동 해결. 블렌드 타임을 1~2스텝 길이로 설정 | [추정] |
| Motion Matching/Offset Root Bone | URO와 회전 버그 보고 | 스톱모션 캐릭터엔 Motion Matching 비권장 | [확인(발췌): 2577470 스레드] |
| 멀티플레이 | Step 재생이 호스트/클라 불일치 보고 | 본 프로젝트는 해당 없음 가정 | [확인(발췌): https://forums.unrealengine.com/t/discrepancy-on-the-animation-interpolation-in-multiplayer/1799141] |
| 시네마틱 렌더(MRQ/Movie Render Graph) | 렌더 시 `a.URO.Enable=0` 강제 → C안 무력화. Lock to Display Rate는 MRQ 서브샘플 모션블러를 깨뜨린다는 보고 | 컷신 전용 경로(Step 자산 + Constant 키 + Frame Locked) 별도 확보 | [버전차: 5.4.4 CVar 위키], [확인(발췌): https://forums.unrealengine.com/t/lock-display-rate-in-sequencer-breaks-mrq-motion-blur/785979] |

---

## 6. Blender ↔ Unreal 대응

| Blender | Unreal 5.8 대응 | 정확도 | 주의 |
|---|---|---|---|
| 키프레임 Interpolation = **Constant** | Sequencer 키 **Constant** 탄젠트 / AnimSequence는 FBX 임포트 시 Linear로 들어옴 → `Interpolation = Step`으로 전체 전환 | 근사 | 키별 혼합 불가(시퀀스 단위). 혼합은 Control Rig bake 후 탄젠트 편집 [확인: 2543609] |
| F-Curve Modifier **Stepped Interpolation** (Step Size, Offset, Start/End Frame) | **목적(저레이트 스텝 룩)은 근사 가능**: (a) Blender에서 bake 후 12fps로 내보내기 + Step, (b) UE Sequencer/Control Rig 커브에서 **Curve Editor Bake Filter**(`UCurveEditorBakeFilter`, Bake Interval = 2프레임@24 또는 1프레임@12, 또는 Snap Rate 사용)로 키를 일정 간격 재생성 → 생성 키를 **Constant** 탄젠트로 변경(Bake + Constant), (c) 런타임 URO/Tick 스로틀, (d) Evaluator 시간 양자화 | 근사 (목적) / **직접 동등성 미확인** | Blender 모디파이어 같은 **비파괴 modifier 스택**의 UE 직접 대응은 확인 못함 — Bake Filter는 키를 다시 쓰는 **파괴적** 처리. Bake Interval 2·4에서 범위가 늘어났다는 사용자 보고 있음 → 테스트 필요. Bake Filter가 Constant 탄젠트를 직접 생성하는지는 [미확인]. 모디파이어는 FBX로 전달되지 않음 → **반드시 bake** [Blender 매뉴얼 확인: https://docs.blender.org/manual/en/4.5/editors/graph_editor/fcurves/modifiers.html] / FBX 미전달은 [추정] / Bake Filter [버전차: 4.26 API https://docs.unrealengine.com/4.26/API/Editor/CurveEditor/Filters/UCurveEditorBakeFilter/index.html], [확인(발췌): https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/CurveEditorBakeFilter], 사용자 보고 [확인(발췌): https://forums.unrealengine.com/t/curve-editor-filters-bake/2627713] |
| 씬 프레임레이트 12/24fps | FBX Import `Use Default Sample Rate` off + `Custom Sample Rate`, 자산 `Rate Scale` | 동일~근사 | 30fps 미만 자산이 30fps로 재샘플되는 버그 보고(UE4) [버전차: UE4 포럼 381667] |
| "on twos"(24fps 씬에서 2프레임 홀드) | **`12fps 샘플 + Step`** 또는 **`24fps 샘플 중 연속 두 샘플의 포즈가 동일 + Step`** | 동일(조건 충족 시) | 24fps 자산의 모든 샘플이 서로 다른 포즈면 Step이어도 초당 24포즈 → on twos 아님. Step은 "키 사이 보간 방식"일 뿐 샘플 레이트를 바꾸지 않는다 [확인(발췌): EAnimInterpolationType]. 레이트 스케일링 불일치 시 1-1-2 패턴 보고 [버전차: UE4 포럼 151128] |
| Noise Texture 시드/W를 프레임마다 Constant 키 → boiling | MPC `StopMotionStep` → 노이즈 오프셋 | 근사 | Blender는 오프라인이라 고비용 노이즈 허용, UE는 Agent B/E의 비용 분석 참고 |
| Displacement Modifier 텍스처 좌표 애니(Constant) | WPO + MPC 스텝 / Morph 셔플 | 근사 | Agent C 문서 참조 |
| Eevee 렌더 모션블러 off(스톱모션은 블러 없음) | PPV Motion Blur Amount 0 | 동일 | 오브젝트별 불가 |

---

## 7. Material Graph / 노드 구성 (텍스트 다이어그램)

### 7.1 전역 스텝 + 개체 위상 → Boiling 시드 (Pixel 전용, 권장)

```
[CollectionParameter: MPC_StopMotion.StopMotionStep] (scalar, 전역 정수 스텝)
        │
        ├──────────────► [Add] ◄── [CustomPrimitiveData index 0: BoilPhase] (개체별 0..N 정수 오프셋)
        │                  │
        │                  ▼
        │           [Floor]  (정수 보장)
        │                  │
        │                  ▼
        │      Hash: [Multiply ×12.9898] → [Sin] → [Multiply ×43758.5453] → [Frac]  = Rand01 (스텝별 난수)
        │                  │
        │                  │
        │                  ▼
        │  [Multiply (Rand01, 0.37)]   (UV offset — 기본안)
        ▼                  │
 [TextureCoordinate] ─► [Add] ─► [TextureSample: T_Fingerprint_N] ─┐
                                                                    ▼
           (Agent B의 지문 Detail Normal 경로) ─► [BlendAngleCorrectedNormals] ─► Normal

 ── 선택: UV 회전 추가 시 ──
 [Rand01] ─► [CustomRotator] Rotation Angle 입력에 **그대로** 연결 (0..1 = 0..360°; 라디안(×6.2832) 아님)
          UV ─► [CustomRotator] ─► [TextureSample: T_Fingerprint_N] ─► Normal.xy
          ★ UV를 θ만큼 회전하면 탄젠트 공간 노멀의 XY도 회전 보정 필요:
            [ComponentMask RG] ─► 2x2 회전(cos(-θ), sin(-θ) — 부호/방향은 CustomRotator 구현에 맞춰 테스트)
            ─► [AppendVector (B 유지)] ─► BlendAngleCorrectedNormals
          보정이 번거로우면 회전 없이 **오프셋만 쓰는 기본안**으로 한정 (지문은 등방성에 가까워 오프셋만으로 충분할 가능성 [추정])
 [Rand01] ─► [Lerp(0.9, 1.1)] ─► [Multiply] ─► 지문 Normal 강도 / Roughness 변동 세기
```
- 정적 소품은 `CollectionParameter` 대신 `Time` → `Multiply(StepRate)` → `Floor` 로 대체 가능(동기화 불필요한 경우).
- `CustomPrimitiveData` 노드는 머티리얼에서 파라미터 노드의 `Use Custom Primitive Data` 체크 + 인덱스 지정 방식. [확인(발췌): CPD 문서]

### 7.2 WPO 미세 boiling (선택, 실루엣 변동)

```
[MPC.StopMotionStep] + [CPD BoilPhase] → [Floor] → Rand01(위 Hash)
[PreSkinnedLocalPosition] ─► [Multiply(BoilFreq)] ─► [Add (Rand01 * 17.0, 벡터로 Append)]
        ─► [Noise] (Function: Simplex/Gradient, Levels 1~2, Output Min -1 Max 1)
        ─► [Multiply (BoilAmplitude_cm ≈ 0.05~0.2)] ─► [Multiply (VertexNormalWS)]
        ─► [Multiply (VertexColor.R  = 변형 마스크)] ─► World Position Offset
```
- 스켈레탈 메시에서 `PreSkinnedLocalPosition` 사용으로 포즈 변화에 노이즈가 미끄러지지 않게 함(세부는 Agent B/C). 진폭은 [추정] 값.
- 속도/TSR 영향은 4장·T6 참조.

### 7.3 AnimBP 시간 양자화 (B안, Blueprint)

```
EventGraph (Blueprint Update Animation):
  AccumTime += DeltaTimeX * PlayRate
  QuantizedTime = Floor(AccumTime * StepRate) / StepRate
  (또는 전역 시계의 StepIndex / StepRate 사용 → 전 캐릭터 동기)

AnimGraph:
  [Sequence Evaluator]  Sequence = Walk_Clay  ExplicitTime ← QuantizedTime (mod Length)
                        Teleport To Explicit Time = false (루트모션/노티파이 유지)  
        ─► [Slot 'DefaultSlot'] ─► [Output Pose]
```

### 7.4 컴포넌트 스로틀 (C안, 구조만 — 코드 아님)

```
[1.3a 프로토타입 — 60fps 고정 한정]
  콘솔 a.URO.ForceAnimRate 5, a.URO.DisableInterpolation 1, a.URO.Draw 1

[1.3b 제품 후보 — 미검증]
Character (C++ 또는 서브클래스 SkeletalMeshComponent)
  Mesh.bEnableUpdateRateOptimizations = true
  Mesh.OnAnimUpdateRateParamsCreated → Handler(FAnimUpdateRateParameters* P):
      스킵 프레임 보간 억제 (Epic 예시는 MaxEvalRateForInterpolation 설정)
  + 전역 StopMotionClock 과의 동기화: 매 프레임 UpdateRate/EvaluationRate/ShiftBucket 재설정
    또는 수동 틱 방식 — 어느 쪽이 엔진 재계산에 덮어쓰이지 않는지 T12로 확인
```
- `SetTrailMode` 호출 형태는 포럼 예시상 `SetTrailMode(DeltaTime, ShiftTag, UpdateRate, EvaluationRate, bInterpSkippedFrames)` 꼴이나 5.8 공식 시그니처로 재확인 필요. [확인(발췌): https://forums.unrealengine.com/t/skeletalmeshcomponent-doesnt-update-correctly-on-proxy-instances-when-blending-physics/400862] / 5.8 시그니처 [미확인]

---

## 8. 성능 / 한계

| 항목 | 내용 | 상태 |
|---|---|---|
| 애님 CPU | C/D안은 평가 횟수를 1/5로 줄이므로 CPU 비용 감소 방향 | [추정] — 측정 안 함 |
| GPU 스키닝 | 홀드 프레임에도 스키닝/렌더는 매 프레임 수행(본 행렬 동일) → GPU 절감 거의 없음 | [추정] |
| 머티리얼 boiling(7.1) | 해시 ALU 수 개 + UV 연산, 텍스처 샘플 추가 없음 → 무시 가능 수준 | [추정] |
| WPO boiling(7.2) | 정점 셰이더 노이즈 + 속도 패스/섀도 패스 재렌더, VSM 캐시 무효화 | [추정], Agent C/E 참조 |
| Morph 셔플 | 활성 모프 수에 비례하는 GPU 모프 비용 | [추정] |
| URO 한계 | 프레임 기반 레이트, 거리 LOD와의 상호작용, MRQ에서 강제 off | [버전차/미확인] |
| Step 한계 | 시퀀스 단위, 블렌드 중간값 연속, URO 보간에 의해 무력화 | [확인: 포럼] |
| Tick Interval 한계 | 스켈레탈 메시/CMC/물리 연동 부작용 미검증 | [미확인] |

"가능 여부 vs 구현 난이도" 요약:

| 방안 | 가능 | 난이도 | 완성도(스톱모션 느낌) |
|---|---|---|---|
| A. Step 자산 | ✅ | 낮음 | 중(블렌드 구간 매끈) |
| B. Evaluator 양자화 | ✅ | 중 | 중 |
| C. URO 강제 | ✅ | 중(C++) | **높음** |
| D. Tick Interval | ✅(API) | 낮음 | 높음 추정, 부작용 미검증 |
| E. Pose Snapshot | ✅ | 중~높음 | 중 |
| F. Budget Allocator | ✅ | — | 부적합 |
| G. Sequencer Constant/Frame Locked | ✅ | 낮음 | 컷신 한정 높음 |

---

## 9. 기술 검증 테스트 제안

| ID | 테스트 | 절차 | 합격 기준 |
|---|---|---|---|
| T1 | URO 콘솔 프로토타입 | 60fps 고정 PIE에서 `a.URO.ForceAnimRate 5`, `a.URO.DisableInterpolation 1`, `a.URO.Draw 1`; Step/Linear 자산 각각 | 블렌드 포함 최종 포즈가 5프레임마다만 갱신(프레임 캡처로 확인) |
| T2 | Tick Interval 방식 | Character Mesh에 `SetComponentTickInterval(1/12)`; 인플레이스/루트모션 애님, 물리 본 포함 캐릭터 | 포즈 홀드 성립, 캡슐 이동·루트모션·Bounds·그림자 정상, 경고/로그 없음 |
| T3 | Step + 블렌드 | Step 자산 2개를 Blend Space/상태 전환(0.2s)으로 섞기, URO on/off | 중간 블렌드 포즈 가시성 기록 → A안 단독 사용 가능 여부 판단 |
| T4 | 위치 스텝 vs 포즈만 스텝 | 메시 상대 오프셋으로 위치 홀드 구현 vs 미적용, 3인칭 추적 카메라 | 플레이테스터 멀미/가독성 평가 |
| T5 | Morph/커브 스텝 동기 | boil 모프 커브를 Step 자산·URO 정지와 결합 | 모프가 포즈와 같은 프레임에 바뀌는지 |
| T6 | 모션블러/TSR | Motion Blur Amount 0/0.5, `r.Velocity.EnableVertexDeformation` 0/1/2, WPO boiling on/off | 스텝 프레임 번짐·고스팅 유무, `stat gpu` 속도 패스 비용 |
| T7 | 가변 FPS 안정성 | `t.MaxFPS 45/60/120`에서 C안(프레임 기반) vs 전역 시계(시간 기반) | 스텝 레이트 12±1Hz 유지 여부 |
| T8 | 입력 지연 체감 | 점프/상호작용 입력 → 포즈 반응 시점, "입력 시 즉시 스텝" 옵션 on/off | 체감 지연 허용 범위(플레이테스트) |
| T9 | 시네마틱 경로 | Level Sequence: Display Rate 12/24, Constant 키, Step 자산, Movie Render Graph 렌더 | 렌더 결과에서 스텝 유지(MRQ의 URO off 영향 확인) |
| T10 | 비용 측정 | Unreal Insights로 Anim 스레드 시간, 캐릭터 N체 × 방식별 | 실측 수치 확보(본 문서의 [추정] 대체) |
| T11 | Pixel boiling × TSR | UV 오프셋/노이즈 시드 boiling을 진폭 3단계 × 스텝 주기(12/8/6Hz)로, 머티리얼 `Has Pixel Animation` on/off, 정지·이동 카메라 | 스텝 직후 잔상/고스팅 지속 프레임 수, 지문 디테일 선명도 |
| T12 | 전역 스케줄러 ↔ 포즈 평가 동기 | 1.3b 후보 1~3 각각, `t.MaxFPS 45/60/90/120` + 인위적 히치(200ms) | 프레임별 로그로 실제 Update/Evaluate 프레임, 전달 누적 delta, 보간 여부, Shift 위상, 틱 순서 기록. 포즈 변경 프레임 = MPC StopMotionStep 변경 프레임 일치, 히치 후 최신 스텝으로 즉시 점프, Notify/루트모션 정상 |
| T13 | Bake + Constant 워크플로 | Sequencer 애님(Control Rig 트랙)에 Curve Editor Bake Filter(간격 2@24fps) → Constant 탄젠트 일괄 변경 | 범위 확장 없이 12Hz 계단 커브 생성 여부, 재bake 반복 가능성 |

---

## 10. 검증 실패/미확인 항목

- **dev.epicgames.com 전 페이지 직접 열람 실패**(Cloudflare 챌린지; curl 및 문서 JSON API 모두 차단). Epic 공식 문서는 검색 발췌로만 확인 → 해당 항목 `[확인(발췌)]` 표기. 특히 **5.8 릴리스 노트 전문 미열람** → 5.8의 애니메이션/Sequencer 세부 변경 중 스텝 관련 항목 유무 [미확인].
- **UE 소스코드 미열람**(EpicGames/UnrealEngine 비공개 저장소, 로컬 gh 미설치). `SetTrailMode` 시그니처, URO와 `TickInterval` 상호작용, Step 보간이 모프/어트리뷰트 커브에 적용되는지 [미확인].
- `FAnimUpdateRateParameters` 세부(`BaseVisibleDistanceFactorThresholds` 등)와 오버라이드 시 거리 LOD 재개입 여부 [미확인].
- Sequencer `Frame Locked` 평가 타입의 5.8 UI 위치/명칭(5.0 Python 문서까지만 확인) [버전차].
- Epic 커뮤니티 튜토리얼 "Unreal 5.3 - Animating on twos effect"(dev.epicgames.com/community/learning/tutorials/VkdX) 본문 미열람 [미확인].
- Fab "Stepped Animation Primer"/NESteppedAnimation의 5.8 호환성 및 구현 방식 [미확인].
- Niagara 고정 틱 옵션, ISM `PerInstanceCustomData`의 boiling 적용 [미확인 — 범위 외].
- UAF(Unreal Animation Framework / AnimNext)의 5.8 상태 및 스텝 평가 지원 [미확인].
- CVar 정보는 서드파티 위키(UE 5.4.4 기준) — 5.8에서 이름/기본값 변경 여부 [버전차].
- 모든 성능 수치·비용 서술은 측정하지 않았음 → [추정].
- (교차검증 재확인) Epic TSR 문서의 "Materials with Pixel Animation" 섹션 원문 열람 실패 — `Has Pixel Animation` 존재는 포럼으로만 확인. UE-42117 공식 페이지의 버전 필드 미확인(서드파티 미러 기준 4.14.3/4.15). `UCurveEditorBakeFilter` 5.8 API 페이지 원문 미열람(4.26 API·현행 Python API 발췌로 대체). `CustomRotator` 0..1=360° 정의는 커뮤니티 답변과 교차리뷰 제시 공식 링크(texturing-material-functions) 기준, 공식 원문 미열람.

---

## 11. 교차검증 반영 기록

> 출처: `research/_brief/REVIEW_codex.md` §04_StopMotion_Animation, §문서 간 모순 X-07 (2026-11-23). 각 항목 웹 재확인 후 반영.

| ID | 지적 요지 | 재확인 결과 | 판정 | 반영 위치 |
|---|---|---|---|---|
| 04-01 | 전역 OnStep·MPC와 URO 평가 동기화를 구현된 것처럼 서술 | FAnimUpdateRateParameters에 `UpdateRate`/`EvaluationRate`(배수 제약)/`ShiftBucket` 분리 확인(API 발췌). Epic 예시는 `MaxEvalRateForInterpolation` 설정일 뿐 동기화 구현 아님 확인(포럼 원문) | **타당 — 반영** | 요약 4, 1.2-C, **1.3a/1.3b 분리**, 7.4, T12 |
| 04-02 | 히치 시 단일 `if` 증가로 스텝 시계가 뒤처짐 | 산술상 명백 | **타당 — 반영** | 1.3b (Floor(Elapsed×Rate)로 최신 스텝 채택, Skipped 별도 전달, 렌더/이벤트 catch-up 분리) |
| 04-03 | Pixel boiling이면 TSR 문제 없다는 단정 | 텍스처 패닝 TSR 스미어 다수 보고, `Has Pixel Animation` 존재 및 효과 불확실 보고(포럼 원문). TSR 공식 섹션은 열람 실패 | **타당 — 반영** | 2.2-1, 요약 7, T11 |
| 04-04 | CustomRotator 라디안 오입력, Normal XY 회전 보정 누락 | 0..1=360° 커뮤니티 확인 | **타당 — 반영** | 7.1 (Rand01 직결, 회전 시 XY 보정 명시, 기본안은 오프셋만) |
| 04-05 | 홀드 프레임 속도=0 일반화 | 정적 지오메트리도 카메라·깊이로 속도 산출(Epic temporal upscalers 문서 발췌) | **타당 — 반영** | 4장 Motion Blur (본 변형/컴포넌트/카메라 속도 분리) |
| 04-06 | 루트모션·Notify를 평가 12Hz에 일괄 귀속, 오래된 UE-42117 | Update/Evaluation 분리 확인. UE-42117 = 4.14.3/4.15 영향(미러) | **타당 — 반영** | 5장 표 루트모션·Notify 행, 1.2-C |
| 04-07 | 등록 제외와 `bNeverThrottle` 혼동 | Epic 직원: bNeverThrottle = "최소한 interpolate" (포럼 원문 재확인) | **타당 — 반영** | 1.2-F |
| 04-08 | `BaseVisibleDistanceFactorThesholds` 철자, "신기능 없음" 단정 | 실제 식별자 "Thesholds" 확인(API 발췌) | **타당 — 반영** | 1.2-C, 요약 1, 0장 |
| 04-09 | 24fps Step = on twos 자동 동일시 | Step은 키 사이 보간 방식일 뿐 | **타당 — 반영** | 6장 on twos 행, 1.3a |
| 04-10 | 오브젝트별 모션블러 불가의 인용 범위 초과 | 인용 스레드는 카메라/오브젝트 블러 분리 문제, 2022~2023 | **타당 — 반영** | 4장, 요약 7 (범위 축소, 아트 선택과 분리) |
| X-07 | Stepped 처리 F=불가 vs 04=근사, Bake Filter 누락 | `UCurveEditorBakeFilter`(BakeInterval, bUseSnapRateForInterval, custom range) 존재 확인(4.26 API·Python 발췌). Bake 간격 사용자 이슈 보고 | **타당 — 반영** (04 측) | 0장 표, 6장 Stepped 행(목적=근사 / 비파괴 스택 동등성=미확인, Bake + Constant 추가), T13. F 문서는 수정 권한 없음 → 통합 시 F 측 정리 필요 |
| (참고) API 확인 결과 절 | CVar 공식 Reference 실재(5.9), ForceAnimRate "지원 가능한 메시" 조건, CPD는 draw call 병합 보장 아님, Teleport의 Sync Group 예외 | 동의 | **반영** | 1.2-C 디버그 항목, 5장 Notify 행. CPD 관련: 2.1 표의 "배칭 유지"는 Skeletal Mesh 병합 보장이 아니라 MID 대비 이점으로 읽어야 함 [추정] |
