# 05. Lighting, Art Direction & Performance — UE 5.8 클레이메이션 렌더링 조사 (Agent E)

> 작성: Agent E / 접근일 2026-11-23 / Research Only
>
> **검증 방법 주의:** `dev.epicgames.com` 문서는 Cloudflare 챌린지 때문에 curl로 본문을 직접 받을 수 없었다(검증 실패 섹션 참고). 그래서 Epic 공식 문서는 **웹 검색 엔진이 반환한 해당 페이지 원문 발췌**로 확인했다. 아래 `[확인: URL]` 태그는 "해당 URL의 원문 문장을 발췌로 확인했다"는 뜻이며, 페이지 전체를 열람했다는 뜻은 아니다. Tom Looman의 5.8 정리 글(릴리스 노트 인용 포함)은 본문을 직접 받아 읽었다.
>
> 태그: `[확인: URL]` 확인 / `[버전차: 5.x 문서]` 다른 버전 문서 기준 / `[추정]` / `[미확인]`

---

## 0. 요약

1. **UE 5.8은 정식 출시되었다** (2026-06 출시, 5.8.1 핫픽스 존재) `[확인: https://forums.unrealengine.com/t/unreal-engine-5-8-released/2729274]`. 5.8에서 **MegaLights가 Production Ready**가 되었고, **Lumen에 Medium 품질 모드(보도명 "Lumen Lite", Beta)**가 추가되었다. 또한 **Substrate Toon/NPR Shading(Experimental)**이 들어왔다 `[확인: https://tomlooman.com/unreal-engine-5-8-performance-highlights/]`.
2. **미니어처 촬영장 조명 재현**에는 큰 면광원(Rect Light 소프트박스, 큰 `Source Radius`)과 강한 키/필 대비, 짧은 그림자 거리의 Contact Shadow, 얕은 피사계 심도(DoF)를 조합한다. 이 조합이 실제 스톱모션 촬영 문법에 가장 가깝다.
3. **지문·요철이 가장 잘 드러나는 조건**은 표면에 대해 **낮은 각도로 비스듬히 들어오는(grazing) 키 라이트**와 **중간 크기의 광원**이다. 광원이 너무 크면 디테일 노멀의 음영이 뭉개지고, 너무 작으면 하드한 CG 느낌이 난다 `[추정]`. 스페큘러 하이라이트를 Roughness 변화가 쪼개도록 하는 것이 핵심이다.
4. **배경 전체를 클레이로 만들 때 생기는 문제**: 지문 텍셀 밀도의 스케일 불일치, 원경에서 생기는 노멀 앨리어싱/반짝임, 반복 패턴, 머티리얼 비용 누적이 있다. 프로시저럴 Noise를 쓰거나 WPO로 변형하면 Lumen·VSM 캐시와 충돌할 수 있다.
5. **프로시저럴 Noise vs 베이크**: Epic은 Noise `Levels`가 늘수록 비용이 증가한다고 명시한다. 고품질 Voronoi는 "가장 비싸므로 성능 제약 환경에서는 텍스처로 베이크하라"고 권고한다 `[확인: https://www.unrealengine.com/en-US/tech-blog/getting-the-most-out-of-noise-in-ue4]`(UE4 시기 글). 배경은 베이크, 캐릭터 미세 변화(boiling)만 저비용 프로시저럴로 쓰기를 권장한다.
6. **LOD 전략**: 정적 자연환경·유적은 Nanite(5.7부터 Nanite Foliage 실험 기능)와 HLOD를 쓰고, 동물 캐릭터는 전통 Skeletal LOD와 재질 LOD(원거리에서 디테일 노멀 제거)를 우선한다. Nanite Skinned Mesh는 5.5+에서 활성화할 수 있지만 production-ready라는 공식 표기는 찾지 못했다 `[미확인]`.
7. **프로파일링**은 `stat unit`/`stat gpu` → `ProfileGPU` → Unreal Insights(5.6+ 신규 GPU 프로파일러) → RenderDoc/PIX 순으로 깊이를 높인다. 뷰모드(Shader Complexity, Quad Overdraw, Nanite/VSM 시각화)는 원인 추적용이며 절대 비용 측정용이 아니다.

---

## 1. UE 5.8 상태 확인 (조명 관련)

| 항목 | 5.8 상태 | 근거 |
|---|---|---|
| UE 5.8 출시 | 정식 출시, 5.8.1 핫픽스(260+ 수정) | `[확인: https://forums.unrealengine.com/t/unreal-engine-5-8-released/2729274]`, `[확인: https://forums.unrealengine.com/t/5-8-1-hotfix-released/2738864]` |
| MegaLights | **Production Ready**. 콘솔 60fps 목표, 노이즈 감소 | `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes]` (검색 발췌: "now entering Production Ready status"), `[확인: https://tomlooman.com/unreal-engine-5-8-performance-highlights/]` |
| MegaLights 신규 CVar | `r.MegaLights.Supported`(미사용 프로젝트의 셰이더 컴파일 제거), `r.MegaLights.ScreenTraces.Quality`, `r.MegaLights.LightAttenuationFalloff` | `[확인: https://tomlooman.com/unreal-engine-5-8-performance-highlights/]` (릴리스 노트 인용) |
| Lumen Medium(=Lumen Lite) | **Beta**. Irradiance Field + Probe Occlusion 기반. "Lumen High 대비 2배 빠름"(Epic 주장). `sg.GlobalIlluminationQuality 1` + `sg.ReflectionQuality 1` | `[확인: https://tomlooman.com/unreal-engine-5-8-performance-highlights/]`, `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-performance-guide-for-unreal-engine]` |
| Lumen Medium의 반사 | Medium Reflections에서는 Lumen Reflections가 꺼지고 매끄러운 표면에만 SSR 사용 | `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-performance-guide-for-unreal-engine]` |
| SSGI | 5.8에서 Deprecated (Lumen GI로 대체) | `[확인: https://tomlooman.com/unreal-engine-5-8-performance-highlights/]` |
| Substrate NPR/Toon Shading | Experimental. Substrate Toon BSDF + Toon Profile 에셋. 포워드 렌더링 미지원(보도) | `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes]` (검색 발췌), 포워드 미지원은 `[미확인]`(3자 보도) |
| 스킨드 메시 WPO 옵션 | 5.8에서 Skinned Mesh에 `World Position Offset Disable Distance`, `Evaluate World Position Offset`, `Disallow Nanite` 추가 | `[확인: https://tomlooman.com/unreal-engine-5-8-performance-highlights/]` |
| VSM | `r.Shadow.Virtual.Nanite.AllowTessellationDirectional/Local`, `r.Shadow.Virtual.DeferredInvalidationBudget` 추가, "Prefiltered Distant"(실험) | `[확인: https://tomlooman.com/unreal-engine-5-8-performance-highlights/]` |
| DoF | `r.DOF.PreferLowerBitDepth` 추가(대역폭 제약 플랫폼용) | `[확인: https://tomlooman.com/unreal-engine-5-8-performance-highlights/]` |
| 머티리얼 기본 텍스처 | 사용하지 않는 기본 텍스처를 런타임에 로드하지 않음(`r.Material.StripUnusedDefaultTextures`) | `[확인: https://tomlooman.com/unreal-engine-5-8-performance-highlights/]` |

**Lumen Lite 성능 주의:** "Lumen High 대비 2배 빠름"은 Epic의 주장이며, 비교 지표(Lumen 패스 시간인지, 전체 프레임 시간인지)와 측정 조건은 공개되지 않았다. 우리 장면에서 **Lumen 패스 시간**과 **전체 프레임 시간**을 따로 측정하기 전까지는 `[추정]`으로 취급한다(§5 T2). (초판에 인용했던 X 게시물의 "8~12%" 수치는 지표·하드웨어·조건이 불명확하고 교차검증에서 원문 접근(403)도 실패해 본문 근거에서 제외했다. §6 참고)

---

## 2. 질문별 답변

### Q1. 미니어처 촬영장 조명 재현

**실제 스톱모션 촬영장 조명의 특징 (출처 기반)**
- Aardman의 Curse of the Were-Rabbit에서는 카메라 이동과 조명 변화를 Strand 조명 데스크에 프로그래밍했다. 애니메이터가 프레임마다 이를 트리거했다 `[확인: https://theasc.com/magazine/oct05/curse/page1.html]`. 즉 조명은 정적이지 않고 **프레임 단위로 통제되는 연출 요소**다.
- 장기 촬영감독 Dave Alex Riddett(The Wrong Trousers부터 참여)는 수공예 룩 유지를 강조한다. Vengeance Most Fowl에서도 실물 미니어처 세트를 쓰고 하늘 일부만 그린스크린으로 처리했다 `[확인: https://theasc.com/articles/wallace-gromit-vengeance-most-fowl]`, `[확인: https://britishcinematographer.co.uk/dave-alex-riddett-bsc-wallace-gromit-vengeance-most-fowl/]`.
- Isle of Dogs(Wes Anderson 감독, 촬영 Tristan Oliver — Aardman 작품 아님)에서는 미니어처 조명 전문가가 축소 조명기구를 별도로 제작했다 `[확인: https://theasc.com/articles/animal-kingdom-isle-of-dogs]`.
- 시각적 결론 `[추정]`: 세트가 작으면 광원이 피사체 크기에 비해 **상대적으로 크다**. 그래서 그림자가 부드럽고 반그림자가 넓으며, 키/필 대비는 연극적으로 강하다. 빛이 인물·소품에 가깝게 놓여 감쇠(falloff)가 짧고 눈에 띈다.

