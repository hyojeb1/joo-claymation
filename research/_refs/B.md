# Agent B 참고 URL — Fingerprint & Surface Detail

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
