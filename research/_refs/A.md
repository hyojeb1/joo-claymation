# Agent A 참고 URL (01_Clay_PBR.md)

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