**UE 5.8 대응 구성**

| 촬영장 요소 | UE 기능 | 설정 포인트 | 근거 |
|---|---|---|---|
| 소프트박스/디퓨저 키 | **Rect Light** | `Source Width`/`Source Height`(기본 64, 최소 1), `Barn Door Angle`(0~88°, 88은 효과 없음), `Barn Door Length`(기본 20) | `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/rectangular-area-lights-in-unreal-engine]` |
| 텅스텐 전구/소형 램프 | Point/Spot Light | `Source Radius`를 키우면 그림자가 부드러워지고 스페큘러가 넓어짐. `Soft Source Radius`는 하이라이트 블러용이며 그림자 효과는 문서상 불명확 | `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/point-lights-in-unreal-engine]`, `[버전차: 4.26 Content Examples]` |
| 창밖 해/달 | Directional Light | `Source Angle`이 VSM SMRT 반그림자 폭을 결정 | `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-shadow-maps-in-unreal-engine]` |
| 반사판(바운스 카드) | Lumen GI + 저강도 Rect Light(그림자 끔) | 바운스는 Lumen에 맡기고 부족한 부분만 비그림자 필 라이트로 보충 | `[추정]` |
| 작은 접촉 그림자 | Contact Shadows | 라이트의 `Contact Shadow Length`(기본 0=꺼짐, 1=화면 전체 길이), `Contact Shadow Length In World Space Units` | `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/contact-shadows-in-unreal-engine]` |
| 다수의 연출용 소형 조명(유적 횃불 등) | **MegaLights** | 라이트별 `Allow MegaLights`, `MegaLights Shadow Method`(Ray Tracing 기본 / VSM) | `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/megalights-in-unreal-engine]` |
| 얕은 심도의 미니어처 렌즈 | Cinematic DoF (CineCamera `Aperture`, `Focus Distance`, 조리개 날 수) | Diaphragm 시뮬레이션은 Epic/Cinematic 스케일러빌리티에서만 지원 | `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/cinematic-depth-of-field-in-unreal-engine]` |
| 필름 룩 | Post Process `Color Grading` / `Film`(Filmic Tonemapper, ACES 기반) / LUT(256x16) | Epic은 LUT보다 내장 Color Grading 툴을 권장 | `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/color-grading-and-the-filmic-tonemapper-in-unreal-engine]`, `[확인: https://dev.epicgames.com/documentation/unreal-engine/using-lookup-tables-for-color-grading-in-unreal-engine?lang=en-US]` |

**Rect Light 주의 (버전차):** 공식 Rect Light 문서에는 "Movable이면 폭/높이는 스페큘러에만 쓰이고 빛은 중심에서 방출된다"는 문장과 "포워드 렌더러는 Rect Light를 지원하지 않는다"는 문장이 남아 있다 `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/rectangular-area-lights-in-unreal-engine]`. 이 문장들은 UE4 시절 서술이 유지된 것으로 보인다. VSM/MegaLights 환경에서 Rect Light의 면적이 그림자 반그림자에 실제로 반영되는지는 5.8 에디터에서 직접 확인해야 한다 `[미확인]`.

**DoF와 미니어처 지각 — 학술 근거**
- 얕은 심도(넓은 조리개)를 시뮬레이션한 블러가 장면을 미니어처처럼 보이게 하고, 반대로 미니어처 촬영 시 작은 조리개로 블러 차이를 줄이면 실제 크기처럼 보인다 (Held 외, ACM TOG 2010) `[확인: https://escholarship.org/content/qt3ts0x35k/qt3ts0x35k.pdf]`.
- 관찰자는 실제 스케일 판단에 블러 단서를 실제로 사용하며, **블러 그래디언트의 방향(지면 대비)**이 변화율보다 중요하다 (Meese 외, PLoS ONE 2023) `[확인: https://research.aston.ac.uk/files/105169329/pone.0285423.pdf]`.
- 시사점 `[추정]`: 게임플레이 카메라에서 상시 강한 DoF는 가독성을 해친다. **지면 방향과 정렬된 블러 그래디언트**(전경 하단·원경 상단 블러)가 미니어처 효과의 핵심 단서이므로, 원경에만 약한 블러를 상시 적용하고 컷신·퍼즐 클로즈업에서만 강하게 쓰는 운용을 권한다.
- **틸트시프트 전용 내장 기능은 공식 문서에서 찾지 못했다** `[미확인]`. 대안은 (a) Cinematic DoF의 초점면 + 짧은 `Focus Distance`/작은 `Aperture` F값, (b) 화면 Y좌표 그래디언트로 블러량을 바꾸는 커스텀 Post Process Material이다. (b)는 앞/뒤 블러를 부호 있는 CoC로 구분해야 평면적으로 보이지 않는다는 커뮤니티 구현 사례가 있다 `[확인: https://dev.to/taku25/unpacking-the-math-building-a-custom-miniature-style-dof-in-ue-with-hlsl-2118]`(검증 수준: 커뮤니티).

**가능 여부 vs 구현 난이도**
- 가능 여부: 모두 엔진 내장 기능으로 가능하다.
- 난이도: Rect Light + Contact Shadow + Color Grading은 **낮음**. 게임플레이용 틸트시프트 포스트 머티리얼은 **중간**(DoF 품질·TSR 상호작용 검증 필요). 프레임 단위 조명 연출(Aardman식 조명 데스크 재현)은 Sequencer/MPC 연동이 필요해 **중간**이다(D 문서와 연계).

### Q2. 지문·요철이 가장 잘 드러나는 라이팅 조건

지문은 진폭이 수십 µm~mm 수준인 **고주파 미세 요철**이며, 게임에서는 주로 Normal/Height(B 문서)로 표현한다. 지문이 보이는 원리는 두 가지다.

1. **디퓨즈 음영(N·L 변화)**: 라이트가 표면에 대해 **낮은 각도(grazing)**일수록 노멀이 조금만 바뀌어도 N·L이 크게 변해 결이 보인다. 정면광(카메라 축광)에서는 거의 사라진다 `[추정: 램버트 음영의 일반 원리]`.
2. **스페큘러 분해**: 하이라이트 안에서 노멀 교란과 Roughness 변화가 하이라이트를 쪼갠다. 점토는 거칠기가 중간~높으므로 하이라이트가 넓게 퍼지고, 그 안에서 지문 결이 드러난다 `[추정]`.

**권장 조건 `[추정, 테스트 필요]`**
- 키 라이트는 표면 기준 15~35° 정도의 측광/역측광, 강도 대비는 키:필 = 3:1~6:1에서 시작한다(촬영 관행 기반 시작값이며 측정값 아님).
- 광원 크기: Rect Light/`Source Radius`가 너무 크면 디퓨즈 음영뿐 아니라 하이라이트 대비도 흐려진다. 캐릭터 키 라이트는 "중간 크기"(캐릭터 머리 크기 정도)부터 시작한다.
- 스페큘러 하이라이트가 캐릭터 실루엣 근처를 지나도록 키를 배치한다(림/역측광).
- **차폐(AO)는 두 종류로 구분해야 한다.**
  - (a) **기하학적 차폐**: 점토 덩어리 사이의 접합부, 코너, 접지면처럼 실제 메시/Depth에 존재하는 홈. Lumen Short-Range AO(화면 공간 기반)가 다룬다. 이 AO가 코너를 과하게 어둡게 만든다는 사용자 보고가 있고, `r.Lumen.ScreenProbeGather.ShortRangeAO`로 끄는 사례가 있다 `[확인: https://forums.unrealengine.com/t/ao-ambient-occlusion-in-post-process-volume-for-ue5-and-lumen/614838]`(커뮤니티, 공식 아님).
  - (b) **지문 홈의 미세 차폐**: Normal/Height로만 표현된 지문에는 실제 깊이가 없으므로, Lumen Short-Range AO가 이를 기하학적 홈처럼 차폐한다고 **보장할 수 없다** `[추정]`. 지문 홈의 어두움은 Height에서 만든 미세 AO 마스크를 **머티리얼 Ambient Occlusion 출력**에 넣어 통제한다 `[추정]`.
  - **Material AO 전제 조건**: Lumen 사용 시 머티리얼 AO 출력이 반영되려면 프로젝트 설정 `Allow Static Lighting`을 비활성화해야 한다는 보고가 다수 있다. 이유는 GBuffer 공간 확보로 설명된다 `[확인: https://forums.unrealengine.com/t/does-lumen-use-ao-in-the-material-anymore/1175157]`(커뮤니티). 공식 문서의 해당 문구는 검토 측이 Lumen GI 문서에서 확인했다고 했으나 이번 재확인 검색에서는 발췌를 얻지 못했다 → `[미확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-global-illumination-and-reflections-in-unreal-engine]`. `Allow Static Lighting`을 끄면 라이트맵 기반 정적 조명을 쓸 수 없으므로 프로젝트 전역 결정이다.
  - Short-Range AO on/off가 지문 가시성에 주는 영향은 A/B 스크린샷으로 확인한다(§5 T1, T11).
