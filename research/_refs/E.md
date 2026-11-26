# Agent E 참고문헌 (05_Lighting_Performance.md)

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
