# 08. References — 전체 출처 목록

> 2026-11-23 / 접근일은 모두 2026-11-23
> 구성: §1 출처 신뢰 등급 → §2 에이전트별 참고 목록(각 에이전트가 직접 정리한 `_refs/*.md` 원문 수록) → §3 Codex 교차검증에서 추가로 인용한 URL
>
> **검증 수준 주의**
> - `dev.epicgames.com`은 모든 에이전트가 Cloudflare 차단으로 직접 fetch하지 못했다. 공식 문서 항목은 대부분 **검색 엔진 발췌 확인**이다.
> - Codex는 일부 페이지(`application_version=5.8` API 등)를 색인·발췌로 확인했다.
> - 버전 표기가 없는 Epic URL은 최신판(5.8/5.9)으로 바뀔 수 있다.
> - 4.x/5.0~5.6 문서는 각 본문에서 `[버전차]`로 표시했다.

## 1. 출처 신뢰 등급 (브리프 8절 우선순위)

| 등급 | 유형 | 대표 출처 |
|---|---|---|
| 1 | Epic 공식 문서 | dev.epicgames.com 문서/API (VSM, Lumen Technical Details, Substrate Overview, ENoiseFunction, FAnimUpdateRateParameters 등) |
| 2 | UE 5.8 Release Notes / 공식 공지 | 5.8 Release Notes, 포럼 "Unreal Engine 5.8 Released", 5.8.1 Hotfix |
| 3 | UE 소스코드 | **미열람** (GitHub 비공개 저장소, 계정 연동 필요) |
| 4 | Epic Developer Community | forums.unrealengine.com의 Epic 직원 답변, issues.unrealengine.com |
| 5 | 공식 기술 강연·블로그 | Epic tech blog (Noise, 2016), ASC/British Cinematographer 인터뷰 |
| 6 | 커뮤니티·튜토리얼 | Tom Looman 5.8 정리, 80.lv, CVar 위키(5.4.4), bgolus, Blender 매뉴얼 |

## 2. 에이전트별 참고 목록


### Agent A 참고 URL (01_Clay_PBR.md)

※ dev.epicgames.com 페이지는 직접 fetch가 Cloudflare로 차단되어 검색 엔진 발췌로 확인함.