- **Contact Shadows는 지문 수준의 요철에는 거의 기여하지 않는다.** 노멀맵 디테일에는 지오메트리가 없기 때문이다 `[추정]`. 다만 점토 덩어리 사이의 접합부, 캐릭터 발과 지면 접지에는 효과적이다.
- **원거리 반짝임(specular aliasing)**: 지문 노멀이 원경에서 반짝이면 디테일 노멀 강도를 카메라 거리로 페이드한다(B 문서의 Material Graph 참고). TSR이 일부를 완화하지만 근본 해결은 아니다 `[추정]`.

### Q3. 전체 배경을 클레이로 만들 때의 문제

| 문제 | 설명 | 대응 | 근거 |
|---|---|---|---|
| 스케일 불일치 | 실제 점토 세트는 사람 손 크기의 지문이 모든 물체에 같은 물리 크기로 찍힌다. 큰 바위·유적에 UV 기준 지문을 쓰면 지문이 거대해지거나 너무 촘촘해진다 | **월드 공간 텍셀 밀도 기준**(Triplanar/World-aligned)으로 지문 스케일을 고정한다. "세트 스케일 = 1:N"을 아트 바이블에 정의 | `[추정]` |
| 원경 노이즈/반짝임 | 고주파 노멀이 원경에서 앨리어싱 | 거리 기반 디테일 페이드, 원경용 머티리얼 단순화(Material Quality Level / LOD별 머티리얼) | `[추정]` |
| 반복 패턴 | 넓은 지형에서 지문 타일링이 보임 | 대·중·소 스케일 레이어 블렌드, 월드 좌표 기반 회전/오프셋, 베이크한 매크로 변이 텍스처 | `[추정]`, B 문서 참고 |
| Lumen 표현 한계 | Software RT는 Mesh Distance Field 기반이라 **아주 얇은 형상**과 뒤에서 본 단면 메시를 표현하지 못한다. Software RT에서는 **WPO가 반영되지 않는다** | 점토 소품은 닫힌(solid) 메시로 만들기. 작은 소품이 많은 키트배싱 장면은 비용이 높다는 공식 경고에 유의 | `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine]` |
| Lumen 카드 수 | 메시당 기본 Lumen Card 12개. 복잡한 일체형 메시는 표면 캐시가 부족 | `Max Lumen Mesh Cards` 상향 또는 메시 분할 | `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine]` |
| VSM 캐시 무효화 | WPO로 흔들리는(점토 boiling) 배경 메시는 매 프레임 VSM 페이지를 무효화 | 배경은 WPO를 쓰지 않거나, `Shadow Cache Invalidation Behavior`를 `Rigid`/`Static`으로 설정(WPO 무효화 억제, 그림자는 갱신 안 됨) | `[확인: https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EShadowCacheInvalidationBehavior]`. 단 Static이 WPO에서 효과 없다는 버그/보고 존재 `[확인: https://issues.unrealengine.com/issue/UE-219540]`, 5.8 수정 여부 `[미확인]` |
| 머티리얼 비용 누적 | 화면 전체가 고비용 점토 셰이더 → 픽셀 셰이더 바운드 | 배경은 베이크 텍스처 기반 경량 마스터 머티리얼, 캐릭터만 고급 머티리얼 | `[추정]` |
| 아트 리소스 | 모든 배경을 클레이 스컬프트로 제작하면 인력 부담 | 공통 "Clay Master Material" + 월드 공간 지문 + Vertex Color/Instance 파라미터로 기존 블록아웃 메시를 클레이화 | `[추정]` |
| 시각적 단조로움 | 모든 것이 같은 점토 질감이면 읽기 어려움 | Aardman 세트도 나무·천·금속 등 실제 재료를 섞는다는 점을 반영하여, 소품 일부는 비점토 재질로 대비 | `[추정]` (F 문서의 레퍼런스 조사와 교차 확인 권장) |

### Q3-보강. WPO(점토 변형)의 경로별 반영 여부 — 통합 지원표 (교차검증 X-01)

"WPO가 그림자에 반영되는가"는 **어떤 그림자·GI 경로인지**에 따라 답이 다르다. 문서 간 모순(어떤 문서는 "그림자에 반영 안 됨", 05는 "VSM이 WPO로 무효화·재렌더됨")은 서로 다른 경로를 하나로 말해서 생긴 것이다. 아래 표를 기준으로 통일한다.

| 경로 | WPO 반영 | 조건/주의 | 근거 |
|---|---|---|---|
| 메인 뷰 래스터(BasePass) | 반영 | 머티리얼에 WPO 연결 시 기본. Bounds 밖으로 변위하면 컬링 문제 | `[추정: 엔진 기본 동작, 03 문서 참조]` |
| 래스터 섀도 뎁스 / **VSM** | **반영(기본)** | WPO 캐스터는 VSM 캐시 페이지를 무효화하고 재렌더한다(비용). `Shadow Cache Invalidation Behavior = Rigid/Static`이면 무효화를 억제하고, 그 대가로 그림자가 WPO를 따라가지 않을 수 있다. 큰 변위는 Bounds를 키워야 그림자가 잘리지 않음(포럼) | `[확인: https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EShadowCacheInvalidationBehavior]`, `[확인: https://forums.unrealengine.com/t/world-position-offset-with-virtual-shadows/526105]`(커뮤니티), `[확인: https://forums.unrealengine.com/t/wpo-causes-shadow-glitches-when-rendering-with-vsm-using-caching-default/2707254]` |
| Mesh Distance Field (Lumen SW RT, DF 그림자/AO) | **미반영** | DF는 정적 메시에서 빌드되므로 WPO 변형이 없다. Lumen 문서는 SW RT에서 WPO 미지원으로 명시 | `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine]` |
| 하드웨어 RT (RT 그림자, HW Lumen, **MegaLights 기본 RT 그림자**) | **기본 미반영, 옵트인** | 기본적으로 RT 씬 빌드에서 WPO를 무시한다(BLAS 동적 재빌드·인스턴스별 메모리 비용 때문). Static Mesh Component는 `Evaluate World Position Offset`(Ray Tracing) 옵션으로 옵트인할 수 있으며 기본은 off다. ISM/Foliage는 `r.RayTracing.Geometry.InstancedStaticMeshes.EvaluateWPO`(기본 0, 포럼). Nanite 인스턴스 + WPO의 RT 지원은 계획 없음(포럼 개발자 답변). 5.8 Foliage RT 그림자 버그 보고 있음 | `[확인: https://dev.epicgames.com/documentation/unreal-engine/ray-tracing-performance-guide-in-unreal-engine]`, `[확인: https://dev.epicgames.com/documentation/unreal-engine/BlueprintAPI/RayTracing/SetEvaluateWorldPositionOffsetin-]`, `[확인: https://forums.unrealengine.com/t/ray-traced-shadows-with-world-position-offset-on-instanced-static-mesh-or-foliage/143582]`, `[확인: https://forums.unrealengine.com/t/hardware-raytraced-shadow-of-nanite-meshes-do-not-react-to-wpo-animations/2512912]`, `[확인: https://forums.unrealengine.com/t/instancedfoliageactor-5-8-raytracing-problem/2730121]`(커뮤니티) |
| Skeletal Mesh + WPO in HW RT | `[미확인]` | 5.8에서 Skinned Mesh에 `Evaluate World Position Offset` 옵션이 추가되었으나, RT 씬에서의 동작은 확인하지 못함 | `[확인: https://tomlooman.com/unreal-engine-5-8-performance-highlights/]`(옵션 추가만) |
| Collision | **미반영** | WPO는 시각 효과일 뿐 충돌을 바꾸지 않는다. 예외로 Landscape의 `Bake Material Position Offset Into Collision`(Z축 한정 보고)이 있다 | `[확인: https://forums.unrealengine.com/t/world-position-offset-and-mesh-collision/123726]`(커뮤니티). 공식 문구는 `[미확인]` |

