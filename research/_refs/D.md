# Agent D — 참고 URL 목록 (04_StopMotion_Animation.md)

> 표기: (원문) = 직접 다운로드해 본문 확인 / (발췌) = Cloudflare 차단으로 검색 엔진 발췌만 확인

## UE 5.8
- [Unreal Engine 5.8 Released (포럼 공지)](https://forums.unrealengine.com/t/unreal-engine-5-8-released/2729274) — (원문) 2026-06-17 출시, Skeletal Editor·Control Rig Physics/Dynamics·Direct Mesh Controls·Toon Shader·Movie Render Graph Production-Ready / 접근일 2026-11-23
- [UE 5.8 Release Notes](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes) — (발췌) 페이지 존재, Sequencer/Curve Editor 통합·실험적 animation mixer·Animation Layering 언급 / 직접 열람 실패 / 접근일 2026-11-23
- [5.8.1 Hotfix Released](https://forums.unrealengine.com/t/5-8-1-hotfix-released/2738864) — (발췌) 핫픽스 존재 / 접근일 2026-11-23

## Step 보간 / URO
- [Making bones teleport in an exporter skeletal animation](https://forums.unrealengine.com/t/making-bones-teleport-in-an-exporter-skeletal-animation/2543609) — (원문) Epic 직원: FBX 커브 Linear 가정, Step은 시퀀스 단위, URO가 Step을 보간, a.URO.DisableInterpolation, OnAnimUpdateRateParamsCreated/MaxEvalRateForInterpolation 예제 / 접근일 2026-11-23
- [Update rate optimizations smoothing out step interpolations](https://forums.unrealengine.com/t/update-rate-optimizations-smoothing-out-step-interpolations/2456347) — (원문) URO on 시 Step 보간 무너짐 보고 / 접근일 2026-11-23
- [Animation framerate (make it jagged)](https://forums.unrealengine.com/t/animation-framerate-make-it-jagged/453045) — (원문) Asset Details Interpolation Linear→Step, 12fps 자산 / 접근일 2026-11-23
- [Set Animation Interpolation Type for a Stepped Animation Look](https://forums.unrealengine.com/t/set-animation-interpolation-type-for-a-stepped-animation-look/156453) — (원문) 런타임 그래프에서 노드 없음 / 접근일 2026-11-23
- [animation playing inbetween/sub frames](https://forums.unrealengine.com/t/animation-playing-inbetween-sub-frames/1219195) — (원문) Step 설정 위치 / 접근일 2026-11-23
- [How can animation be evaluated at a specific frame rate?](https://forums.unrealengine.com/t/how-can-animation-be-evaluated-at-a-specific-frame-rate/295400) — (원문) UE4 시절 고프레임 bake 우회 / 접근일 2026-11-23
- [EAnimInterpolationType API](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EAnimInterpolationType) — (발췌) Linear/Step 열거형 / 접근일 2026-11-23
- [SetAnimationInterpolationType (4.27)](https://docs.unrealengine.com/4.27/en-US/BlueprintAPI/AnimationBlueprintLibrary/Interpolation/SetAnimationInte-/) — (발췌) 에디터 라이브러리 함수 / 접근일 2026-11-23
- [FAnimUpdateRateParameters API](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FAnimUpdateRateParameters) — (발췌) bInterpolateSkippedFrames "보간 또는 freeze" / 접근일 2026-11-23
- [FAnimUpdateRateParameters (4.26)](https://docs.unrealengine.com/4.26/en-US/API/Runtime/Engine/Engine/FAnimUpdateRateParameters/index.html) — (발췌) SetTrailMode/LookAhead 설명 / 접근일 2026-11-23
- [bEnableUpdateRateOptimizations (4.26)](https://docs.unrealengine.com/4.26/en-US/API/Runtime/Engine/Components/USkinnedMeshComponent/bEnableUpdateRat-/index.html) — (발췌) 속성 존재 / 접근일 2026-11-23
- [UE-192217](https://issues.unrealengine.com/issue/UE-192217) — (발췌) TrailMode GetInterpolationAlpha 이슈 / 접근일 2026-11-23
- [a.URO.ForceAnimRate (CVar wiki 5.4.4)](https://indxzero.github.io/ue544cvarwiki/articles/a.uro.forceanimrate) — (원문) 도움말·소스 발췌 / 접근일 2026-11-23
- [a.URO.DisableInterpolation (CVar wiki)](https://indxzero.github.io/ue544cvarwiki/articles/a.uro.disableinterpolation) — (원문) / 접근일 2026-11-23
- [a.URO.ForceInterpolation (CVar wiki)](https://indxzero.github.io/ue544cvarwiki/articles/a.uro.forceinterpolation) — (원문) / 접근일 2026-11-23
- [a.URO.Enable (CVar wiki)](https://indxzero.github.io/ue544cvarwiki/articles/a.uro.enable) — (원문) MovieRenderPipeline이 0으로 강제 / 접근일 2026-11-23
- [a.URO.Draw (CVar wiki)](https://indxzero.github.io/ue544cvarwiki/articles/a.uro.draw) — (원문) / 접근일 2026-11-23
- [Update Rate Optimization break the rotation of motion matching](https://forums.unrealengine.com/t/update-rate-optimization-break-the-rotation-of-motion-matching/2577470) — (발췌) URO+Offset Root Bone 문제 / 접근일 2026-11-23
- [UE-42117](https://issues.unrealengine.com/issue/UE-42117) — (발췌) URO가 루트모션 동작 변경 / 접근일 2026-11-23
- [Animation Optimization](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-optimization-in-unreal-engine) — (발췌) 루트모션 시 병렬 업데이트 불가 / 접근일 2026-11-23

## Budget Allocator / Tick / Snapshot / Evaluator
- [Animation Budget Allocator](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-budget-allocator-in-unreal-engine) — (발췌) 플러그인, a.Budget.*, SkeletalMeshComponentBudgeted / 접근일 2026-11-23
- [AnimationBudgetAllocator doesn't utilize Interpolation…](https://forums.unrealengine.com/t/animationbudgetallocator-doesnt-utilize-interpolation-on-registered-components-and-it-feels-like-framerate-drop-what-is-a-proper-way-to-address-it/2663219) — (원문) Epic 직원: 틱/보간/스킵 3버킷, MaxInterpolatedComponents, bNeverThrottle / 접근일 2026-11-23
- [SetComponentTickInterval](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UActorComponent/SetComponentTickInterval) — (발췌) / 접근일 2026-11-23
- [FTickFunction::TickInterval (4.27)](https://docs.unrealengine.com/4.27/en-US/API/Runtime/Engine/Engine/FTickFunction/TickInterval/) — (발췌) ≤0이면 매 프레임 / 접근일 2026-11-23
- [Animation Pose Snapshot](https://dev.epicgames.com/documentation/unreal-engine/animation-pose-snapshot-in-unreal-engine) — (발췌) Save Pose Snapshot / Pose Snapshot 노드 / 접근일 2026-11-23
- [SnapshotPose BP API](https://dev.epicgames.com/documentation/unreal-engine/BlueprintAPI/Animation/Pose/SnapshotPose) — (발췌) LOD 기준 저장 / 접근일 2026-11-23
- [FAnimNode_SequenceEvaluator](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/AnimGraphRuntime/FAnimNode_SequenceEvaluator) — (발췌) / 접근일 2026-11-23
- [AnimNode_SequenceEvaluator (5.1 Python)](https://docs.unrealengine.com/5.1/en-US/PythonAPI/class/AnimNode_SequenceEvaluator.html) — (발췌) Teleport To Explicit Time 설명 / 접근일 2026-11-23
- [USequenceEvaluatorLibrary](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/AnimGraphRuntime/USequenceEvaluatorLibrary) — (발췌) SetExplicitTime, Experimental / 접근일 2026-11-23
- [Single Frame animation does not extract root motion](https://forums.unrealengine.com/t/single-frame-animation-does-not-extract-root-motion/2507015) — (발췌) Teleport 끄면 루트모션 동작 / 접근일 2026-11-23

## Sequencer
- [Keys and Curves](https://dev.epicgames.com/documentation/unreal-engine/keys-and-curves-in-unreal-engine) — (발췌) Auto/User/Break/Linear/Constant / 접근일 2026-11-23
- [Animation Curve Editor](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-curve-editor-in-unreal-engine) — (발췌) Constant 탄젠트 / 접근일 2026-11-23
- [MovieSceneEvaluationType (4.26 Python)](https://docs.unrealengine.com/4.26/en-US/PythonAPI/class/MovieSceneEvaluationType.html) — (발췌) Frame Locked vs With Sub Frames / 접근일 2026-11-23
- [MovieSceneEvaluationType (5.0 Python)](https://docs.unrealengine.com/5.0/en-US/PythonAPI/class/MovieSceneEvaluationType.html) — (발췌) / 접근일 2026-11-23
- [Sequencer: Lock to Display Rate](https://forums.unrealengine.com/t/sequencer-lock-to-display-rate/2713942) — (원문) Epic 직원(2026-03): SetMaxFPS 사용, 고정 틱 시 무시, 권장하지 않는 이유 / 접근일 2026-11-23
- [Sequencer drops Stepped/Limited Animation frames](https://forums.unrealengine.com/t/sequencer-drops-stepped-limited-animation-frames/151128) — (원문) 레이트 불일치 시 프레임 드롭(UE4) / 접근일 2026-11-23
- [Lock display rate in sequencer breaks MRQ motion blur](https://forums.unrealengine.com/t/lock-display-rate-in-sequencer-breaks-mrq-motion-blur/785979) — (발췌) / 접근일 2026-11-23
- [MPC parameter key type bug](https://forums.unrealengine.com/t/mpc-parameter-inside-a-sequence-creates-a-key-that-doesnt-respect-the-selected-key-type/2653963) — (발췌) / 접근일 2026-11-23

## Material / Rendering
- [Constant Material Expressions (Time)](https://dev.epicgames.com/documentation/unreal-engine/constant-material-expressions-in-unreal-engine) — (발췌) Ignore Pause, Period / 접근일 2026-11-23
- [UMaterialExpressionTime](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionTime) — (발췌) / 접근일 2026-11-23
- [Using Material Parameter Collections](https://dev.epicgames.com/documentation/unreal-engine/using-material-parameter-collections-in-unreal-engine) — (발췌) 스칼라/벡터 각 1024, 런타임 Set / 접근일 2026-11-23
- [Custom Primitive Data](https://dev.epicgames.com/documentation/unreal-engine/storing-custom-data-in-unreal-engine-materials-per-primitive) — (발췌) Use Custom Primitive Data, 인덱스, 기본값 0, 드로콜 절감 / 접근일 2026-11-23
- [SetCustomPrimitiveDataFloat](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UPrimitiveComponent/SetCustomPrimitiveDataFloat) — (발췌) 런타임 전용, 비직렬화 / 접근일 2026-11-23
- [r.MotionBlur.TargetFPS (CVar wiki)](https://indxzero.github.io/ue544cvarwiki/articles/r.motionblur.targetfps) — (원문) -1/0/1~120 의미 / 접근일 2026-11-23
- [MotionBlurTargetFPS (4.26 API)](https://docs.unrealengine.com/4.26/en-US/API/Runtime/Engine/Engine/FPostProcessSettings/MotionBlurTargetFPS/index.html) — (발췌) / 접근일 2026-11-23
- [r.Velocity.EnableVertexDeformation (CVar wiki)](https://indxzero.github.io/ue544cvarwiki/articles/r.velocity.enablevertexdeformation) — (원문) WPO 속도 출력 0/1/2 / 접근일 2026-11-23
- [Disable camera motion blur but keep object blur?](https://forums.unrealengine.com/t/is-it-possible-to-disable-camera-motion-blur-but-leave-object-motion-blur-intact/530067) — (발췌) 오브젝트별 모션블러 불가 / 접근일 2026-11-23

## 커뮤니티 / 서드파티 / Blender
- [Simulating Low Framerate for an anime style game?](https://forums.unrealengine.com/t/simulating-low-framerate-for-an-anime-style-game/2675014) — (원문) 물리·입력 제약, movement accumulator 패턴 / 접근일 2026-11-23
- [Stop-motion animation effect for individual actors?](https://forums.unrealengine.com/t/stop-motion-animation-effect-for-individual-actors/1417879) — (원문) PlayRate 0 + 프레임 점프 / 접근일 2026-11-23
- [Community Tutorial: Unreal 5.3 "Animating on twos"](https://forums.unrealengine.com/t/community-tutorial-unreal-5-3-animating-on-twos-effect/1366940) — (원문) 링크만, 튜토리얼 본문 미열람 / 접근일 2026-11-23
- [Fab: Stepped Animation Primer](https://www.fab.com/listings/9bb88393-603e-457f-9296-0b77715e7b6e) — (발췌) 스로틀+보간 비활성, 기본 8fps / 접근일 2026-11-23
- [Reimport does not respect Use Default Sample Rate](https://forums.unrealengine.com/t/reimport-for-animation-sequence-does-not-respect-use-default-sample-rate-checkbox/381667) — (발췌) Custom Sample Rate 관련 / 접근일 2026-11-23
- [Discrepancy on animation interpolation in Multiplayer](https://forums.unrealengine.com/t/discrepancy-on-the-animation-interpolation-in-multiplayer/1799141) — (발췌) / 접근일 2026-11-23
- [Blender Manual 4.5 — F-Curve Modifiers](https://docs.blender.org/manual/en/4.5/editors/graph_editor/fcurves/modifiers.html) — (발췌) Stepped Interpolation: Step Size/Offset/Start·End Frame / 접근일 2026-11-23