- [Unreal Engine 5.8 Release Notes](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes) — 5.8 릴리스 노트 실재, Substrate Toon Shading(Experimental, Blendable GBuffer 기반), AxF 임포트 / 접근일 2026-11-23
- [Unreal Engine 5.8 is now available (Epic news)](https://www.unrealengine.com/news/unreal-engine-5-8-is-now-available) — Toon shader Experimental, 일부 기능 Beta/Experimental 고지 / 접근일 2026-11-23
- [CG Channel UE 5.8 기사](https://www.cgchannel.com/?p=176531) — Toon Shading Forward 미지원 등 2차 확인 / 접근일 2026-11-23
- [Unreal Engine 5.7 Release Notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-7-release-notes) — Substrate Production Ready + 신규 프로젝트 기본 활성 / 접근일 2026-11-23
- [Overview of Substrate Materials](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-substrate-materials-in-unreal-engine) — 레거시 머티리얼 컴파일 시 변환, 단방향 변환, 비활성 시 검은 렌더, 단일 Shading Model 폴백, Material Layers Experimental / 접근일 2026-11-23
- [Programming with Substrate GBuffer Formats](https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-with-substrate-gbuffer-formats) — Blendable/Adaptive, 템플릿별 기본, 쿠킹 ~15% / 접근일 2026-11-23
- [Forum: Substrate Second Roughness / Blendable GBuffer](https://forums.unrealengine.com/t/substrate-second-roughness-leads-to-no-visual-change-when-using-the-blendable-gbuffer-format/2719356) — Blendable에서 MFP SSS·colored specular·glint·layering 미지원(스태프 답변 보고) / 접근일 2026-11-23
- [Forum: Substrate Feedback Thread](https://forums.unrealengine.com/t/substrate-feedback-thread/691314) — Use Subsurface Diffusion 해제 시 Subsurface 모델 유사 동작, MFP+Thickness 사용 권고 / 접근일 2026-11-23
- [Forum: SSS controls do nothing in basic substrate BSDF](https://forums.unrealengine.com/t/sss-controls-do-nothing-in-basic-substrate-bsdf/2838173) — Slab SSS 미동작 사용자 보고 / 접근일 2026-11-23
- [UMaterialExpressionSubstrateSlab API](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionSubstrateSlab-) — SSSMFP, SSSMFPScale, SubsurfaceProfile 입력 / 접근일 2026-11-23
- [MaterialExpressionSubstrateSlabBSDF Python API](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MaterialExpressionSubstrateSlabBSDF) — 상층 Slab은 Simple Volume만, Diffusion 계열 비-Opaque 폴백, Profile 이중 지정 / 접근일 2026-11-23
- [EMaterialSubSurfaceType API](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EMaterialSubSurfaceType) — SSS Type 열거값 / 접근일 2026-11-23
- [Subsurface Profile Shading Model](https://dev.epicgames.com/documentation/en-us/unreal-engine/subsurface-profile-shading-model-in-unreal-engine) — 화면공간 기반, Burley TAA 필요, r.SSS.* CVar / 접근일 2026-11-23
- [Shading Models in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/shading-models-in-unreal-engine) — Subsurface는 저비용·저품질, Subsurface Profile은 고급 스킨용 / 접근일 2026-11-23
- [Physically Based Materials](https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine) — Specular 0.5≈4%, Base Color 0~1 클램프, 변동은 Roughness로 / 접근일 2026-11-23
- [Instanced Materials](https://dev.epicgames.com/documentation/unreal-engine/instanced-materials-in-unreal-engine) — Static 파라미터 조합별 컴파일, MIC/MID 차이 / 접근일 2026-11-23
- [Using Material Layers](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-layers-in-unreal-engine) — Layer Blend, BlendMaterialAttributes / 접근일 2026-11-23
- [indxzero UE5 CVar wiki: r.SSS.Quality](https://indxzero.github.io/ue544cvarwiki/articles/r.sss.quality) — 서드파티, 기본값 참고만 / 접근일 2026-11-23
- [Modelling clay — Wikipedia](https://en.wikipedia.org/wiki/Modelling_clay) — 유성 점토 비건조, 폴리머 클레이 조성 / 접근일 2026-11-23
- [CAMEO: Plasticine](https://cameo.mfa.org/wiki/Plasticine) — Plasticine 조성 / 접근일 2026-11-23
- [Patent US11274193B2 Modelling compound](https://patents.google.com/patent/US11274193B2/en) — 탄화수소 오일/왁스 + 고농도 필러 / 접근일 2026-11-23
- [Jensen et al. 2001 BSSRDF (Cornell 강의자료)](https://www.cs.cornell.edu/courses/cs667/2005sp/readings/jensen01.pdf) — 왁스 등 SSS 재질 일반 / 접근일 2026-11-23
- [AWN: Aardman 50 — Inside the Clay, Felt, and Fingerprints](https://awn.com/animationworld/aardman-50-inside-clay-felt-and-fingerprints) — 불완전함·손길 유지(도입부만) / 접근일 2026-11-23
- [Animation Magazine: Aardman running out of plasticine](https://animationmagazine.net/2023/11/aardman-animations-studio-is-running-out-of-plasticine) — Newplast 공급 이슈 / 접근일 2026-11-23


### Agent B 참고 URL — Fingerprint & Surface Detail

> 주의: dev.epicgames.com은 curl 직접 접근 시 Cloudflare 챌린지로 실패했다. Epic 문서는 WebSearch 결과 본문 발췌로 확인했다.

## Epic 공식 문서 / 릴리스 노트
- [Unreal Engine 5.8 Release Notes](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes) — 5.8 정식 릴리스 존재, Substrate Toon Shading(Experimental, Blendable GBuffer legacy 기반), Substrate 관련 수정 / 접근일 2026-11-23
- [5.8.1 Hotfix Released (Forum)](https://forums.unrealengine.com/t/5-8-1-hotfix-released/2738864) — 5.8.1 핫픽스 존재 / 접근일 2026-11-23
- [Bump Mapping without Tangent Space](https://dev.epicgames.com/documentation/en-us/unreal-engine/bump-mapping-without-tangent-space-in-unreal-engine) — PerturbNormalLQ(ddx/ddy, 2x2 블록 아티팩트), PerturbNormalHQ(3 샘플), PreparePerturbNormalHQ, ComputeFilterWidth 미노출, Tangent Space Normal OFF 필요 / 접근일 2026-11-23
- [Bump Mapping without Tangent Space (4.26)](https://docs.unrealengine.com/4.26/RenderingAndGraphics/Materials/BumpMappingWithoutTangentSpace) — 구버전 대조 / 접근일 2026-11-23
- [Vector Material Expressions](https://dev.epicgames.com/documentation/en-us/unreal-engine/vector-material-expressions-in-unreal-engine) — PreSkinnedLocalPosition(기본 포즈 위치, per-vertex 출력용), PreSkinnedLocalNormal(로컬 정렬 triplanar) / 접근일 2026-11-23
- [Vector Material Expressions (ko-kr)](https://dev.epicgames.com/documentation/ko-kr/unreal-engine/vector-material-expressions-in-unreal-engine) — 정적 메시에서는 일반 로컬 위치 반환 서술 / 접근일 2026-11-23
- [UMaterialExpressionPreSkinnedPosition API](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionPreSkinnedPos-) — 클래스 존재 / 접근일 2026-11-23
- [UMaterialExpressionPreSkinnedLocalNormal API](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionPreSkinnedLoc-) — 클래스 존재 / 접근일 2026-11-23
- [Texturing Material Functions](https://dev.epicgames.com/documentation/en-us/unreal-engine/texturing-material-functions-in-unreal-engine) — WorldAlignedTexture 월드 공간 타일링, 움직이는 오브젝트에서 floating 경고 / 접근일 2026-11-23
- [Texturing Material Functions (zh-CN)](https://dev.epicgames.com/documentation/unreal-engine/texturing-material-functions-in-unreal-engine?lang=zh-CN) — WorldAlignedNormal 입력(TextureSize 월드 단위, 투영 축) 발췌 / 접근일 2026-11-23
- [ENoiseFunction API](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/ENoiseFunction) — Noise 함수별 instruction/텍스처 비용, Fast Gradient "BAD for bumps", Voronoi 셀당 ~20 instr / 접근일 2026-11-23
- [ENoiseFunction (4.27)](https://docs.unrealengine.com/4.27/API/Runtime/Engine/Materials/ENoiseFunction/index.html) — 구버전 수치 대조 / 접근일 2026-11-23
- [MaterialExpressionNoise Python API](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MaterialExpressionNoise) — Noise 표현식 속성, Simplex 설명 / 접근일 2026-11-23
- [Utility Material Expressions](https://dev.epicgames.com/documentation/en-us/unreal-engine/utility-material-expressions-in-unreal-engine) — BumpOffset 등 Utility 목록, Texture Variation 항목은 발췌에서 미발견 / 접근일 2026-11-23
- [Adding Detail Textures](https://dev.epicgames.com/documentation/en-us/unreal-engine/adding-detail-textures-to-unreal-engine-materials) — DetailTexturing 함수, DetailNormal 입력 / 접근일 2026-11-23
- [UE-11877 (Issue)](https://issues.unrealengine.com/issue/UE-11877) — DetailTexturing의 Detail Normal 스케일링 차이 / 접근일 2026-11-23
- [Draw Material to Render Target (Blueprint API)](https://dev.epicgames.com/documentation/unreal-engine/BlueprintAPI/Rendering/DrawMaterialtoRenderTarget) — 쿼드 렌더, 비싼 연산 경고 / 접근일 2026-11-23
- [UKismetRenderingLibrary::DrawMaterialToRenderTarget](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UKismetRenderingLibrary/DrawMaterialToRenderTarget) — C++ API 존재 / 접근일 2026-11-23
- [Blueprint Render Targets Overview (4.26)](https://docs.unrealengine.com/4.26/en-US/RenderingAndGraphics/RenderTargets/BlueprintRenderTargets/Overview) — 샘플 중인 RT에 그리기 불가 / 접근일 2026-11-23
- [Creating Textures Using Blueprints and Render Targets (4.27)](https://docs.unrealengine.com/4.27/en-US/RenderingAndGraphics/RenderTargets/BlueprintRenderTargets/HowTo/CreatingTextures) — 베이크 Blueprint 절차 / 접근일 2026-11-23
- [UTG_Expression_NormalFromHeightMap (Texture Graph API)](https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/TextureGraph/UTG_Expression_NormalFromHeightM-) — Texture Graph Height→Normal(Offset) 존재 / 접근일 2026-11-23
- [EBakeMapType (MeshModelingToolsExp API)](https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/MeshModelingToolsExp/EBakeMapType) — Modeling 베이크 맵 종류(Height, Normal 등) / 접근일 2026-11-23
- [Getting the Most Out of Noise in UE4 (Epic Tech Blog, 2016)](https://www.unrealengine.com/en-US/tech-blog/getting-the-most-out-of-noise-in-ue4) — Voronoi 비용, 베이크 권고 / 접근일 2026-11-23

## Epic Developer Community / 이슈
- [PreparePerturbNormalHQ Usage](https://forums.unrealengine.com/t/prepareperturbnormalhq-usage/21980) — HQ 함수 사용법 혼란 / 접근일 2026-11-23
- [How can I convert height to normal in material?](https://forums.unrealengine.com/t/how-can-i-convert-height-to-normal-in-material/52075) — NormalFromHeightmap 함수 언급 / 접근일 2026-11-23
- [Create Normal map from (generated) height map](https://forums.unrealengine.com/t/create-normal-map-from-generated-height-map/138800) — NormalFromHeightmap은 Texture Object 필요 / 접근일 2026-11-23
- [DDX/DDY normal artifacts](https://forums.unrealengine.com/t/trying-to-create-normal-from-ddx-and-ddy-but-i-get-point-and-line-like-artifacts/2450372) — 거리 의존 격자 아티팩트 보고 / 접근일 2026-11-23
- [Material Noise node produces values out of range](https://forums.unrealengine.com/t/material-noise-node-produces-values-out-of-range/312994) — 5.6 Noise 출력 범위 초과 보고 / 접근일 2026-11-23
- [Is BlendAngleCorrectedNormals the correct way...](https://forums.unrealengine.com/t/is-blendanglecorrectednormals-the-correct-way-to-combine-two-normals/115323) — 탄젠트 공간 전용 연산(Epic 답변) / 접근일 2026-11-23
- [BlendNormalsAndRoughness / BlendAngleCorrectedNormals](https://forums.unrealengine.com/t/blendnormalsandroughness-blendanglecorrectednormals/315329) — 함수 경로, 정규화 문제 / 접근일 2026-11-23
- [How do I sample LocalPosition ... before pose deformation](https://forums.unrealengine.com/t/how-do-i-sample-localposition-in-material-of-skeletalmesh-before-pose-deformation-is-applied/484439) — LocalPosition이 스키닝 후 좌표 / 접근일 2026-11-23
- [Triplanar mapping for skeletal meshes without UV maps](https://forums.unrealengine.com/t/triplanar-mapping-for-skeletal-meshes-without-uv-maps/234056) — 스켈레탈 triplanar swimming / 접근일 2026-11-23
- [Triplanar mapping for skeletal meshes and nanite tesselation](https://forums.unrealengine.com/t/triplanar-mapping-for-skeletal-meshes-and-nanite-tesselation/2055956) — Nanite Tessellation 시 pre-skinned triplanar 깨짐 보고 / 접근일 2026-11-23
- [LocalPosition node with Nanite Skinned meshes](https://forums.unrealengine.com/t/material-localposition-node-does-not-work-correctly-with-nanite-skinned-meshes/2689274) — 5.7에서 수정된 것으로 보인다는 Epic 답변 / 접근일 2026-11-23
- [UE5.5.4 SkeletalMesh Nanite Pre-Skinned Local Bounds](https://forums.unrealengine.com/t/ue5-5-4-skeltalmesh-nanite-pre-skinned-local-bounds/2531154) — Nanite 시 PreSkinned Bounds 값 변화 / 접근일 2026-11-23
- [Vertex color on Nanite Skeletal Mesh](https://forums.unrealengine.com/t/vertex-color-does-not-work-on-skeletal-mesh-with-nanite-enabled/2672630) — 버텍스 컬러 검게 나옴 보고 / 접근일 2026-11-23
- [Is it possible to "lock" a worldaligned texture?](https://forums.unrealengine.com/t/is-it-possible-to-lock-a-worldaligned-texture/392536) — 로컬 투영은 함수 수정 필요 / 접근일 2026-11-23
- [WorldAlignedTexture node is blurring texture](https://forums.unrealengine.com/t/worldalignedtexture-node-is-blurring-texture/411683/16) — 샘플러 설정 해결책 / 접근일 2026-11-23
- [Material randomize (TextureVariation 4.26)](https://forums.unrealengine.com/t/material-randomize/154369) — TextureVariation 노드 4.26 도입 언급 / 접근일 2026-11-23
- [Community Tutorial: Material Texture Variation Node](https://forums.unrealengine.com/t/community-tutorial-material-texture-variation-node/2531767) — Texture Variation 노드 사용 / 접근일 2026-11-23
- [Randomized Tiling Function](https://forums.unrealengine.com/t/randomized-tiling-function-eliminate-repeating-patterns-in-your-textures/124519) — Tiling and Blending 기반 함수(4.22) / 접근일 2026-11-23
- [Normal maps baked in Blender are incorrectly rendered](https://forums.unrealengine.com/t/normal-maps-baked-in-blender-are-incorrectly-rendered/291743) — Blender(OpenGL)→UE Flip Green Channel / 접근일 2026-11-23
- [How To Inverted Normal Heights](https://forums.unrealengine.com/t/how-to-inverted-normal-heights/2678313) — 노멀 반전 혼동 사례 / 접근일 2026-11-23

## 튜토리얼 / 커뮤니티 / 외부
- [UE5 Triplanar Deep Dive Part 1 (80.lv)](https://80.lv/articles/ue5-triplanar-deep-dive-from-worldalignedtexture-to-high-quality-normals-part-1) — WorldAlignedTexture 마스크/Lerp 구조 / 접근일 2026-11-23
- [UE5 Triplanar Deep Dive Part 2 (80.lv)](https://80.lv/articles/ue5-triplanar-deep-dive-from-worldalignedtexture-to-high-quality-normals-part-2) — WorldAlignedNormal_HighQuality, Modernized 함수(Local Space) / 접근일 2026-11-23
- [Normal Mapping for a Triplanar Shader (Ben Golus)](https://bgolus.medium.com/normal-mapping-for-a-triplanar-shader-10bf39dca05a) — triplanar 노멀 swizzle/블렌딩 원리 / 접근일 2026-11-23
- [Hex-Tiling UE5 implementation (ArtStation)](https://engelmanna.artstation.com/projects/ArB0aX) — Hex-tiling 머티리얼 구현 / 접근일 2026-11-23
- [Blender Manual — Bump Node (4.5)](https://docs.blender.org/manual/en/4.5/render/shader_nodes/vector/bump.html) — Strength/Distance/Invert/Height 정의 / 접근일 2026-11-23
- [Blender Manual — Bump Node (5.2)](https://docs.blender.org/manual/en/5.2/render/shader_nodes/vector/bump.html) — Filter Width 입력 추가 / 접근일 2026-11-23


### Agent C 참고 URL (Geometry Deformation)

> 주의: dev.epicgames.com 페이지는 Cloudflare로 직접 열람 실패 → WebSearch 색인 발췌로 확인.

## Epic 공식 문서 / 릴리스 노트
- [Unreal Engine 5.8 Release Notes](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes) — 5.8 존재, Nanite Tessellation VSM 런타임 비활성 CVar 추가, AMD 버그 수정, Skeletal Editor Morph Target 편집 기능 / 접근일 2026-11-23
- [Unreal Engine 5.7 Release Notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-7-release-notes) — "Nanite Foliage and Skinning (Experimental)" 섹션 / 접근일 2026-11-23
- [Nanite Virtualized Geometry](https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-virtualized-geometry-in-unreal-engine) — Nanite Tessellation 정의(동적 프로그래머블 변위), 오프라인 어댑티브 테셀레이터 / 접근일 2026-11-23
- [Working with Nanite-Enabled Content](https://dev.epicgames.com/documentation/en-us/unreal-engine/working-with-naniteenabled-content) — Max World Position Offset Displacement, Bounds 확장 / 접근일 2026-11-23
- [Nanite Technical Details](https://dev.epicgames.com/documentation/unreal-engine/nanite-technical-details?lang=en-US) — Evaluate WPO 시각화, WPO Disable Distance / 접근일 2026-11-23
- [Virtual Shadow Maps](https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-shadow-maps-in-unreal-engine) — WPO 캐시 무효화 원리, Shadow Cache Invalidation Behavior, WPO Disable Distance / 접근일 2026-11-23
- [EShadowCacheInvalidationBehavior](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EShadowCacheInvalidationBehavior) — Auto/Rigid/Static/Always 의미 / 접근일 2026-11-23
- [ShadowCacheInvalidationBehavior (Python 5.3)](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/ShadowCacheInvalidationBehavior?application_version=5.3) — Rigid 설명(5.3 버전) / 접근일 2026-11-23
- [Lumen Technical Details](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine) — SW RT가 WPO 미지원, Skeletal 카드 6장 / 접근일 2026-11-23
- [Lumen World Cache](https://dev.epicgames.com/documentation/unreal-engine/lumen-world-cache-in-unreal-engine) — HW RT 히트 기반, WPO 메시 동작 / 접근일 2026-11-23
- [Ray Tracing Performance Guide](https://dev.epicgames.com/documentation/unreal-engine/ray-tracing-performance-guide-in-unreal-engine?lang=en-US) — WPO의 BLAS 재빌드 비용, 거리 제한 / 접근일 2026-11-23
- [Displace Tool](https://dev.epicgames.com/documentation/en-us/unreal-engine/displace-tool-in-unreal-engine) — Subdivision 후 변위, Perlin 모드, Weight map, 텍스처 굽기 권장 / 접근일 2026-11-23
- [FPerlinLayerProperties](https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/MeshModelingTools/FPerlinLayerProperties?lang=en-US) — 레이어별 Frequency/Intensity / 접근일 2026-11-23
- [Apply Perlin Noise to Mesh (Geometry Script)](https://dev.epicgames.com/documentation/en-us/unreal-engine/BlueprintAPI/GeometryScript/Deformations/ApplyPerlinNoisetoMesh) — 3D Perlin 변위, Selection / 접근일 2026-11-23
- [Apply Displace from Texture Map](https://dev.epicgames.com/documentation/en-us/unreal-engine/BlueprintAPI/GeometryScript/Deformations/ApplyDisplacefromTextureMap) — 텍스처+UV 변위 / 접근일 2026-11-23
- [Compute Tangents (Geometry Script)](https://dev.epicgames.com/documentation/unreal-engine/BlueprintAPI/GeometryScript/Normals/ComputeTangents?lang=en-US) — 탄젠트/법선 재계산 함수 존재 / 접근일 2026-11-23
- [Geometry Scripting Reference](https://dev.epicgames.com/documentation/en-us/unreal-engine/geometry-scripting-reference-in-unreal-engine) — Geometry Script 레퍼런스 / 접근일 2026-11-23
- [VirtualHeightfieldMesh API](https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/VirtualHeightfieldMesh) — Experimental 플러그인 경로 / 접근일 2026-11-23
- [Deformer Graph](https://dev.epicgames.com/documentation/en-us/unreal-engine/deformer-graph-in-unreal-engine) — GPU 전용 변형, Custom Compute Kernel / 접근일 2026-11-23
- [Skeletal Mesh Rendering Paths](https://dev.epicgames.com/documentation/en-us/unreal-engine/skeletal-mesh-rendering-paths-in-unreal-engine) — Skin Cache, Recompute Tangents 2패스·시임, Deformer Graph 시 Skin Cache 미사용 / 접근일 2026-11-23
- [UMaterialExpressionPreSkinnedPosition](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionPreSkinnedPos-) — 표현식 클래스 존재 / 접근일 2026-11-23
- [MaterialExpressionPreSkinnedPosition (Python)](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MaterialExpressionPreSkinnedPosition) — 표현식 존재 / 접근일 2026-11-23
- [NaniteDisplacedMeshComponent (Python 5.6)](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/NaniteDisplacedMeshComponent?application_version=5.6) — nanite_pixel_programmable_distance / 접근일 2026-11-23

## Epic 포럼 / 이슈 트래커
- [Unreal Engine 5.8 Released (포럼)](https://forums.unrealengine.com/t/unreal-engine-5-8-released/2729274) — 5.8 출시 공지 / 접근일 2026-11-23
- [5.8.1 Hotfix Released](https://forums.unrealengine.com/t/5-8-1-hotfix-released/2738864) — 핫픽스 존재 / 접근일 2026-11-23
- [Status of Skinned Meshes and Nanite Support](https://forums.unrealengine.com/t/status-of-skinned-meshes-and-metahuman-and-nanite-support/2835575) — 5.8 Nanite skinning 기능 대부분 미지원(Epic 답변) / 접근일 2026-11-23
- [Nanite Skeletal Meshes - Morph Targets / Cloth](https://forums.unrealengine.com/t/nanite-skeletal-meshes-morph-targets-cloth/2062994) — 5.5 Morph/Cloth 미지원 / 접근일 2026-11-23
- [UE5.5 Skeletal Mesh Nanite Displacement Problem](https://forums.unrealengine.com/t/ue5-5-skeletal-mesh-nanite-displacement-problem/2212080) — Skeletal 변위 문제 / 접근일 2026-11-23
- [Nanite Displacement bugged in 5.8 but not 5.7](https://forums.unrealengine.com/t/nanite-displacement-bugged-in-exact-same-landscape-in-ue-5-8-but-not-in-ue-5-7/2739815) — 5.8 회귀 보고 / 접근일 2026-11-23
- [Nanite Tessellation wrong direction UE-367789](https://forums.unrealengine.com/t/nanite-tessellation-pushes-displacement-in-the-wrong-direction-on-landscapes-with-z-scale-ue-367789-still-in-5-8/2845653) — 5.8에서도 재현 / 접근일 2026-11-23
- [Nanite Tessellation usage recommendation](https://forums.unrealengine.com/t/nanite-tessellation-usage-recommendation/2663223) — 5.6 문서상 Experimental, GPU 2ms 보고 / 접근일 2026-11-23
- [WPO causes shadow glitches with VSM caching](https://forums.unrealengine.com/t/wpo-causes-shadow-glitches-when-rendering-with-vsm-using-caching-default/2707254) — Max WPO Displacement가 캐시와 무관(Epic 답변) / 접근일 2026-11-23
- [UE-219540](https://issues.unrealengine.com/issue/UE-219540) — Static이어도 WPO가 동적 캐시에 그려짐 / 접근일 2026-11-23
- [UE-328823](https://issues.unrealengine.com/issue/UE-328823) — Nanite Skeletal이 Rigid여도 VSM 무효화 / 접근일 2026-11-23
- [VSM Cached Page mode in 5.8](https://forums.unrealengine.com/t/vsm-cached-page-mode-in-5-8/2843727) — 제목만 확인, 본문 미열람 / 접근일 2026-11-23
- [UE-247597](https://issues.unrealengine.com/issue/UE-247597) — Max WPO Displacement/Bounds Scale 관련 / 접근일 2026-11-23
- [World Position Offset and Mesh Collision](https://forums.unrealengine.com/t/world-position-offset-and-mesh-collision/123726) — WPO가 콜리전 미반영 / 접근일 2026-11-23
- [UE-150916](https://issues.unrealengine.com/issue/UE-150916) — Landscape Bake WPO into Collision 버그 / 접근일 2026-11-23
- [WorldNormal ignores WPO (answers)](https://answers.unrealengine.com/questions/247152/view.html) — WPO가 법선을 바꾸지 않음 / 접근일 2026-11-23
- [WorldNormal ignores World Position Offset](https://forums.unrealengine.com/t/worldnormal-ignores-world-position-offset/322815) — Cross product 법선 재구성 사례 / 접근일 2026-11-23
- [Setting triangle normal low poly water](https://forums.unrealengine.com/t/setting-triangle-normal-low-poly-water/46116/2) — NormalFromHeightmap 우회 / 접근일 2026-11-23
- [Sample LocalPosition before pose deformation](https://forums.unrealengine.com/t/how-do-i-sample-localposition-in-material-of-skeletalmesh-before-pose-deformation-is-applied/484439) — 포즈 LocalPosition 미끄러짐 / 접근일 2026-11-23
- [Get Pre-Skinned Local Position inside a material function](https://forums.unrealengine.com/t/get-pre-skinned-local-position-inside-a-material-function/464661) — 머티리얼 함수 내 제약 / 접근일 2026-11-23
- [Add local position offset in material](https://forums.unrealengine.com/t/is-there-a-way-to-add-local-position-offset-in-material/2652029) — 5.6 Skeletal 법선 매 프레임 재계산 언급 / 접근일 2026-11-23
- [LocalPosition with Nanite Skinned meshes](https://forums.unrealengine.com/t/material-localposition-node-does-not-work-correctly-with-nanite-skinned-meshes/2689274) — 5.7 수정 보고 / 접근일 2026-11-23
- [Previous position/velocity in material](https://forums.unrealengine.com/t/previous-position-velocity-in-material-no-bp/417981) — PreviousFrameSwitch/Output Velocity / 접근일 2026-11-23

## 커뮤니티 / 기타
- [r.Nanite.AllowTessellation (UE 5.4.4 CVar wiki)](https://indxzero.github.io/ue544cvarwiki/articles/r.nanite.allowtessellation) — 읽기 전용, highly experimental / 접근일 2026-11-23
- [World Bending Shaders Docs - performance](https://rohithateappple.github.io/World-Bending-Shaders-Docs/getting-started/performance) — Max WPO Displacement 크면 Nanite 성능 저하 / 접근일 2026-11-23
- [Wccftech: UE 5.8 Lumen Lite](https://wccftech.com/unreal-engine-5-8-lumen-lite-60-fps-switch-2/) — Mesh Terrains(Experimental), Lumen Lite 보도 / 접근일 2026-11-23
- [Blender Manual: Displace Modifier](https://docs.blender.org/manual/en/latest/modeling/modifiers/deform/displace.html) — Midlevel/Strength 공식, Direction / 접근일 2026-11-23
- [Blender API: DisplaceModifier](https://docs.blender.org/api/current/bpy.types.DisplaceModifier.html) — 기본값, texture_coords 옵션 / 접근일 2026-11-23


### Agent D — 참고 URL 목록 (04_StopMotion_Animation.md)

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


### Agent E 참고문헌 (05_Lighting_Performance.md)

> dev.epicgames.com 페이지는 Cloudflare 때문에 직접 열람하지 못했고, 웹 검색 결과의 원문 발췌로 확인했다. tomlooman.com은 본문을 직접 받아 읽었다.

## UE 5.8 릴리스 / 버전 상태
- [Unreal Engine 5.8 Release Notes (What's New)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes) — 5.8 릴리스 노트 존재, MegaLights "Production Ready", Substrate NPR/Toon Shading(Experimental) 발췌 확인 / 접근일 2026-11-23
- [Unreal Engine 5.8 Released (Epic Forums)](https://forums.unrealengine.com/t/unreal-engine-5-8-released/2729274) — 5.8 정식 출시 공지 / 접근일 2026-11-23
- [5.8.1 Hotfix Released (Epic Forums)](https://forums.unrealengine.com/t/5-8-1-hotfix-released/2738864) — 5.8.1 핫픽스 존재(260+ 수정) / 접근일 2026-11-23
- [Unreal Engine 5.8 is now available (Epic News)](https://www.unrealengine.com/en-US/news/unreal-engine-5-8-is-now-available) — Lumen Lite(Irradiance Field + Probe Occlusion), MegaLights 60fps 목표 / 접근일 2026-11-23
- [Unreal Engine 5.8 Performance Highlights — Tom Looman](https://tomlooman.com/unreal-engine-5-8-performance-highlights/) — 본문 직접 열람: Lumen Medium(Lite) Beta·2배 주장·sg 설정, MegaLights CVar(r.MegaLights.Supported 등), SSGI deprecated, Skinned Mesh WPO Disable Distance/Evaluate WPO/Disallow Nanite, VSM CVar, r.DOF.PreferLowerBitDepth, r.Material.StripUnusedDefaultTextures, Insights 신기능, Shader Complexity 반투명 버그 수정 / 접근일 2026-11-23
- [TheRedPixel — Lumen Medium 테스트 (X)](https://x.com/theredpix/status/2071658240367108607) — Lumen Medium 향상이 8~12%에 그쳤다는 단일 장면 반론 / 접근일 2026-11-23
- [Unreal Engine 5.7 Release Notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-7-release-notes) — Nanite Foliage and Skinning(Experimental: Assemblies/Skinning/Voxels) / 접근일 2026-11-23

## 조명
- [Rectangular Area Lights in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/rectangular-area-lights-in-unreal-engine) — Source Width/Height 기본 64, Barn Door Angle 0~88, Barn Door Length 20, Movable 시 폭/높이는 스페큘러 전용이라는 (UE4 시절로 보이는) 문구, 포워드 미지원 문구 / 접근일 2026-11-23
- [Point Lights in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/point-lights-in-unreal-engine) — Source Radius: 클수록 그림자가 부드럽고 스페큘러가 넓어짐 / 접근일 2026-11-23
- [Lighting Content Examples (UE 4.27)](https://docs.unrealengine.com/4.27/en-US/Resources/ContentExamples/Lighting) — Soft Source Radius = 하이라이트 블러(버전차) / 접근일 2026-11-23
- [What is Soft Source Radius supposed to do? (Forum)](https://forums.unrealengine.com/t/what-is-soft-source-radius-supposed-to-do/420598) — Soft Source Radius가 그림자에 영향 없다는 사용자 보고 / 접근일 2026-11-23
- [Contact Shadows in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/contact-shadows-in-unreal-engine) — Contact Shadow Length 기본 0, 1=화면 전체, World Space Units 옵션, 길이 증가 시 노이즈 / 접근일 2026-11-23
- [Virtual Shadow Maps in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-shadow-maps-in-unreal-engine) — SMRT가 Source Radius/Source Angle로 반그림자 생성, r.Shadow.Virtual.SMRT.RayCount* CVar / 접근일 2026-11-23
- [EShadowCacheInvalidationBehavior (API)](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EShadowCacheInvalidationBehavior) — Auto/Rigid(WPO 무효화 억제)/Static(+트랜스폼 무효화 억제) / 접근일 2026-11-23
- [UE-219540 (Issue Tracker)](https://issues.unrealengine.com/issue/UE-219540) — Static 설정이 WPO 시에도 동적 캐시에 그려지는 버그 / 접근일 2026-11-23
- [WPO causes shadow glitches with VSM caching (Forum)](https://forums.unrealengine.com/t/wpo-causes-shadow-glitches-when-rendering-with-vsm-using-caching-default/2707254) — Cached Page 뷰가 WPO 무효화를 표시하지 않는다는 보고 / 접근일 2026-11-23
- [MegaLights in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/megalights-in-unreal-engine) — Allow MegaLights, MegaLights Shadow Method(RT 기본/VSM), VSM 면적 그림자 근사 / 접근일 2026-11-23
- [MegaLights feedback thread (Forum)](https://forums.unrealengine.com/t/megalights-feedback-thread/2051575) — 큰 면광원 노이즈, RT 그림자 품질이 단순화된 RT 씬에 의존 / 접근일 2026-11-23
- [Lumen Technical Details](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine) — SW RT Distance Field 한계(얇은 형상), WPO 미지원, Lumen Card 기본 12개, 키트배싱 비용, 표면 캐시 미커버 시 검은 반사 / 접근일 2026-11-23
- [Lumen Performance Guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-performance-guide-for-unreal-engine) — Medium: Irradiance Final Gather(r.Lumen.FinalGatherMethod 0), Switch 2/중급 PC 60fps 타깃, Medium Reflections는 SSR 사용 / 접근일 2026-11-23
- [Lumen GI and Reflections](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-global-illumination-and-reflections-in-unreal-engine) — Lumen GI가 DFAO 대체, Lumen Reflections가 SSR 대체 / 접근일 2026-11-23
- [AO in Post Process Volume for UE5 and Lumen (Forum)](https://forums.unrealengine.com/t/ao-ambient-occlusion-in-post-process-volume-for-ue5-and-lumen/614838) — Short Range AO 끄기(r.Lumen.ScreenProbeGather.ShortRangeAO) 사용자 사례 / 접근일 2026-11-23

## 카메라 / 포스트 프로세스 / 미니어처 지각
- [Cinematic Depth of Field](https://dev.epicgames.com/documentation/en-us/unreal-engine/cinematic-depth-of-field-in-unreal-engine) — Diaphragm 시뮬레이션은 Epic/Cinematic 스케일러빌리티 전용, F-stop이 노출에 영향 없음 / 접근일 2026-11-23
- [Custom miniature-style DoF in UE with HLSL (DEV Community)](https://dev.to/taku25/unpacking-the-math-building-a-custom-miniature-style-dof-in-ue-with-hlsl-2118) — 부호 있는 CoC로 전/후 블러 구분하는 커스텀 틸트시프트(커뮤니티) / 접근일 2026-11-23
- [Color Grading and the Filmic Tonemapper](https://dev.epicgames.com/documentation/en-us/unreal-engine/color-grading-and-the-filmic-tonemapper-in-unreal-engine) — ACES 기반 Filmic Tonemapper, Color Grading 섹션 / 접근일 2026-11-23
- [Using Lookup Tables for Color Grading](https://dev.epicgames.com/documentation/unreal-engine/using-lookup-tables-for-color-grading-in-unreal-engine?lang=en-US) — LUT 256x16, 내장 Color Grading 툴 권장 / 접근일 2026-11-23
- [Held et al., Using Blur to Affect Perceived Distance and Size (ACM TOG 2010)](https://escholarship.org/content/qt3ts0x35k/qt3ts0x35k.pdf) — 넓은 조리개 블러가 미니어처처럼 보이게 함 / 접근일 2026-11-23
- [Meese et al., Blurring the boundary between models and reality (PLoS ONE 2023)](https://research.aston.ac.uk/files/105169329/pone.0285423.pdf) — 블러 그래디언트 방향이 스케일 판단에 중요 / 접근일 2026-11-23

## 스톱모션 촬영 레퍼런스
- [ASC — Wallace & Gromit: Vengeance Most Fowl](https://theasc.com/articles/wallace-gromit-vengeance-most-fowl) — 실물 미니어처 세트, 하늘 일부만 그린스크린 / 접근일 2026-11-23
- [British Cinematographer — Dave Alex Riddett BSC](https://britishcinematographer.co.uk/dave-alex-riddett-bsc-wallace-gromit-vengeance-most-fowl/) — Aardman 촬영감독의 수공예 룩 접근 / 접근일 2026-11-23
- [ASC Oct 2005 — Curse of the Were-Rabbit](https://theasc.com/magazine/oct05/curse/page1.html) — 조명 변화를 Strand 조명 데스크에 프로그래밍해 프레임별로 트리거 / 접근일 2026-11-23
- [ASC — Isle of Dogs](https://theasc.com/articles/animal-kingdom-isle-of-dogs) — 미니어처 조명 전문가의 축소 조명기구 제작 / 접근일 2026-11-23

## 프로시저럴 노이즈 / 머티리얼 비용
- [UMaterialExpressionNoise (API)](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionNoise) — Levels 증가 시 비용 증가 / 접근일 2026-11-23
- [Getting the Most Out of Noise in UE4 (Epic Tech Blog, 2016)](https://www.unrealengine.com/en-US/tech-blog/getting-the-most-out-of-noise-in-ue4) — 고품질 Voronoi 베이크 권고, 약 3800 instructions, Render Target 베이크 방식(UE4) / 접근일 2026-11-23
- [Noise node vs Imported Noise Texture (Forum)](https://forums.unrealengine.com/t/help-me-understand-noise-node-vs-imported-noise-texture/1591350) — Perlin 77 instructions/level 인용(출처 불명) / 접근일 2026-11-23
- [UE-13074 (Issue Tracker)](https://issues.unrealengine.com/issue/UE-13074) — Noise 출력이 Min/Max 범위를 벗어나는 이슈 / 접근일 2026-11-23

## 프로파일링 / 메모리
- [Stat Commands in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/stat-commands-in-unreal-engine) — stat unit/stat gpu 등 / 접근일 2026-11-23
- [GPU Profiling (UE 4.27)](https://docs.unrealengine.com/4.27/TestingAndOptimization/PerformanceAndProfiling/GPU) — ProfileGPU, r.ProfileGPU.ShowUI, [unaccounted](버전차) / 접근일 2026-11-23
- [Timing Insights](https://dev.epicgames.com/documentation/en-us/unreal-engine/timing-insights-in-unreal-engine) — Unreal Insights CPU/GPU 트랙, -trace=default,gpu / 접근일 2026-11-23
- [Tutorial: New GPU Profiler and RHI Submission Pipeline (Forum)](https://forums.unrealengine.com/t/tutorial-new-gpu-profiler-and-rhi-submission-pipeline/2683365) — 5.6 신규 GPU Insights / 접근일 2026-11-23
- [Using RenderDoc with Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-renderdoc-with-unreal-engine) — 내장 플러그인, 기본 활성 / 접근일 2026-11-23
- [Using PIX on Windows with Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-pix-on-windows-with-unreal-engine) — 5.5부터 -AttachPix / 접근일 2026-11-23
- [Viewport Modes in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/viewport-modes-in-unreal-engine) — Shader Complexity(Alt+8), instruction 수 시각화 / 접근일 2026-11-23
- [View Modes (UE 4.27)](https://docs.unrealengine.com/4.27/BuildingWorlds/LevelEditor/Viewports/ViewModes) — Shader Complexity는 instruction 수만 반영(버전차) / 접근일 2026-11-23
- [EViewModeIndex (API)](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EViewModeIndex) — VMI_ShaderComplexityWithQuadOverdraw 존재 / 접근일 2026-11-23
- [Debugging Shadows in Unreal Engine](https://dev.epicgames.com/documentation/unreal-engine/debugging-shadows-in-unreal-engine) — 시각화 모드 자체에 GPU 비용 / 접근일 2026-11-23
- [Nanite Overdraw / VSM Cached Pages visualization (Forum)](https://forums.unrealengine.com/t/visualization-modes-for-nanite-overdraw-and-vsm-cached-pages-not-working/2577475) — Nanite Overdraw vs VSM Nanite Overdraw 구분(커뮤니티) / 접근일 2026-11-23
- [Texture Streaming Metrics](https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-streaming-metrics-in-unreal-engine) — STAT STREAMING, Texture/Streaming/Wanted 풀 / 접근일 2026-11-23

## LOD / Nanite
- [Nanite Virtualized Geometry](https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-virtualized-geometry-in-unreal-engine) — Nanite Skeletal Mesh: 기하 LOD 없음, 애니메이션 LOD 사용, VSM 그림자 / 접근일 2026-11-23
- [Status of Skinned Meshes and Nanite Support (Forum)](https://forums.unrealengine.com/t/status-of-skinned-meshes-and-metahuman-and-nanite-support/2835575) — 5.5+ 스켈레탈 메시 Nanite 활성화 가능, 5.8에서 본 제거 LOD 동작 보고 / 접근일 2026-11-23


### Agent F 참고 URL

- [Blender Clay Stop Motion Shader Tutorial (SouthernShotty, YouTube)](https://www.youtube.com/watch?v=wTu3Xssw67Q) — 제목, 설명란(Blender 2.8 명시, Patreon/Clay Doh/cgbookcase 링크), 챕터 9개, 공개일 2019-10-24, 길이, 조회수 직접 파싱. 자막 본문은 다운로드 실패 / 접근일 2026-11-23
- [cgbookcase — Fingerprints 01](https://www.cgbookcase.com/textures/fingerprints-01) — 영상 설명란의 무료 지문 텍스처, 1K/2K/3K 타일링 텍스처 확인. 라이선스 문구는 미확인 / 접근일 2026-11-23
- [Clay Doh — Tools & Shaders (Superhive/Blender Market)](https://blendermarket.com/products/claydoh) — Principled BSDF 기반, UV 불필요, fingerprints/cracks/stop-motion 기능 설명 확인 / 접근일 2026-11-23
- [Blender 4.0 Release Notes: Shading & Texturing](https://wiki.blender.org/release_notes/4.0/shading/) — Noise Texture에 Normalize·Lacunarity 추가, "fractal Perlin noise" 설명. Principled BSDF 개편 확인 / 접근일 2026-11-23
- [Blender 4.1 Release Notes: Nodes & Physics](https://developer.blender.org/docs/release_notes/4.1/nodes_physics/) — Musgrave Texture가 확장된 Noise Texture로 대체됨 확인 / 접근일 2026-11-23
- [Blender Manual — Noise Texture Node (latest)](https://docs.blender.org/manual/en/latest/render/shader_nodes/textures/noise.html) — Detail/Roughness/Lacunarity/Normalize, fBM 등 fractal 타입 확인 / 접근일 2026-11-23
- [Blender Manual 4.2 — Legacy Textures Introduction](https://docs.blender.org/manual/en/4.2/render/materials/legacy_textures/introduction.html) — Noise Basis 중 Improved Perlin / Original Perlin 존재 (검색 스니펫) / 접근일 2026-11-23
- [Blender Manual — Clouds (legacy texture)](https://docs.blender.org/manual/en/latest/render/materials/legacy_textures/types/clouds.html) — Clouds=Perlin noise, Noise Basis 설정 확인 / 접근일 2026-11-23
- [Blender Manual 4.2 — Bump Node](https://docs.blender.org/manual/en/4.2/render/shader_nodes/vector/bump.html) — Strength/Distance/Height/Normal, Invert("displace into the surface") 확인 / 접근일 2026-11-23
- [Blender Manual 4.5 — Bump Node](https://docs.blender.org/manual/en/4.5/render/shader_nodes/vector/bump.html) — Filter Width 입력 추가 (검색 스니펫) / 접근일 2026-11-23
- [Blender Manual — Displace Modifier](https://docs.blender.org/manual/en/latest/modeling/modifiers/deform/displace.html) — Texture/Midlevel/Strength/Vertex Group 정의 확인 / 접근일 2026-11-23
- [Blender Manual — F-Curve Modifiers](https://docs.blender.org/manual/en/latest/editors/graph_editor/fcurves/modifiers.html) — Stepped Interpolation 모디파이어(Step Size/Offset/Start/End) 정의 확인 / 접근일 2026-11-23
- [Blender Python API — FModifierStepped](https://docs.blender.org/api/4.0/bpy.types.FModifierStepped.html) — frame_step 등 속성 (검색 스니펫) / 접근일 2026-11-23
- [UE 5.8 Release Notes](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes) — 정식 출시, MegaLights Production Ready, Lumen Lite, Substrate Toon Shading(Experimental) (Cloudflare 때문에 직접 열람 불가, 검색 인덱스 발췌로 확인) / 접근일 2026-11-23
- [Unreal Engine 5.8 is now available (Epic news)](https://www.unrealengine.com/en-US/news/unreal-engine-5-8-is-now-available) — 5.8 출시 공지 (검색 스니펫) / 접근일 2026-11-23
- [CG Channel — 5 key features in UE 5.8](https://www.cgchannel.com/2026/06/see-5-key-features-for-cg-artists-in-unreal-engine-5-8/) — 5.8 출시 시점(2026-06) 보도 (검색 스니펫) / 접근일 2026-11-23
- [UE Docs — Bump Mapping without Tangent Space](https://dev.epicgames.com/documentation/en-us/unreal-engine/bump-mapping-without-tangent-space-in-unreal-engine) — PerturbNormalHQ 3샘플, Tangent Space Normal=false 요구, PreparePerturbNormalHQ (검색 인덱스 발췌) / 접근일 2026-11-23
- [UE Docs — Using Bump Offset](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-bump-offset-in-unreal-engine) — BumpOffset=parallax, height 필요 (검색 스니펫) / 접근일 2026-11-23
- [Blender devtalk — Rewriting node bump in unreal material graph](https://devtalk.blender.org/t/rewriting-node-bump-in-unreal-material-graph/25680) — NormalFromHeightmap은 Texture2D 전용, PerturbNormalLQ는 엔진 콘텐츠 표시 필요 (커뮤니티, 검색 스니펫) / 접근일 2026-11-23
- [UE 4.26 Python API — NoiseFunction](https://docs.unrealengine.com/4.26/en-US/PythonAPI/class/NoiseFunction.html) — Noise 함수별 instruction 수 (버전차 4.26) / 접근일 2026-11-23
- [UE API — ENoiseFunction](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/ENoiseFunction) — Noise 함수 열거형 (검색 스니펫) / 접근일 2026-11-23
- [UE 4.27 API — ENoiseFunction](https://docs.unrealengine.com/4.27/API/Runtime/Engine/Materials/ENoiseFunction/index.html) — Gradient 3D가 예전 "Perlin" 라벨이었다는 언급 (검색 스니펫, 버전차) / 접근일 2026-11-23
- [Epic Tech Blog — Getting the most out of noise in UE4](https://www.unrealengine.com/en-US/tech-blog/getting-the-most-out-of-noise-in-ue4) — Fast Gradient 3D Texture가 가장 빠름, 반복 패턴 문제 (검색 스니펫) / 접근일 2026-11-23
- [UE Forum — Material Noise node produces values out of range](https://forums.unrealengine.com/t/material-noise-node-produces-values-out-of-range/312994) — Levels>1일 때 OutputMax 초과 보고 (커뮤니티) / 접근일 2026-11-23
- [UE Docs — Creating Animation Keyframes](https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-animation-keyframes-in-unreal-engine) — Cubic(Auto)/Linear/Constant 보간, 단축키 1~5 (검색 인덱스 발췌) / 접근일 2026-11-23
- [UE API — EAnimInterpolationType](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EAnimInterpolationType) — Linear/Step (검색 인덱스 발췌) / 접근일 2026-11-23
- [UE Forum — Set Animation Interpolation Type for a Stepped Animation Look](https://forums.unrealengine.com/t/set-animation-interpolation-type-for-a-stepped-animation-look/156453) — Step 설정 위치, URO 켜면 Step이 깨진다는 보고 (커뮤니티) / 접근일 2026-11-23
- [UE Forum — Nanite Displacement bugged in UE 5.8](https://forums.unrealengine.com/t/nanite-displacement-bugged-in-exact-same-landscape-in-ue-5-8-but-not-in-ue-5-7/2739815) — 5.8 Landscape Nanite displacement 회귀 보고 (커뮤니티, 검색 스니펫) / 접근일 2026-11-23
- [Post Magazine — Animation: Wallace & Gromit – Vengeance Most Fowl](https://www.postmagazine.com/Publications/Post-Magazine/2024/November-December-2024/Animation-I-Wallace-Gromit-Vengeance-Most-Fowl-I.aspx) — Will Becher 인터뷰: on twos, 초당 12동작, 카메라 24, "one-and-a-half" 보정, 주 4.2초 직접 확인 / 접근일 2026-11-23
- [KCL — In the age of AI, Wallace and Gromit's claymation style…](https://www.kcl.ac.uk/news/comment-in-the-age-of-ai-wallace-and-gromits-claymation-style-remains-a-festive-favourite) — 지문이 "accidentally pressed"라는 서술, Newplast 2023년 3월 폐업 직접 확인 / 접근일 2026-11-23
- [Science and Media Museum — Surprising stories about Aardman](https://blog.scienceandmediamuseum.org.uk/surprising-stories-about-aardman-animations/) — Lewis Newplast 사용, 지문 의도적 유지 (검색 스니펫만, 본문 접근 실패) / 접근일 2026-11-23
- [British Cinematographer — Dave Alex Riddett BSC / Vengeance Most Fowl](https://britishcinematographer.co.uk/?p=118873) — Gromit 일부 실리콘 제작 (검색 스니펫만, 본문 접근 실패) / 접근일 2026-11-23
- [Christian Science Monitor (1998) — 2-D vs. 3-D Animation](https://csmonitor.com/1998/0512/051298.home.home.2.html) — 클레이 인형 초당 12회(2프레임마다) 이동 (검색 스니펫) / 접근일 2026-11-23
- [Skwigly — Aardman Week Features](https://skwigly.co.uk/aardman-week-features) — Wallace & Gromit 애니메이션이 대부분 on twos (검색 스니펫) / 접근일 2026-11-23

## 교차검증(2026-11-23) 추가 URL
- [UE Python API — CurveEditorBakeFilter](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/CurveEditorBakeFilter) — bake_interval(FrameNumber), bake_interval_in_seconds 대체값 (검색 인덱스) / 접근일 2026-11-23
- [UE 4.26 API — UCurveEditorBakeFilter](https://docs.unrealengine.com/4.26/API/Editor/CurveEditor/Filters/UCurveEditorBakeFilter/index.html) — BakeInterval, bUseSnapRateForInterval (버전차 4.26, 검색 스니펫) / 접근일 2026-11-23
- [UE Docs — Animation Curve Editor](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-curve-editor-in-unreal-engine) — Filter Tool(Bake/Simplify) (검색 인덱스) / 접근일 2026-11-23
- [UE Forum — Curve Editor Filters - Bake](https://forums.unrealengine.com/t/curve-editor-filters-bake/2627713) — Bake Interval 동작 이상 보고 (커뮤니티) / 접근일 2026-11-23
- [UE API — EShadowCacheInvalidationBehavior](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EShadowCacheInvalidationBehavior) — Auto/Rigid/Static, WPO 기반 VSM 캐시 무효화 (검색 인덱스) / 접근일 2026-11-23
- [UE Forum — VSM Cached Page mode in 5.8](https://forums.unrealengine.com/t/vsm-cached-page-mode-in-5-8/2843727) — 5.8 VSM 캐시 논의 (리뷰 제시, 검색 결과 목록에서만 확인) / 접근일 2026-11-23
- [UE Docs — Ray Tracing Performance Guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/ray-tracing-performance-guide-in-unreal-engine) — HWRT 기본 WPO 무시, Evaluate World Position Offset opt-in, BLAS 재빌드 비용 (검색 인덱스) / 접근일 2026-11-23
- [UE Docs — Texturing Material Functions](https://dev.epicgames.com/documentation/en-us/unreal-engine/texturing-material-functions-in-unreal-engine) — WorldAlignedTexture 입력(TextureObject 등)·출력(XY/Z/XYZ Texture) (검색 인덱스, zh/ja/ko 발췌) / 접근일 2026-11-23
- [UE Python API — NoiseFunction](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/NoiseFunction) — "Formerly labeled as Perlin noise" 항목 귀속 재확인 (검색 스니펫) / 접근일 2026-11-23
- [UE Docs — Engine Tick vs Sequencer FPS (Setting your display rate)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-your-display-rate) — Display Rate/Tick Resolution, 오프라인 출력에 Display Rate 사용 (검색 인덱스) / 접근일 2026-11-23
- [UE Docs — Cinematic Rendering Image Quality Settings](https://dev.epicgames.com/documentation/en-us/unreal-engine/cinematic-rendering-image-quality-settings-in-unreal-engine) — MRQ Use Custom Frame Rate / Output Frame Rate (검색 인덱스) / 접근일 2026-11-23
- [UE Forum — MRQ stops writing frames after first shot when changing Sequencer FPS](https://forums.unrealengine.com/t/movie-render-queue-stops-writing-frames-after-first-shot-when-changing-sequencer-fps-ue-5-7/2677837) — 5.7~5.8 비30fps MRQ 버그 보고 (커뮤니티) / 접근일 2026-11-23
- [UE Docs — Procedurals Material Functions](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedurals-material-functions-in-unreal-engine) — NormalFromHeightmap 수록 (리뷰 제시, 직접 미재확인) / 접근일 2026-11-23
- [UE Python API — ShadowCacheInvalidationBehavior](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/ShadowCacheInvalidationBehavior) — Auto 모드가 WPO 머티리얼·트랜스폼 변경으로 무효화, Rigid/Static 억제 (X-01, 검색 인덱스) / 접근일 2026-11-23
- [UE Forum — WPO causes shadow glitches when rendering with VSM using caching](https://forums.unrealengine.com/t/wpo-causes-shadow-glitches-when-rendering-with-vsm-using-caching-default/2707254) — Max WPO Displacement는 캐시 무효화와 무관하다는 답변 (X-01, 커뮤니티) / 접근일 2026-11-23
- [UE Forum — How can I convert height to normal in material?](https://forums.unrealengine.com/t/how-can-i-convert-height-to-normal-in-material/52075) — NormalFromHeightmap은 Texture2D만 받음, 스칼라에는 PerturbNormalHQ (X-04, 커뮤니티) / 접근일 2026-11-23


## 3. Codex 교차검증에서 인용한 URL (`_brief/REVIEW_codex.md`)

각 URL의 용도는 리뷰 파일의 해당 항목(01-xx, 02-xx … X-xx)에 적혀 있다.

- https://blog.selfshadow.com/publications/blending-in-detail/
- https://dev.epicgames.com/community/learning/tutorials/7Ox6/unreal-engine-new-gpu-profiler-and-rhi-submission-pipeline
- https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-budget-allocator-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/bump-mapping-without-tangent-space-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/from-material-expression?application_version=4.27
- https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/movie-render-queue
- https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-technical-details
- https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-substrate-materials-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedurals-material-functions-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-with-substrate-gbuffer-formats
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/AnimNode_SequenceEvaluator?application_version=5.1
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MaterialExpressionSubstrateSlabBSDF
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/TextureCompressionSettings
- https://dev.epicgames.com/documentation/en-us/unreal-engine/sequencer-toolbar-reference
- https://dev.epicgames.com/documentation/en-us/unreal-engine/temporal-super-resolution-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/texturing-material-functions-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-command-line-arguments-reference?lang=en-US
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-parameter-collections-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-renderdoc-with-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/utility-expressions?application_version=4.27
- https://dev.epicgames.com/documentation/en-us/unreal-engine/vector-material-expressions-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/vector-operation-material-expressions-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-shadow-maps-in-unreal-engine
- https://dev.epicgames.com/documentation/fr-fr/unreal-engine/unreal-engine-5-7-release-notes
- https://dev.epicgames.com/documentation/ko-kr/unreal-engine/from-material-expression-shading-model-in-unreal-engine
- https://dev.epicgames.com/documentation/ko-kr/unreal-engine/slay-sample-project-for-unreal-engine
- https://dev.epicgames.com/documentation/ko-kr/unreal-engine/subsurface-profile-shading-model-in-unreal-engine
- https://dev.epicgames.com/documentation/unreal-engine/API/Editor/CurveEditor/UCurveEditorBakeFilter?application_version=5.8
- https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EAnimInterpolationType?lang=en-US
- https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EMaterialSubSurfaceType?application_version=5.8
- https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FAnimUpdateRateParameters
- https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FAnimUpdateRateParameters?lang=en-US
- https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FEmitter/VertexInterpolator?lang=en-US
- https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionPreSkinnedNor-?application_version=5.8
- https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionSubstrateShad-
- https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionSubstrateSlab-?application_version=5.8
- https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionSubstrateToon-?application_version=5.8
- https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionSubstrateTran-?lang=en-US
- https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UPrimitiveComponent/SetCustomPrimitiveDataFloat
- https://dev.epicgames.com/documentation/unreal-engine/BlueprintAPI/Rendering/DrawMaterialtoRenderTarget
- https://dev.epicgames.com/documentation/unreal-engine/animation-curve-editor-in-unreal-engine?lang=en-US
- https://dev.epicgames.com/documentation/unreal-engine/geometry-scripting-users-guide-in-unreal-engine
- https://dev.epicgames.com/documentation/unreal-engine/instanced-materials-in-unreal-engine
- https://dev.epicgames.com/documentation/unreal-engine/lumen-global-illumination-and-reflections-in-unreal-engine?lang=en-US
- https://dev.epicgames.com/documentation/unreal-engine/lumen-performance-guide-for-unreal-engine
- https://dev.epicgames.com/documentation/unreal-engine/megalights-in-unreal-engine?lang=en-US
- https://dev.epicgames.com/documentation/unreal-engine/mesh-distance-fields-in-unreal-engine?lang=en-US
- https://dev.epicgames.com/documentation/unreal-engine/texturing-material-functions-in-unreal-engine
- https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-console-variables-reference
- https://dev.epicgames.com/documentation/unreal-engine/unreal-insights-reference-in-unreal-engine-5?lang=en-US
- https://dev.epicgames.com/documentation/unreal-engine/utility-material-expressions-in-unreal-engine?lang=pt-BR
- https://dev.epicgames.com/documentation/unreal-engine/working-with-naniteenabled-content
- https://developer.blender.org/docs/release_notes/4.0/shading/
- https://developer.blender.org/docs/release_notes/4.1/rendering/
- https://docs.blender.org/manual/fr/2.80/render/materials/legacy_textures/introduction.html
- https://forums.unrealengine.com/t/4-14-released/78333
- https://forums.unrealengine.com/t/animationbudgetallocator-doesnt-utilize-interpolation-on-registered-components-and-it-feels-like-framerate-drop-what-is-a-proper-way-to-address-it/2663219
- https://forums.unrealengine.com/t/how-to-inverted-normal-heights/2678313
- https://forums.unrealengine.com/t/is-blendanglecorrectednormals-the-correct-way-to-combine-two-normals/115323
- https://forums.unrealengine.com/t/is-it-possible-to-disable-camera-motion-blur-but-leave-object-motion-blur-intact/530067
- https://forums.unrealengine.com/t/is-there-a-way-to-add-local-position-offset-in-material/2652029
- https://forums.unrealengine.com/t/making-bones-teleport-in-an-exporter-skeletal-animation/2543609
- https://forums.unrealengine.com/t/prepareperturbnormalhq-usage/21980
- https://forums.unrealengine.com/t/sequencer-lock-to-display-rate/2713942
- https://forums.unrealengine.com/t/sss-controls-do-nothing-in-basic-substrate-bsdf/2838173
- https://forums.unrealengine.com/t/status-of-skinned-meshes-and-metahuman-and-nanite-support/2835575
- https://forums.unrealengine.com/t/substrate-second-roughness-leads-to-no-visual-change-when-using-the-blendable-gbuffer-format/2719356
- https://forums.unrealengine.com/t/unreal-engine-5-8-released/2729274
- https://forums.unrealengine.com/t/vsm-cached-page-mode-in-5-8/2843727
- https://forums.unrealengine.com/t/world-position-offset-and-mesh-collision/123726
- https://huehd.com/ufaqs/newplast/
- https://issues.unrealengine.com/issue/UE-42117
- https://patents.google.com/patent/US11274193B2/en
- https://postmagazine.com/publications/2024/november-december-2024/animation-wallace-gromit-vengeance-most-fowl/
- https://tomlooman.com/unreal-engine-5-8-performance-highlights/
- https://www.cs.cornell.edu/courses/cs667/2005sp/readings/jensen01.pdf
- https://www.unrealengine.com/en-US/tech-blog/getting-the-most-out-of-noise-in-ue4
- https://www.unrealengine.com/news/highlights-from-the-unreal-fest-stockholm-opening-session
- https://x.com/theredpix/status/2071658240367108607