**프로젝트 시사점 `[추정]`**: 점토 캐릭터의 WPO 굴곡을 그림자에 맞추려면 **VSM 경로가 기본이고**, MegaLights를 기본 RT 그림자로 쓰면 WPO가 그림자에 반영되지 않을 수 있다. 따라서 (a) 캐릭터 WPO 진폭을 그림자 불일치가 보이지 않는 수준으로 작게 하거나, (b) 키 라이트의 `MegaLights Shadow Method`를 VSM으로 하거나, (c) RT WPO 옵트인 비용을 측정해서 정한다(§5 T5).

### Q4. 프로시저럴 노이즈 vs 베이크 텍스처 성능 차이

**공식/준공식 근거**
- `UMaterialExpressionNoise`의 `Levels`: "1 = fast but little detail, larger numbers cost more performance" `[확인: https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionNoise]`.
- Epic 기술 블로그(Ryan Brucks, 2016, UE4): 고품질 Voronoi가 가장 비싸므로 성능 제약 환경에서는 텍스처로 베이크하라고 권고. 6옥타브 Quality 4 Voronoi는 약 3800 instructions로, 기본 머티리얼의 약 30배라고 서술. 베이크 방법은 머티리얼을 Render Target에 그린 뒤 정적 텍스처로 생성 `[확인: https://www.unrealengine.com/en-US/tech-blog/getting-the-most-out-of-noise-in-ue4]` `[버전차: UE4(2016) 기준, UE5 수치 아님]`.
- **Noise Function별 문서상 대략 비용** (Epic API `ENoiseFunction`/`NoiseFunction` 설명, 버전에 따라 수치가 다르다. instruction 수는 GPU 시간의 배율이 아니므로 5.8 ms로 환산하지 않는다):

  | Noise Function | 레벨당 instructions(문서값) | 텍스처 룩업 | 비고 |
  |---|---|---|---|
  | Simplex (Texture Based) | ~77 (구버전 문서) / 비타일 ~61, 타일 ~74 (신버전 문서) | 4 (구) / 8 (신) | 고품질, 범프용 |
  | Gradient (Texture Based) | 문서 표 참조 `[미확인: 수치 발췌 미확보]` | 있음 | 구 명칭상 Perlin 계열 |
  | Fast Gradient (3D Texture) | ~16 | 1 | 볼륨 텍스처에 베이크된 형태. 항상 16 단위로 타일링 → 넓은 면적에서 반복이 보임 |
  | Gradient (Computational/ALU) | 비타일 ~80, 타일 ~143 | 0 | 순수 ALU |
  | Voronoi (Quality 1~4) | Quality 비례로 급증 | 0 | Quality 4, 6옥타브 ≈ 3800 (2016 블로그) |

  근거: `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/ENoiseFunction]`, `[버전차: https://docs.unrealengine.com/4.26/en-US/PythonAPI/class/NoiseFunction.html]`, `[확인: https://www.unrealengine.com/en-US/tech-blog/getting-the-most-out-of-noise-in-ue4]`. 초판의 "Perlin 77 instructions"는 **Simplex(Texture Based) 모드의 구버전 문서값**을 커뮤니티가 잘못 인용한 것이므로 정정한다.
- 즉 **"텍스처 기반" Noise 모드는 외부 아트 텍스처가 없어도 엔진 내장 노이즈 텍스처를 샘플링**한다. "메모리/대역폭 비용 없음"은 ALU(Computational) 모드에만 해당한다.
- Noise 노드 출력이 설정한 Min/Max 범위를 벗어나는 알려진 이슈(UE-13074) `[확인: https://issues.unrealengine.com/issue/UE-13074]`. 상태 변화 `[미확인]`.

**비교 (정성적, 모든 비용 서열은 `[추정]`)**

| 방식 | GPU ALU | 메모리/대역폭 | 런타임 변화(boiling) | UV 불필요 | 품질 |
|---|---|---|---|---|---|
| Texture Sample(베이크, BC 압축) | 매우 낮음 | 텍스처 메모리+샘플 대역폭 | 오프셋/플립북으로 제한적 가능 | Triplanar 시 3회 샘플 | 해상도 한계, 타일링 |
| Noise 노드 — Texture Based 모드 (Simplex/Gradient/Fast Gradient, Levels 1~2) | 낮음~중간 | 엔진 내장 노이즈 텍스처 샘플(레벨당 1~8회 룩업, 모드별 상이). 외부 아트 텍스처는 불필요 | 쉬움(Time 양자화 입력) | 월드/로컬 위치 입력으로 가능 | 무한 해상도(Fast Gradient는 16 단위 반복) |
| Noise 노드 — Computational 모드 (Gradient ALU 등) | 중간~높음 | 텍스처 접근 없음 | 쉬움 | 가능 | 무한 해상도 |
| Noise 노드 (Voronoi 고품질, 다옥타브) | 매우 높음 | 텍스처 접근 없음(ALU) | 쉬움 | 가능 | 높음 |
| 하이브리드: 베이크 타일링 노이즈 텍스처 + 프레임별 UV 오프셋 | 낮음 | 작은 텍스처 1장 | 쉬움(boiling 표현에 적합) | Triplanar 조합 | 충분 |

**"베이크"의 비용 정의 (교차검증 X-06)**: 베이크는 **런타임 생성 연산(Noise ALU, 변위 평가)의 추가 비용을 제거**할 뿐, 런타임 비용이 0이 되는 것은 아니다. 남는 비용은 다음과 같다.
- 텍스처 베이크: 텍스처 샘플(Triplanar이면 3회), 대역폭, 텍스처 메모리/스트리밍 풀
- 지오메트리 베이크(스컬프트·변위를 메시에 굽기): 정점·삼각형 수 증가에 따른 래스터/Nanite 비용, 디스크·스트리밍 비용 `[미확인: https://dev.epicgames.com/documentation/unreal-engine/working-with-naniteenabled-content — 검토 측 제시 URL, 이번에 내용 발췌 미확보]`
- Epic 블로그의 베이크 권고도 "고비용 노이즈 연산을 정적 텍스처로 대체"하는 의미다 `[확인: https://www.unrealengine.com/en-US/tech-blog/getting-the-most-out-of-noise-in-ue4]`.

**권장 `[추정]`**: 배경·대형 지형은 **베이크**(또는 Runtime Virtual Texture로 지형 레이어 캐싱 — RVT 비용·설정은 별도 검증 필요 `[미확인]`). 캐릭터는 지문 베이스는 텍스처로, 프레임 boiling은 **저옥타브 Noise 1개** 또는 **베이크 노이즈 텍스처의 양자화된 UV 오프셋**으로 표현한다. 최종 판단은 아래 테스트(§5 T3)로 측정해서 내린다.

**측정 방법**: 머티리얼 에디터의 Stats/Platform Stats(instruction 수) → `Shader Complexity` 뷰모드(상대 비교) → `ProfileGPU`의 BasePass 시간 비교. Epic 문서도 Shader Complexity는 instruction 수만 반영해 항상 정확하지는 않다고 명시한다 `[버전차: 4.27 문서]` `[확인: https://docs.unrealengine.com/4.27/BuildingWorlds/LevelEditor/Viewports/ViewModes]`.

### Q5. 동물 캐릭터 vs 자연환경 LOD 전략 차이

| 구분 | 동물 캐릭터 (Skeletal Mesh) | 자연환경·유적·소품 (Static) |
|---|---|---|
| 기하 LOD | 전통 Skeletal Mesh LOD(자동 감면 + 본 제거)를 1순위로. Nanite Skinned Mesh는 5.5+에서 활성화 가능하다는 Epic 스태프 답변이 있다. 기하 LOD 대신 애니메이션 LOD를 쓰지만, production-ready 표기는 찾지 못함 | Nanite가 기본. 5.7부터 **Nanite Foliage and Skinning(Experimental)**: Assemblies, Skinning(바람), Voxels(원경) |
| 근거 | `[확인: https://forums.unrealengine.com/t/status-of-skinned-meshes-and-metahuman-and-nanite-support/2835575]`(포럼), `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-virtualized-geometry-in-unreal-engine]` | `[확인: https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-7-release-notes]` `[버전차: 5.7 노트, 5.8 상태 변화 미확인]` |
| 점토 변형(WPO) | 캐릭터 실루엣의 점토 굴곡은 근거리에서만 필요. 5.8의 Skinned Mesh `World Position Offset Disable Distance`로 원거리 WPO 끄기 가능 | 배경 WPO는 VSM/Lumen 비용 때문에 기본적으로 쓰지 않음. 쓸 경우 `WPO Disable Distance` + 그림자 캐시 동작 설정 |
| 머티리얼 LOD | 근거리: 지문 디테일 노멀 + boiling + SSS 계열. 원거리: **LOD별 머티리얼 슬롯(디테일 노드 자체가 없는 단순 머티리얼 인스턴스, Static Switch로 분기 제거)** → 실행 비용 절감. 거리 페이드(§3.2)는 **앨리어싱 완화용**이며 샘플 비용은 줄이지 않는다 | 지문은 월드 공간 베이크 텍스처, 원경은 매크로 변이만. HLOD/Nanite 원경에서는 지문 제거(단순 머티리얼) |
| 그림자 | 캐릭터는 동적. Contact Shadow 활용(발 접지). VSM 캐시는 이동 시 어차피 무효화 | 정적 → VSM 캐시 이점을 최대한 유지(WPO 금지가 핵심) |
| 점토 변형 시간 일관성 | 12fps 스텝 애니메이션과 boiling 주기를 일치시킴(D 문서) | 배경은 boiling 하지 않거나 매우 느린 주기로 → 캐시 보존 |
| 수량 | 소수(주인공 + 동물 NPC 몇 종) → 캐릭터당 예산을 크게 줄 수 있음 | 다수 → 인스턴싱(ISM/HISM), PCG, 머티리얼 인스턴스 공유 |

