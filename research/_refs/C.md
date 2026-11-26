# Agent C 참고 URL (Geometry Deformation)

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