**5.8 근거**: Skinned Mesh에 `World Position Offset Disable Distance`, `Evaluate World Position Offset`, `Disallow Nanite`이 추가되었다 `[확인: https://tomlooman.com/unreal-engine-5-8-performance-highlights/]`. Nanite 스켈레탈 메시의 본 제거 LOD가 5.8에서 동작한다는 사용자 보고가 있다 `[확인: https://forums.unrealengine.com/t/status-of-skinned-meshes-and-metahuman-and-nanite-support/2835575]`(커뮤니티).

**권장 `[추정]`**: 소규모 팀·스타일라이즈드 동물 캐릭터라면 캐릭터는 **비-Nanite Skeletal Mesh + LOD 2~3단계 + 머티리얼 거리 페이드**로 가는 것이 위험이 적다. 배경은 **Nanite + 베이크 지문 + WPO 금지**가 기본값이다.

### Q6. GPU 비용 검증용 프로파일링 도구

| 도구 | 용도 | 사용법/비고 | 근거 |
|---|---|---|---|
| `stat unit` / `stat unitgraph` | Game/Draw/GPU 중 어디가 병목인지 판정 | 1순위 | `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/stat-commands-in-unreal-engine]` |
| `stat gpu` | 패스별 GPU 시간 실시간 표시(BasePass, Lights, Lumen, Shadow Depths 등). 계측되지 않은 작업은 `[unaccounted]` | 실시간 A/B 비교에 적합 | `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/stat-commands-in-unreal-engine]`, `[버전차: 4.26 GPU 문서]` |
| `ProfileGPU` (Ctrl+Shift+,) | 한 프레임 패스별 비용 표. 5.6+ 신규 GPU 프로파일러에서는 Stats/ProfileGPU/Insights가 같은 데이터 스트림을 쓰며, 결과는 **출력 로그의 Graphics/Compute 표**로 읽는다 | 머티리얼 A/B 테스트 핵심 도구. 4.27식 GPU Visualizer 팝업과 `r.ProfileGPU.ShowUI`의 5.8 동작은 `[미확인]`(5.6에서 Visualizer가 제거됐다는 보고와 ShowUI 0으로 레거시 UI를 끈다는 개발자 답변이 상충). 5.6에서 드로우 통계(FRHIDrawStatsCategory) 버그 UE-350063 보고 | `[버전차: 4.27 문서]` `[확인: https://docs.unrealengine.com/4.27/TestingAndOptimization/PerformanceAndProfiling/GPU]`, `[확인: https://tomlooman.com/unreal-engine-5-6-performance-highlights/]`, `[확인: https://forums.unrealengine.com/t/frhidrawstatscategory-stopped-providing-stats-in-ue-5-6/2684677]`, `[확인: https://forums.unrealengine.com/t/unreal-engine-5-6-released/2538952?page=3]` |
| Unreal Insights (Timing Insights) | CPU/GPU 트랙 시계열 분석. 실행 인자 `-trace=default,gpu`(Gpu 채널은 기본 활성으로 문서화). 런타임 콘솔은 최신 가이드가 권장하는 `Trace.File`(파일 기록)/`Trace.Send <host>`(Insights 서버 전송)를 우선 사용하고, `Trace.Start`는 구버전 문서 표기로 취급. `Trace.Status`로 활성 채널 확인 | 5.6에서 새 GPU 프로파일러/RHI 제출 파이프라인 도입. 5.8에 트레이스 내 Annotation, Hitch snapshot(`snapshothitches -start`) 추가 | `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/timing-insights-in-unreal-engine]`, `[확인: https://forums.unrealengine.com/t/tutorial-new-gpu-profiler-and-rhi-submission-pipeline/2683365]`, `[확인: https://tomlooman.com/unreal-engine-5-8-performance-highlights/]` |
| RenderDoc | 단일 프레임 캡처, 셰이더/리소스 검사(지문 노멀·밉 확인) | 엔진 내장 플러그인, 기본 활성. 뷰포트 캡처 버튼 | `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/using-renderdoc-with-unreal-engine]` |
| PIX on Windows | D3D12 GPU 캡처·타이밍 | UE 5.5부터 `-AttachPix` 인자로 활성화 | `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/using-pix-on-windows-with-unreal-engine]` |
| Shader Complexity 뷰모드 (Alt+8) | 픽셀당 셰이더 instruction 수 시각화 | 상대 비교용. instruction 수만 반영. 5.8에서 반투명 머티리얼이 표시되지 않던 버그 수정 | `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/viewport-modes-in-unreal-engine]`, `[확인: https://tomlooman.com/unreal-engine-5-8-performance-highlights/]` |
| Quad Overdraw / Shader Complexity & Quads | 작은 삼각형으로 인한 쿼드 낭비(비-Nanite 메시) | 캐릭터 LOD 검증에 유용 | `[확인: https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EViewModeIndex]` |
| Nanite 시각화 (Overdraw, Clusters, Triangles 등) | Nanite 과도 오버드로(겹친 배경 소품) | VSM Nanite Overdraw는 별도 모드라는 포럼 설명 | `[미확인: 공식 Nanite 시각화 페이지 발췌 미확보]`, `[확인: https://forums.unrealengine.com/t/visualization-modes-for-nanite-overdraw-and-vsm-cached-pages-not-working/2577475]` |
| VSM 시각화 (**Shadow Casters**, Cached Pages) + `stat gpu`의 ShadowDepths 시간 | WPO에 의한 VSM 캐시 무효화 탐지 | 5.7+에서는 receiver mask(`r.Shadow.Virtual.UseReceiverMaskDirectional`, 5.7 기본 true) 때문에 Cached Page 뷰에 동적 페이지가 전부 무효화된 것처럼 보일 수 있다. Epic 스태프는 무효화 원인 탐색에 **VSM Shadow Casters 뷰**를 쓰라고 안내했다(구 방식의 모든 경우를 커버하지는 않음). 판정은 반드시 실제 ShadowDepths GPU 시간과 함께 한다. `r.Shadow.Virtual.Stats.Visible 1`은 포럼 제안이며 5.8 존재 `[미확인]` | `[확인: https://forums.unrealengine.com/t/vsm-cached-page-mode-in-5-8/2843727]`, `[확인: https://forums.unrealengine.com/t/constant-invalidation-of-vsm-dynamic-shadows-in-5-7-0/2686534]`, `[확인: https://forums.unrealengine.com/t/wpo-causes-shadow-glitches-when-rendering-with-vsm-using-caching-default/2707254]` (모두 커뮤니티/스태프 포럼) |
| Lumen 시각화 (Surface Cache 등) | 점토 소품의 카드 커버리지 부족(검게 보이는 반사) | 표면 캐시 미커버 영역은 반사에서 검게 보임 | `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine]` |
| `stat streaming` / `ListTextures` / `memreport -full` | 텍스처 메모리·스트리밍 풀 | `STAT STREAMING`은 공식 문서. `memreport`는 공식 페이지 미확보 | `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-streaming-metrics-in-unreal-engine]`, `memreport` `[미확인]` |

**주의**: 시각화 모드 자체가 GPU 시간을 쓰므로 측정 전에 꺼야 한다 `[확인: https://dev.epicgames.com/documentation/unreal-engine/debugging-shadows-in-unreal-engine]`. 에디터 측정치는 참고용이며, 최종 수치는 Standalone/패키지(Development 또는 Test) 빌드에서 측정한다 `[추정: 일반 관행]`.

### Q7. 텍스처 메모리 (지문/요철 텍스처 예산)

- 지문 디테일은 **작은 타일링 텍스처 1~2장 공유**(예: 512² 또는 1024² Height/Normal)를 모든 클레이 머티리얼이 함께 쓰도록 설계하는 것이 메모리상 유리하다 `[추정]`.
- 압축 설정은 세 가지 전략을 구분한다.
  - **노멀**: `TC_Normalmap`(일반적으로 BC5) `[추정: 일반 UE 관행]`.
  - **단일 채널 마스크(Height 등) 1장**: `TC_Alpha` = 단일 채널 압축(구 문서상 sRGB 없음, DX11에서 BC4) `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/TextureCompressionSettings]`, `[버전차: https://docs.unrealengine.com/4.27/RenderingAndGraphics/Textures/TextureCompressionSettings]`.
  - **`TC_Grayscale`은 BC4와 동의어가 아니다**: API 설명상 sRGB가 켜져 있으면 **비압축 RGBA8**이 되며 BC4를 권장한다 `[확인: 동일 Python API URL]`. Grayscale 텍스처는 sRGB를 끄는지, 실제 Pixel Format이 무엇인지 확인해야 메모리 예산이 맞는다.
  - **다중 마스크 패킹**: Roughness 변이/AO/Height 등을 RGBA 채널에 묶는 방식(`TC_Masks` 등)은 단일 채널 BC4와 별개의 전략이다. 샘플 1회로 여러 마스크를 얻지만 채널당 정밀도와 압축 아티팩트가 다르다 `[추정]`.
  - 최종 판정은 Texture Editor에서 타깃 플랫폼의 **실제 Pixel Format·리소스 크기·sRGB 상태**를 확인해서 내린다.
- 5.8부터 머티리얼 기본 텍스처 중 실제 렌더링에 쓰이지 않는 것은 런타임에 로드되지 않는다(`r.Material.StripUnusedDefaultTextures`). 마스터 머티리얼에 고해상도 기본 텍스처를 꽂아 둬도 인스턴스에서 교체하면 메모리 낭비가 줄어든다 `[확인: https://tomlooman.com/unreal-engine-5-8-performance-highlights/]`.
- 스트리밍 풀 진단: `STAT STREAMING`(Texture/Streaming/Wanted 풀) `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-streaming-metrics-in-unreal-engine]`.

---

## 3. 라이팅 리그 / Material·Post Process 구성 (텍스트 다이어그램)

### 3.1 미니어처 세트 라이팅 리그 (레벨 구성)

```
[Directional Light]  (창/하늘 역할, 약하게)
   Source Angle: 크게(부드러운 해) → VSM SMRT 반그림자
   Intensity: 낮게, 색온도 차갑게(필)
[Sky Light] (Real Time Capture 또는 단색 HDRI, 매우 약하게)
[Rect Light : KEY]  ← 미니어처 소프트박스
   Source Width/Height: 피사체 크기의 0.5~2배에서 시작 [추정]
   Barn Door Angle: 45~70 (빛 흘림 제한), Barn Door Length: 20~40
   Contact Shadow Length: 0.02~0.05 (화면 공간), 또는 World Space Units로 몇 cm [추정]
   표면 기준 15~35° 측광 → 지문 강조
[Rect Light : RIM/BACK] 하이라이트로 실루엣 + 지문 결 강조, Cast Shadows Off 가능
[Point Light × N : 실용 조명(횃불/램프)]
   Source Radius 5~20 [추정], Allow MegaLights = true
[Post Process Volume]
   Global Illumination Method: Lumen (저사양 프로파일: Medium = Lumen Lite)
   Lumen Short Range AO: 테스트 후 결정 (기하학적 코너 과음영 시 off; 지문 홈 AO는 Material AO로 별도 통제)
   Depth of Field: CineCamera Aperture/Focus 사용, 게임플레이 시 약하게
   Color Grading: Global/Shadows/Midtones/Highlights → 따뜻한 하이라이트·약간 들뜬 블랙
   Film: Toe/Shoulder 조정으로 필름 룩, Grain 약하게(Film Grain)
   Vignette 약하게
```

### 3.2 거리 기반 지문 페이드 (배경·캐릭터 공통, 노드명 영어)

```
CameraPositionWS ─┐
                  ├─ Distance ─► Divide(FadeDistance) ─► Saturate ─► OneMinus ─► DetailMask
AbsoluteWorldPosition ─┘

FingerprintNormal (TextureSample, World-aligned 또는 UV)
   └─► FlattenNormal (Flatness = 1 - DetailMask)            // 원거리에서 평평하게
         └─► BlendAngleCorrectedNormals (BaseNormal, Detail) ─► Normal

FingerprintHeight ─► Lerp(A=0.5, B=Height, Alpha=DetailMask) ─► (Roughness/AO 변이 입력)
```
- **비용 주의**: 이 그래프는 원거리에서 디테일의 **화면상 영향도를 0으로 만드는 것**일 뿐, 앞단 `TextureSample`은 계속 평가된다. 즉 **앨리어싱 완화용이며 셰이딩 비용 절감 수단이 아니다**. 실행 비용을 줄이려면 (a) LOD별 머티리얼 슬롯에 디테일 노드가 없는 단순 머티리얼 인스턴스를 할당하거나, (b) `StaticSwitchParameter`/Quality Switch로 분기를 컴파일 단계에서 제거해야 한다. Static 파라미터는 컴파일 시 결정되며, 사용된 조합마다 별도 셰이더 퍼뮤테이션이 생긴다 `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/material-parameter-expressions-in-unreal-engine]`. 두 방식의 효과는 Platform Stats(instruction/샘플 수)와 GPU 시간으로 각각 확인한다(§5 T12).
- `FlattenNormal`, `BlendAngleCorrectedNormals`, `CameraPositionWS`, `AbsoluteWorldPosition`(5.x에서 `WorldPosition` 노드의 옵션)은 표준 노드다. 상세 노멀 블렌드는 B 문서의 정의를 따른다 `[추정: 노드 존재는 일반적으로 알려져 있으나 이번 조사에서 5.8 문서 발췌 미확보 → B 문서 교차검증]`.

### 3.3 틸트시프트 Post Process Material (커스텀, 선택 사항)

```
ScreenPosition(ViewportUV).y ─► Subtract(FocusBandCenter) ─► Abs ─► Subtract(BandHalfWidth)
   ─► Max(0) ─► Multiply(BlurStrength) ─► BlurAmount
SceneTexture:PostProcessInput0 ─► (멀티탭 블러 or 다운샘플 블렌드, BlurAmount로 Lerp) ─► Emissive
// 주의: 깊이를 무시한 화면 Y 그래디언트는 캐릭터 실루엣 번짐 유발 → SceneDepth로 전경 마스킹
```
- 가능 여부: 가능. 난이도: 중. 품질 면에서는 내장 Cinematic DoF(깊이 기반)를 우선 쓰고, 이 방식은 "지면 방향 블러 그래디언트" 연출 보조용으로만 쓴다 `[추정]`.

---

## 4. 성능 / 한계

> 이번 조사에서 측정한 수치는 없다. 아래 비용 서열은 모두 `[추정]`이다. 인용 수치는 출처의 주장이다.

| 항목 | 위험도 | 내용 |
|---|---|---|
| Lumen High(scalability 2) | 중~고 | Epic 기준 High는 콘솔 60fps 예산(PS5 예시 프로파일은 GI/Reflection 모두 2), Epic(3)은 30fps 예산 `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-performance-guide-for-unreal-engine]`(현행 문서, 5.8 대비 버전 표기 주의). Medium(Lite)은 High 대비 2배라는 Epic 주장(Beta) `[확인: tomlooman 인용]` — 지표 불명, 자체 측정 전까지 `[추정]` |
| MegaLights | 중 | Production Ready. **픽셀당 고정 샘플 예산** 방식이라 RT 섀도 경로의 직접광 평가 비용이 라이트 수에 비례해 늘어나는 것을 **완화**한다. 단, (a) 라이트 선택·컬링, 라이트 그리드/RT 씬 데이터 비용은 남고, (b) 한 픽셀에 겹치는 중요 라이트가 많아지면 **같은 비용에서 품질(노이즈/블러)이 떨어지며**, (c) `MegaLights Shadow Method = VSM` 라이트는 라이트별 섀도 뎁스 비용이 별도로 든다 `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/megalights-in-unreal-engine]`(현행 문서 기준, 5.8 실측 아님), `[확인: https://developer.arm.com/community/arm-community-blogs/b/mobile-graphics-and-gaming-blog/posts/lighting-at-scale-bringing-hundreds-of-dynamic-lights-to-mobile-with-unreal-megalights]`. 비교 시 "같은 샘플 예산"인지 "같은 화질"인지 구분하고 VSM 경로는 별도로 측정한다. 큰 면광원은 노이즈 증가 경향(포럼) `[확인: https://forums.unrealengine.com/t/megalights-feedback-thread/2051575]`. 그림자 품질은 단순화된 RT 씬에 의존. **RT 씬은 기본적으로 WPO를 무시**하므로 점토 WPO 변형은 옵트인하지 않으면 RT 그림자에 반영되지 않는다(§Q3-보강 표) |
| VSM + WPO | 고 | 점토 boiling을 WPO로 하면 매 프레임 캐시 무효화. 배경에서는 금지 권장 |
| Contact Shadows | 저 | 화면 공간 트레이스. 길이를 늘리면 노이즈 증가(샘플 수 고정) `[확인: contact shadows 문서]` |
| Cinematic DoF | 중 | Diaphragm 시뮬레이션은 Epic/Cinematic 스케일러빌리티 전용 `[확인]`. 5.8 `r.DOF.PreferLowerBitDepth`(handheld용) |
| 프로시저럴 Noise | 중~고 | Levels/Voronoi에 비례. 배경 전면 적용 금지 권장 |
| Software Lumen + 얇은 점토 형상 | 품질 | 얇은 형상(귀, 꼬리, 잎) 누광. 닫힌 메시 권장 `[확인]` |
| Rect Light 면적 그림자 | 품질 | 5.8에서 동작 방식 `[미확인]`(문서에 UE4 시절 문구 잔존) |
| Substrate Toon | 리스크 | Experimental. 이 프로젝트는 PBR 기반이므로 **채택 비권장**. 셀 셰이딩 연출 일부 실험만 `[추정]` |

---

## 5. 기술 검증 테스트 제안

| ID | 목적 | 방법 | 측정/판정 |
|---|---|---|---|
| T1 | 지문 가시성 라이팅 조건 | 지문 머티리얼을 적용한 구/동물 헤드에 Rect Light 키를 표면각 10/20/35/60/90°, 크기 S/M/L로 바꿔 스크린샷 매트릭스 작성 | 아트 리뷰(지문 인지도), 하이라이트 분해 정도 |
| T2 | Lumen Epic vs High vs Medium(Lite) vs GI 없음 | 동일 세트·해상도·TSR 고정. **(a) 통합 비교**: `sg.GlobalIlluminationQuality`/`sg.ReflectionQuality`를 3/3(Epic), 2/2(High), 1/1(Medium) — "High 대비 2배" 주장은 2/2 vs 1/1로만 검증. **(b) GI 경로만 비교**: Reflection을 2로 고정하고 GI만 2 vs 1. **(c) GI 없음**: Post Process `Global Illumination Method = None`(반사도 SSR/None 명시) | 실제 적용 CVar(`r.Lumen.*`, `r.Lumen.FinalGatherMethod`) 로그 기록, `stat gpu`/`ProfileGPU`의 **Lumen 패스 ms**와 **전체 프레임 ms** 분리 기록, 바운스 색감 차이 |
| T3 | 프로시저럴 vs 베이크 | 같은 룩을 (a) Noise Levels 1/3/6, (b) Voronoi, (c) 베이크 512² 텍스처, (d) 베이크 + 양자화 UV 오프셋으로 구현. 화면 전체를 덮은 배경 상황 | 머티리얼 Stats instruction 수, `ProfileGPU` BasePass ms, Standalone 빌드 |
| T4 | VSM 캐시 & WPO | 배경 메시 100개에 WPO boiling on/off, `Shadow Cache Invalidation Behavior` Auto/Rigid/Static | `stat gpu` ShadowDepths, VSM 통계, UE-219540 재현 여부 |
| T5 | MegaLights + 점토 변형 | 유적 장면 횃불 50개, MegaLights Shadow Method RT vs VSM, 캐릭터 WPO 변형 시 그림자 정합 | 그림자 정합(스크린샷), 노이즈, GPU ms |
| T6 | 미니어처 DoF | Cinematic DoF(Aperture f/1.4~f/8) vs 커스텀 틸트시프트 PP. 게임플레이 카메라 높이 2종 | 미니어처 인상(아트 리뷰), 가독성, GPU ms |
| T7 | 캐릭터 LOD | 동물 캐릭터: 비-Nanite LOD0~3 vs Nanite Skinned. 화면 크기별 Quad Overdraw, 5.8 `WPO Disable Distance` | `Quad Overdraw` 뷰, `stat gpu`, 아티팩트 |
| T8 | Lumen 표면 캐시 | 작은 점토 소품 다수 장면에서 Surface Cache 시각화, `Max Lumen Mesh Cards` 조정 | 검은 반사/누광 여부 |
| T9 | 텍스처 메모리 | 공유 지문 텍스처 세트 vs 에셋별 개별 텍스처 | `STAT STREAMING`, `ListTextures` |
| T10 | 프로파일링 파이프라인 확인 | Insights(`-trace=default,gpu`, `Trace.File`/`Trace.Send`), RenderDoc 캡처, PIX(`-AttachPix`), 5.8 `ProfileGPU` 출력 형식 확인 | 각 도구 캡처 성공 여부 |
| T11 | 지문 AO 경로 | Short-Range AO on/off × Material AO(Height 기반) on/off. `Allow Static Lighting` off 조건 포함 | A/B 스크린샷(지문 홈 vs 기하학적 코너), GPU ms |
| T12 | 거리 페이드 vs 머티리얼 LOD | 같은 캐릭터에 (a) 거리 페이드만, (b) LOD별 단순 머티리얼, (c) Static Switch 제거 | Platform Stats, 원거리 화면에서의 BasePass ms |

**측정 원칙**: 시각화 모드 off, Standalone/패키지 빌드, 해상도·TSR 설정 고정, 3회 이상 평균, 타깃 하드웨어별 기록.

---

## 6. 검증 실패 / 미확인 항목

1. **Epic 문서 직접 열람 실패**: `dev.epicgames.com` 페이지(5.8 릴리스 노트 포함)를 curl로 받으면 Cloudflare 챌린지 페이지가 반환되었다. 공식 문서 내용은 검색 엔진 발췌로만 확인했다. 지시상 하위 에이전트(web-fetch)는 쓰지 않았다.
2. **5.8 릴리스 노트 전문** 미열람. MegaLights/Lumen/Substrate 관련 세부 내용은 Tom Looman의 인용과 검색 발췌에 의존했다.
3. **Lumen Lite 명칭** (교차검증 후 갱신): 현행 공식 Lumen Performance Guide에 "Lumen Lite" 절이 있으며, "저사양 PC와 Switch 2 60fps(핸드헬드 포함)를 타깃으로 한 더 빠르고 품질이 낮은 GI"로 설명된다 `[확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-performance-guide-for-unreal-engine]`. 따라서 "Lumen Lite"는 보도명만이 아니라 공식 문서 용어다. 단, 확인한 페이지가 5.8판인지 그 이후 판인지는 `[미확인]`.
4. **Rect Light 면적 그림자(VSM/MegaLights)의 5.8 동작** `[미확인]`. 문서에 UE4 문구가 남아 있음.
5. **Soft Source Radius의 그림자 영향** `[미확인]`(문서는 하이라이트 블러로만 설명).
6. **틸트시프트 내장 기능** 없음(공식 문서에서 발견 못함) `[미확인]`.
7. **Nanite Skinned Mesh production-ready 여부**(5.8) `[미확인]`. 포럼 정보만 확보.
8. **Nanite Foliage(5.7 Experimental)의 5.8 상태 변화** `[미확인]`.
9. **Substrate Toon의 포워드 렌더러 미지원**은 3자 보도 → `[미확인]`.
10. ~~MegaLights RT 그림자에 WPO 변형 반영 여부~~ → 부분 해소: RT 씬은 기본적으로 WPO를 무시하며 Static Mesh는 옵트인 가능(Ray Tracing Performance Guide). **Skeletal Mesh WPO의 RT 반영과 5.8 MegaLights에서의 실제 동작은 여전히 `[미확인]`**.
11. **UE-219540(Static 무효화 동작이 WPO에서 무시됨)의 5.8 수정 여부** `[미확인]`.
12. **`memreport` 공식 문서**, Nanite 시각화 공식 페이지 발췌 미확보.
13. ~~Perlin Noise 77 instructions/level 출처 불명~~ → 해소: Simplex(Texture Based) 모드의 구버전 API 문서값으로 확인(§Q4). 5.8 문서 수치와 다름(버전차).
15. **X 게시물(Lumen Medium 8~12%)**: 교차검증 시 직접 접근 403, 지표·조건 불명 → 본문 근거에서 제외.
16. **Material AO + Lumen 조건(`Allow Static Lighting` off)**의 공식 문서 문구는 이번 재확인에서 발췌 미확보(포럼 다수 보고로만 확인).
17. **5.8 `ProfileGPU` UI(`r.ProfileGPU.ShowUI`)·GPU Visualizer 존재 여부** 상충 보고 → `[미확인]`.
18. **`Trace.File`/`Trace.Send` 정확한 인자 형식**: 영문 공식 발췌 미확보(검토 측 근거 및 중국어판 발췌만) → 에디터에서 확인 필요.
19. **Epic의 5.8 프랑스어 릴리스 노트 색인 URL이 `5-7`로 되어 있는 메타데이터 불일치**(검토 측 보고). 5.8 상태는 영문 5.8 릴리스 노트 발췌와 Tom Looman 인용으로 교차 확인했지만, 독립적인 에디터 확인을 권장한다.
14. **모든 GPU ms·비용 서열**: 측정하지 않음 → `[추정]`.

---

## 7. 교차검증 반영 기록

> 대상: `research/_brief/REVIEW_codex.md`의 `## 05_Lighting_Performance` 섹션(05-01~05-08). 재확인일 2026-11-23. 재확인은 웹 검색 발췌로 진행했다(dev.epicgames.com 직접 열람은 Cloudflare로 계속 실패).

| ID | 판정 | 재확인 내용 | 반영 내용 |
|---|---|---|---|
| 05-01 | 반영 | Lumen Performance Guide: High scalability = 콘솔 60fps 예산, PS5 예시 프로파일은 `sg.GlobalIlluminationQuality`/`sg.ReflectionQuality` = 2. Epic(3)은 30fps 예산. Medium은 1/1(Tom Looman 5.8 정리). 초판 T2의 "3/1"은 Epic vs Medium 비교였음 | T2를 Epic(3/3)/High(2/2)/Medium(1/1) 통합 비교, GI만 바꾼 비교, GI 없음(명시 설정)으로 분리. Lumen 패스 ms와 전체 프레임 ms 분리 기록, 실제 CVar 로그 기록 추가. §4 표 "Lumen High(scalability 2)"로 수정 |
| 05-02 | 반영 | `ENoiseFunction` API: Simplex(Texture Based) ~77 instr/4 lookups(구 문서), 신 문서는 비타일 ~61/8, 타일 ~74/8. Fast Gradient ~16/1(볼륨 텍스처, 16 단위 반복). Gradient ALU ~80/~143, 텍스처 없음. "77"은 Perlin 일반값이 아님 | Q4에 Noise Function별 instruction·룩업 표 추가(버전차 명시, ms 환산 금지 명시). 비교표에서 Texture Based 모드는 "엔진 내장 노이즈 텍스처 샘플"로, Computational 모드만 "텍스처 접근 없음"으로 분리. §6의 13번 항목 해소 처리 |
| 05-03 | 반영 | TextureCompressionSettings Python API: TC_ALPHA = single channel compressed. TC_GRAYSCALE은 sRGB 시 비압축 RGBA8이 되며 BC4 권장. 4.27 문서: Alpha = no sRGB, DX11 BC4 | Q7을 Normalmap / 단일 채널(TC_Alpha·BC4) / Grayscale(sRGB 주의) / 다중 마스크 패킹 4갈래로 분리. Texture Editor에서 실제 Pixel Format·크기·sRGB 확인 지침 추가 |
| 05-04 | 반영 | Material Parameter Expressions 문서: Static 파라미터는 컴파일 시 결정되고 사용 조합마다 퍼뮤테이션 생성. §3.2 그래프는 TextureSample을 우회하는 분기가 없음을 원문에서 확인 | §3.2에 "거리 페이드 = 앨리어싱 완화, 비용 절감 아님" 주의 추가. 비용 절감은 LOD별 단순 머티리얼 / StaticSwitch·Quality Switch로 구분. Q5 머티리얼 LOD 행 수정. T12 추가 |
| 05-05 | 반영 | MegaLights 문서(현행판) 발췌: 픽셀당 고정 샘플 예산, 기여도 기반 라이트 컬링, 픽셀당 조명 복잡도가 오르면 품질 저하. Arm 블로그: 샘플 수 고정 시 픽셀당 비용 대략 일정. VSM 방식은 라이트별 비용(초판에도 인용한 문서) | §4 MegaLights 행을 "RT 섀도 경로의 직접광 평가 비용 증가를 완화"로 한정. 컬링/RT 데이터 비용, 겹침 시 품질 저하, VSM 경로 별도 비용 및 비교 기준(같은 예산 vs 같은 화질) 명시 |
| 05-06 | 반영 | "2배"는 Epic 주장(지표 미공개). X 게시물은 검토 측에서 403, 지표·조건 불명. 지표가 다른 수치를 반론으로 나란히 둔 것은 부적절 | §1 주의문과 §4 표에서 8~12% 수치 삭제, §6 검증 실패 목록(15번)으로 이동. Lumen 패스 절감률과 전체 프레임 절감률을 따로 측정하도록 명시 |
| 05-07 | 반영 | Normal/Height 지문에는 실제 깊이가 없으므로 화면 공간 Short-Range AO가 차폐한다는 보장이 없음(타당). Material AO + Lumen의 `Allow Static Lighting` off 조건은 포럼 다수 보고로 확인. 공식 문서 발췌는 이번 검색에서 미확보 | Q2 AO 항목을 기하학적 차폐(Short-Range AO)와 지문 미세 AO(Material AO 출력)로 분리. `Allow Static Lighting` 전제와 그 부작용(정적 조명 불가) 명시, 공식 문구는 `[미확인]` 표기. 리그 다이어그램 주석 수정. T11 추가 |
| 05-08 | 반영 | 5.6+ 신규 GPU 프로파일러: Stats/ProfileGPU/Insights가 같은 데이터 스트림 사용(Looman 5.6). GPU Visualizer 제거 보고와 `r.ProfileGPU.ShowUI 0` 답변이 상충. Trace 콘솔은 `Trace.Status` 발췌 확인, `Trace.File`/`Trace.Send`는 영문 발췌 미확보(중국어판에 trace.send). 5.8 VSM 포럼: Epic 스태프가 무효화 원인 탐색에 Shadow Casters 뷰 안내, 5.7 receiver mask 기본 true로 Cached Page 뷰 해석 주의 | §Q6 ProfileGPU 행: 로그 표 기준 안내, ShowUI·Visualizer `[미확인]`. Insights 행: `Trace.File`/`Trace.Send` 우선, `Trace.Start`는 구 표기. VSM 행: Shadow Casters 뷰 + ShadowDepths 시간으로 판정, receiver mask 주의 추가. §6 17·18번 추가 |
| X-01 | 반영 | WPO 반영은 경로별로 다름을 재확인: VSM/래스터 섀도는 반영(캐시 무효화, Rigid/Static으로 억제 가능), DF/Lumen SW RT는 미반영(Lumen 문서), HW RT는 기본 무시하며 Static Mesh는 `Evaluate World Position Offset` 옵트인(Ray Tracing Performance Guide, BP API), ISM은 CVar, Nanite 인스턴스+WPO RT는 미지원(포럼), Collision은 미반영(포럼, Landscape 예외) | §Q3-보강 "WPO 경로별 통합 지원표" 신설. §4 MegaLights 행의 `[미확인]`을 "RT 씬은 기본 WPO 무시"로 갱신하고 프로젝트 시사점(VSM 그림자 방식 선택, 진폭 제한, RT 옵트인 측정) 추가. §6 10번 부분 해소. Skeletal+RT WPO는 `[미확인]` 유지. 다른 문서(F/03)는 수정 권한이 없어 05 내에서만 통일 |
| X-03 | 반영 | 05-02와 동일 결함. `ENoiseFunction` 문서로 Texture Based(Simplex/Gradient/Fast Gradient) 룩업 비용, ALU 전용 Computational 모드 재확인. 77 instructions/4 lookups의 주어는 Simplex(Texture Based) 구버전 문서값 | 1차 수정(05-02)에서 이미 Q4 비교표를 Texture Based / Computational / Voronoi로 분리하고 Noise Function별 비용표를 추가함. 02·F 문서와 같은 분류 기준(ALU 전용 vs Texture Based)을 쓰도록 표기를 확인. 추가 변경 없음 |
| X-06 | 반영 | 05는 원래 베이크 텍스처의 샘플/대역폭 비용을 인정하고 있어 모순의 "올바른 쪽"이었지만, "베이크"의 정의가 명시되지 않았음. Epic 노이즈 블로그(연산을 정적 텍스처로 대체), Nanite 콘텐츠 문서는 검토 측 제시 URL로 기록(발췌 미확보) | Q4 권장 앞에 "베이크 = 런타임 생성·변위 평가의 추가 비용 제거, 런타임 0 아님" 정의를 추가하고, 텍스처 베이크와 지오메트리 베이크에 남는 비용을 따로 기록 |
| (중점 확인) | 부분 | 검토 측: 5.8 상태 판정은 오류 아님, 단 프랑스어 색인 URL `5-7` 메타데이터 불일치. Lumen Lite 공식 명칭은 현행 Performance Guide의 "Lumen Lite" 절로 확인 | §6 3번(Lumen Lite 명칭)을 "공식 문서 용어"로 갱신하되 페이지 버전 `[미확인]` 유지. 메타데이터 불일치를 §6 19번으로 기록. 그 외 상태 설명은 유지 |
