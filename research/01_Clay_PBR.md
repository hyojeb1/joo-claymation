# 01. Clay PBR Material — UE 5.8 점토(클레이메이션) 재질 조사

작성: Agent A / 조사일 2026-11-23 / 개정 r2 (Codex 교차검증 반영, 8절 참조) / Research Only

> **검증 방식 고지**: dev.epicgames.com 문서는 직접 HTTP fetch 시 Cloudflare 챌린지로 차단되어 전문을 읽지 못했다. 이 문서의 `[확인: URL]`은 **검색 엔진이 해당 URL에서 발췌·요약한 내용**으로 확인한 것이며, 버전 없는 Epic URL은 최신(5.8/5.9) 문서로 바뀔 수 있다. 포럼 답변은 `[확인(포럼)]`으로 따로 표시했다. 전문 열람이나 에디터 실행으로 확인한 항목은 없다.

---

## 요약

1. **UE 5.8 존재**: 5.8 정식 출시와 5.8.1 핫픽스가 있다 [확인: https://forums.unrealengine.com/t/unreal-engine-5-8-released/2729274]. 릴리스 노트 검색 발췌에 나온 Substrate 관련 신규 항목은 **Substrate Toon Shading(Experimental)** 과 **X-Rite AxF 임포트**다 [확인(검색 발췌): https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes]. 릴리스 노트 전문은 열람하지 못했으므로 그 밖의 소규모 Substrate 변경 유무는 [미확인].
2. **Substrate 기본값**: 5.7에서 Production Ready 및 신규 프로젝트 기본 활성 [확인: https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-7-release-notes]. 5.8에서 이 기본값이 유지되는지는 **5.7 근거로부터의 추론** [버전차: 5.7 릴리스 노트] / [미확인: 5.8 설정 직접 확인].
3. 레거시 Shading Model(Default Lit 등) 입력으로 만든 머티리얼은 Substrate 프로젝트에서 **컴파일 시 Substrate로 변환**되어 동작한다. 명시적 변환은 단방향이다 [확인: Substrate Overview].
4. **Plasticine 조성**: 오일/왁스 + 고농도 광물 필러 + 안료로 된 유전체 [확인: 특허·Wikipedia]. 측정된 광학 계수는 찾지 못했다. "약한 SSS로 충분할 수 있다"는 것은 **작업 가설**이며 실물 역광 사진과 렌더 비교로 판단해야 한다 [추정].
5. **기본안**: SSS와 형상 변위 없이 **Base Color·Roughness·Normal**만 먼저 조정하고, SSS 필요성은 비교 평가로 정한다. 달성 비율 같은 수치는 근거가 없어 제시하지 않는다.
6. **권장 구성(작업 가설)**: 배경·소품은 Default Lit(SSS 없음)으로 하고, 캐릭터는 Default Lit 또는 **Wrap 계열 SSS**(레거시 `Subsurface` ↔ Substrate SSS Type `Wrap`)로 한다. `Subsurface Profile`(Profile 기반 Diffusion)은 비용과 아트 효과를 봐서 히어로 에셋에만 쓰자는 **성능·아트 가설**이다. 호환성 제약 때문이 아니다.
7. **Blendable GBuffer(신규 프로젝트 기본) 주의**: 이 포맷에서는 픽셀마다 레거시 Shading Model 하나에 대응하는 기능 하나로 강제된다 [확인: Substrate Overview]. 제한되는 것은 **Profile 없이 픽셀별 MFP로 동작하는 Diffusion SSS**이며, **Profile 기반 SSS와 Wrap은 별도 경로로 지원**된다고 보고된다 [확인(포럼): Epic 개발자 답변, 리뷰어 전문 확인 / 본 에이전트는 검색 발췌로 부분 확인]. 포럼 답변에 엔진 패치 버전 명시가 없으므로 5.8 동작은 에디터 검증이 필요하다.
8. **재사용 구조**: Master Material 1~2개 + Material Function(색 변동·거칠기 변동·지문) + Material Instance. Material Layers는 Substrate와 함께 쓸 경우 Experimental이므로 소규모 팀에는 비권장.

---

## 1. UE 5.8의 Substrate 상태와 레거시 Shading Model 관계

| 항목 | 내용 | 상태 |
|---|---|---|
| UE 5.8 / 5.8.1 실재 | 출시 공지 확인 | [확인: https://forums.unrealengine.com/t/unreal-engine-5-8-released/2729274] |
| Substrate Production Ready / 신규 프로젝트 기본 활성 | 5.7에서 선언 | [확인: https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-7-release-notes] |
| 5.8에서 기본값 변경 여부 | 변경했다는 근거를 찾지 못함 | [버전차: 5.7] / [미확인: 5.8] |
| 기존 프로젝트 업그레이드 | 5.7 이후로 올린 기존 프로젝트는 비-Substrate 경로를 유지하며 Project Settings > Rendering에서 opt-in | [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-substrate-materials-in-unreal-engine] |
| 레거시 머티리얼 | 노드는 자동 변환되지 않고 **컴파일 시** Substrate로 변환 | [확인: 위 Overview] |
| 명시적 변환 | 영구·단방향. 변환하면 Slab이 생성되어 루트의 **Front Material**에 연결되고 레거시 입력이 Slab으로 배선됨. Substrate를 끄면 Substrate 머티리얼은 검게 렌더 | [확인: 위 Overview] |
| GBuffer 포맷 | `Substrate GBuffer Format`. 신규 프로젝트 = **Blendable**(성능 우선, 60Hz 타깃), Automotive/Architectural 템플릿 = **Adaptive**(품질 우선, Overview 기준 쿠킹 약 15% 증가, DBuffer 데칼만) | [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-with-substrate-gbuffer-formats] |
| Adaptive의 플랫폼 조건 | Adaptive를 선택해도 **지원 플랫폼(SM6 등)에서만** Adaptive로 동작. SM5 등 다른 플랫폼은 단순화된 머티리얼로 Blendable 실행 | [확인: GBuffer 문서·Overview] |
| Blendable 동작 | 최종 머티리얼이 픽셀당 기능 하나(레거시 Shading Model 하나 상당)로 강제됨. Profile 없는 SSS는 Slab의 DiffuseAlbedo와 SSS MFP로 결정되고 블렌딩 가능. Profile은 블렌딩 불가 | [확인: Overview(검색 발췌)] |
| Blendable 제한 기능 | colored specular, MFP 기반 SSS(Profile 없는 per-pixel Diffusion), Glint, layering 등이 비지원이거나 근사됨(F90 비활성, Specular profile 근사 등) | [확인(포럼): https://forums.unrealengine.com/t/substrate-second-roughness-leads-to-no-visual-change-when-using-the-blendable-gbuffer-format/2719356 — 버전 미명시] |
| 5.8 Substrate Toon Shading | Experimental. Toon BSDF와 Toon Profile 존재 | [확인: https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionSubstrateToon-?application_version=5.8 (리뷰어 제시, 본 에이전트는 검색 발췌로 Experimental만 확인)] |
| Toon의 렌더 경로 지원 범위 | Blendable 기반, Lumen GI 지원, Forward 미지원이라는 내용은 **2차 기사·검색 요약** 출처 | [미확인: 공식 지원표 미확인] (2차: https://www.cgchannel.com/?p=176531) |

**클레이 프로젝트 시사점**
- 신규 5.8 프로젝트는 Substrate가 켜져 있다고 가정하되, 실제 상태는 테스트 1번으로 확인한다. 레거시 입력(Default Lit/Subsurface)으로 작성해도 컴파일 시 변환되므로, 레거시 입력 작성이 학습 비용이 가장 낮은 출발점이다. 다만 이것은 **레거시 입력 호환성**에 대한 이야기일 뿐이다. 변환한다고 GBuffer 포맷 제약이 풀리지는 않는다.
- Substrate Toon Shading은 NPR 방향이라 이 프로젝트(PBR 기반 클레이)의 주 경로로는 부적합하다. Experimental이므로 채택하지 않는 것을 권한다.

---

## 2. 질문별 답

### Q1. 실제 점토(Plasticine)의 광학적 특성

조성 사실:
- 유성 점토(Plasticine)는 **탄화수소 오일 또는 왁스 + 고농도 광물 필러**로 구성된다 [확인: https://patents.google.com/patent/US11274193B2/en]. 필러는 자료에 따라 초크(탄산칼슘), 점토광물 등이며 정확한 배합은 영업비밀이다 [확인: https://en.wikipedia.org/wiki/Modelling_clay, https://cameo.mfa.org/wiki/Plasticine].
- 물이 없어 건조·경화·수축하지 않는다 [확인: https://en.wikipedia.org/wiki/Modelling_clay].
- 왁스는 SSS 재질로 연구된다 [확인: https://www.cs.cornell.edu/courses/cs667/2005sp/readings/jensen01.pdf]. 화면에 보이는 SSS의 정도는 산란 계수뿐 아니라 흡수, 위상함수(비등방성), 물체 크기, 픽셀 크기에 따라 달라진다(같은 논문의 모델 구성). **Plasticine 자체의 산란·흡수 계수 측정 자료는 찾지 못함** [미확인].

광학 특성 작업 가설(모두 [추정], 실물 사진 비교로 검증할 것):

| 특성 | 가설 | PBR 대응 |
|---|---|---|
| 유전체 | 금속 성분 없음 | `Metallic` = 0 |
| 반사율 | 일반 유전체 수준 | `Specular` = 0.5 기본값 (Epic 문서: 0.5 ≈ 4%, 대부분 재질에 정확) [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine] |
| 산란 | 필러 때문에 산란이 강할 가능성. 밝은 색 점토는 SSS가 눈에 띌 수 있고 어두운 색은 흡수로 약할 가능성. **SSS가 어디서 보이는지는 실물 두께별 역광 사진으로 판단** | Base Color + (선택) Wrap SSS |
| 표면 광택 | 오일 성분과 손으로 문지른 면은 반광택, 눌린 홈·먼지 묻은 곳은 무광. 거칠기가 국부적으로 크게 변함 | `Roughness` 변동 |
| 미세 형상 | 지문, 도구 자국, 이음매, 눌림, 먼지·보풀 | Normal(Agent B 범위), Roughness 마스크 |
| 색 | 안료 혼합이 불완전해 생기는 얼룩, 다른 색 점토가 묻는 오염 | Base Color 저주파 변동 + 오염 마스크 |
| 손자국 | Aardman 스타일은 보이는 불완전함과 손길을 지우지 않음 [확인: https://awn.com/animationworld/aardman-50-inside-clay-felt-and-fingerprints (도입부만)] | 지문·자국을 의도적으로 노출 |

### Q2. Plasticine vs 일반 점토 차이

| 구분 | Plasticine(유성) | 수성 점토(도자기/에어드라이) | 폴리머 클레이(PVC) |
|---|---|---|---|
| 조성 | 오일/왁스 + 광물 필러 [확인: 특허·Wikipedia] | 점토광물 + 물 | PVC + 가소제, 점토광물 거의 없음 [확인: https://en.wikipedia.org/wiki/Modelling_clay] |
| 경화 | 안 함 | 건조/소성 | 오븐 경화, 수축 거의 없음 |
| 표면 | 반광택, 손때 광택, 먼지·보풀 부착 [추정] | 건조 시 매우 무광·분필질, 다공성 [추정] | 경화 후 균일한 표면, 반투명 계열 제품 존재 [추정] |
| PBR 차이 | Roughness 변동 큼, 약한 SSS 가능성 | Roughness 높고 균일, SSS 사실상 불필요 [추정] | Roughness 균일 [추정] |

**Newplast(Aardman 사용 점토)**: HUE 공식 FAQ에 따르면 HUE가 Newclay Products 자산을 인수했고, 원 소유주에게 배합을 전수받아 **HUE Clay**로 재생산한다. 재질은 **오일 기반, 물이 없어 건조·경화되지 않는(non-drying/non-setting)** 재사용 모델링 점토다 [확인: https://huehd.com/ufaqs/newplast/ (제조사 자체 주장)]. 2023년 공장 폐쇄에 따른 공급 우려는 별개의 사건이다 [확인: https://animationmagazine.net/2023/11/aardman-animations-studio-is-running-out-of-plasticine]. 일부 2차 기사의 "air-drying" 서술은 위 1차 자료와 맞지 않는다.

**게임 적용**: 캐릭터는 Plasticine 특성(반광택, 큰 광택 변동)으로, 유적·바위 배경은 건조 점토 특성(무광, 균일)으로 잡는다. 둘은 **같은 마스터 머티리얼의 파라미터 프리셋 차이**로 처리할 수 있다 [추정].

### Q3. 클레이메이션 재질에 SSS가 실제로 필요한가

결론: **필수라고 볼 근거는 없다. 비교 평가 후 캐릭터에만 선택적으로 적용하는 것을 작업 가설로 둔다** [추정].

- 근거 1(물리): 조성상 산란이 강할 가능성은 있으나 측정 자료가 없다. 필요 여부는 실물 역광 사진과 같은 크기의 렌더를 비교해 판단한다(6절 테스트 3).
- 근거 2(포맷): Blendable GBuffer에서는 **Profile 없는 per-pixel MFP Diffusion**이 제한된다. 반면 **Profile 기반 SSS(`Subsurface Profile` 상당)와 Wrap(`Subsurface` 상당)** 은 별도 지원 경로라고 Epic 개발자가 답했다 [확인(포럼): https://forums.unrealengine.com/t/sss-controls-do-nothing-in-basic-substrate-bsdf/2838173 — 리뷰어가 2026-09 개발자 답변 전문 확인, 본 에이전트는 검색 발췌로 "Profile은 픽셀별 적용·블렌딩 불가, 무 Profile은 DiffuseAlbedo+SSS MFP로 결정"(Overview)까지 확인]. 같은 답변에 따르면 Wrap을 쓸 때는 MFP 컨트롤을 조정해야 하며, MFP는 Subsurface Color와 의미가 달라 입력을 그대로 다시 연결할 수 없다.
- 근거 3(비용): `Subsurface Profile`은 화면공간 기반이고 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/subsurface-profile-shading-model-in-unreal-engine], 레거시 `Subsurface`는 더 저렴하고 품질이 낮다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/shading-models-in-unreal-engine].

SSS 방식별 정리:

| 방식 | 레거시 | Substrate SSS Type | Blendable에서 | 비용 성격 [추정] | 점토 적합도 |
|---|---|---|---|---|---|
| 없음 | `Default Lit` | `None` | 지원 | 최저 | 배경·소품·대부분 캐릭터 ◎ |
| 랩 조명 근사 | `Subsurface` | **`Wrap`** | 지원 경로(포럼) | 추가 화면 패스 없음 | 캐릭터 ○ (기본 권장) |
| 얇은 양면 투과 | `Two-Sided Foliage` | `Two-Sided Wrap` | — | — | 잎·천 등 얇은 면용. **닫힌 점토 메시에는 부적합** |
| Profile 확산 | `Subsurface Profile` | `Diffusion Profile` | 지원 경로(포럼) | 화면공간 SSS 패스 추가 | 히어로 클로즈업 △ (성능·아트 판단) |
| MFP 확산(Profile 없음) | — | `Diffusion` | **제한** | 화면공간 패스 | Adaptive 지원 플랫폼에서만 검토 |
| 볼륨 | — | `Simple Volume` | — | — | 점토에는 불필요 |

- 열거값 출처: `EMaterialSubSurfaceType` [확인: https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EMaterialSubSurfaceType?application_version=5.8]. 열거값이 존재한다고 해서 모든 조합이 렌더 지원되는 것은 아니다.
- Diffusion 계열은 비-Opaque 블렌드 모드에서 Wrap으로 폴백된다. Diffusion Profile은 Slab과 머티리얼 양쪽에 지정해야 한다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MaterialExpressionSubstrateSlabBSDF].
- Wrap ↔ `Subsurface`, Two-Sided Wrap ↔ `Two-Sided Foliage` 대응은 Overview의 레거시 대응 설명에 근거한다 [확인: Overview, 리뷰어 제시. 본 에이전트 검색 발췌로는 직접 확인 못 함].
- 이전 판의 "Slab의 `Use Subsurface Diffusion` 체크 해제 시 Wrap 유사 동작"은 SSS Type 열거형 도입 전의 **구버전 UI 설명**일 가능성이 있다. 원 답변의 날짜와 버전을 확보하지 못했으므로 [미확인: 구버전 참고]로 내린다.

### Q4. Base Color/Roughness/Normal만 쓰는 기본안의 표현 한계

> 범위 한정: 여기서 "기본안"은 **SSS와 형상 변위(WPO/Displacement) 없이 Default Lit의 Base Color·Roughness·Normal(+AO)만 쓰는 구성**이다. SSS도 물리 기반 광수송에 포함되고 WPO는 형상 수단이므로, 이 둘을 추가해도 PBR을 버리는 것이 아니다.

기본안으로 가능한 것 [추정]:
- 반광택과 국부 광택 변화(Roughness 변동)
- 지문·도구 자국(Normal/Height, Agent B)과 홈 안쪽 무광화(Roughness 마스크)
- 색 얼룩·혼색·오염(Base Color 변동)
- 프레임별 표면 변화("boiling")는 파라미터 변화로 처리(Agent D 범위)

기본안의 한계와 보완 수단:

| 한계 | 보완 수단 | 성격 |
|---|---|---|
| 밝은 점토 얇은 부위의 빛 번짐 | Wrap SSS | 물리 기반 확장 |
| 부드러운 터미네이터 | Wrap SSS 또는 라이팅(큰 Source Radius, Agent E) | 물리 기반 |
| 실루엣 요철 | WPO/변위(Agent C) | 형상 |
| 역광 가장자리 발광 느낌 | Emissive·Fresnel 트릭 | **비물리 아트 보정**(별도 표시, 최소 사용) |
| 홈 차폐 | 베이크 AO 텍스처 / 지오메트리 차폐 / Normal 디테일은 서로 다른 것으로 구분 | 아래 Lumen AO 조건 참조 |

**Lumen에서 Material AO**: 커뮤니티 보고에 따르면 Lumen에서 머티리얼 `Ambient Occlusion` 입력이 동작하려면 Project Settings의 **`Allow Static Lighting`을 꺼야** 한다 [확인(포럼): https://forums.unrealengine.com/t/does-lumen-use-ao-in-the-material-anymore/1175157]. 리뷰어는 공식 Lumen 문서에서 이 조건을 확인했다고 보고했다 [https://dev.epicgames.com/documentation/unreal-engine/lumen-global-illumination-and-reflections-in-unreal-engine] (본 에이전트의 검색 발췌에서는 공식 문장 미확인). Lumen이 노멀 맵의 미세 지문 홈을 기하학적 홈처럼 차폐하는 것은 보장되지 않는다 [추정]. AO 입력 전후 비교로 검증한다(테스트 8).

### Q5. 실시간 게임에서 가장 효율적인 구성 (작업 가설)

| 대상 | Shading | SSS | 텍스처 | 비고 |
|---|---|---|---|---|
| 배경(바위·유적·지면) | Default Lit | 없음 | 타일 디테일 노멀 + 저주파 노이즈 마스크(베이크) | 인스턴스로 색만 변경 |
| 소품 | Default Lit | 없음 | 공용 지문 Detail Normal + Roughness 변동 | |
| 캐릭터(일반) | Default Lit 또는 Subsurface(Wrap) | 선택 | 고유 BaseColor + 공용 지문 | 비교 평가 후 결정 |
| 캐릭터(히어로 컷신) | Subsurface Profile(Diffusion Profile) | 선택 | 동일 | Blendable에서도 Profile 경로는 지원 보고. 비용·아트 판단 |

- 텍스처 샘플 최소화 예: 채널 팩 텍스처 1장(R=지문 Height/AO, G=광택 노이즈, B=색 얼룩 노이즈, A=도구 자국 마스크) + 공용 지문 Normal 1장 + 에셋 고유 BaseColor [추정: 일반적 최적화 관행].
- Profile 없는 MFP Diffusion이나 colored specular 같은 Adaptive 전용 기능이 필요하면, **목표 플랫폼이 Adaptive를 지원하는지 먼저 확인**한다. 미지원 플랫폼에서는 Blendable로 폴백된다 [확인: GBuffer 문서].
- 사용되는 Static 파라미터 조합마다 셰이더가 컴파일되므로 static 파라미터와 실제 사용 조합 수를 줄인다 [확인: https://dev.epicgames.com/documentation/unreal-engine/instanced-materials-in-unreal-engine].

---

## 3. 기능별 정리

- **Default Lit**: 레거시 표준. Substrate 프로젝트에서는 컴파일 시 Slab으로 변환된다 [확인: Overview].
- **Subsurface / Subsurface Profile**: Q3 참조. `Subsurface Profile`의 Metallic 입력 사용 가능 여부는 Epic 문서 사이에 서술이 상충한다 [미확인: 4.26/4.27 문서 혼재]. 점토는 Metallic=0이라 실무 영향은 없다.
- **Base Color Variation**: Base Color는 채널별 0~1로 클램프된다 [확인: PBR 문서]. 저주파·중주파 노이즈로 Hue/Value를 미세하게 이동시킨다(폭은 [추정]).
- **Roughness Variation**: 표면 변동은 Specular가 아니라 Roughness로 넣는다 [확인: https://dev.epicgames.com/documentation/ja-jp/unreal-engine/physically-based-materials-in-unreal-engine]. 시작값 예: 기본 0.55~0.65, 손때 광택 0.35~0.45, 홈/먼지 0.75~0.9 [추정: 튜닝 출발점].
- **Specular**: 0.5 고정을 권장한다 [확인: PBR 문서]. 홈 안쪽 spec occlusion 용도의 미세 감쇠는 문서 권고와 일부 상충하므로 선택 사항으로 둔다 [추정].
- **Micro Surface Detail**: Agent B 문서를 참조한다. 노멀 강도와 Roughness 마스크를 같은 Height 소스에서 파생시킨다.
- **Material Functions**: 지문, 색 변동, 거칠기 변동을 MF로 분리한다 [추정: 구조 제안].
- **Material Instances**: MIC는 런타임 전에 계산되고, MID는 런타임에 편집할 수 있다 [확인: instanced materials 문서].
- **Material Layers**: 레이어별로 Material Layer Blend를 지정하며 `BlendMaterialAttributes` 기반이다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-layers-in-unreal-engine]. Substrate 레이어 지원은 Experimental 설정이고 업그레이드는 단방향이다. Substrate의 파라미터 블렌딩은 Material Layers UI에서 쓸 수 없다 [확인: Overview]. → 비권장, MF + `Lerp`로 대체한다.

---

## 4. Material Graph / 노드 구성 제안

### 4.1 Material Function

```
MF_Clay_ColorVariation (입력: BaseTint[V3], VariationAmount[S], UVScale[S], MaskTex[T2D], SmudgeColor[V3])
  TextureCoordinate ─ Multiply(UVScale) ─ TextureSample(MaskTex) ─┬─ .B ─┐
                                                                 │      ├─ Lerp(A=BaseTint, B=BaseTint*(1-VariationAmount)) ─┐
                                                                 └─ .A (Smudge) ────────────────────── Lerp(prev, SmudgeColor) ─▶ BaseColorOut

MF_Clay_RoughnessVariation (입력: RoughBase, RoughPolished, RoughCavity, PolishMask, FingerprintHeight)
  Lerp(A=RoughBase, B=RoughPolished, Alpha=PolishMask)
  FingerprintHeight ─ OneMinus ─ Power(2) ─▶ Lerp(A=prev, B=RoughCavity) ─ Clamp(0.05,1) ─▶ RoughnessOut

MF_Clay_Fingerprint  (Agent B 문서의 그래프 재사용; 출력: NormalOut, HeightOut)
```

### 4.2 Master Material — 레거시 입력 (권장 출발점)

**안 A: 마스터 2개 (가장 단순, 권장)**
```
M_Clay_Opaque   [Shading Model = Default Lit]   → 배경·소품·일반 캐릭터
M_Clay_Wrap     [Shading Model = Subsurface]    → SSS가 필요한 캐릭터
```
**안 B: 마스터 1개 + From Material Expression**
```
M_Clay_Master  [Details > Shading Model = From Material Expression]   ← 이 설정이 없으면 분기가 동작하지 않음

  ShadingModel(노드, Default Lit) ─┐
                                   ├─ StaticSwitchParameter "UseWrapSSS" (True=Subsurface) ─▶ 루트 Shading Model 핀
  ShadingModel(노드, Subsurface)  ─┘
```
- `From Material Expression`을 설정하고 `Shading Model` 노드를 루트의 Shading Model 핀에 연결하는 방식이다. 이 분기에 Static Switch(Parameter)를 쓸 수 있다 [확인: https://dev.epicgames.com/documentation/unreal-engine/from-material-expression-shading-model-in-unreal-engine].
- 인스턴스에서만 From Material Expression을 지정하면 부모 머티리얼이 이를 쓰지 않는 한 조용히 실패한다 [확인: 같은 문서].
- **Substrate 활성 프로젝트에서 이 구성이 레거시 입력 변환을 거쳐 기대대로 동작하는지는 별도 검증 대상이다** [미확인] (테스트 2).

공통 입력 배선(안 A/B 동일):
```
 BaseTint ─▶ MF_Clay_ColorVariation ──────────────────────────▶ Base Color
 Constant(0) ──────────────────────────────────────────────────▶ Metallic
 Param Specular(0.5) ──────────────────────────────────────────▶ Specular
 MF_Clay_Fingerprint.HeightOut ─▶ MF_Clay_RoughnessVariation ──▶ Roughness
 MF_Clay_Fingerprint.NormalOut ─ BlendAngleCorrectedNormals(BaseNormal) ─▶ Normal
 Param AOTex ──────────────────────────────────────────────────▶ Ambient Occlusion  (Lumen: Allow Static Lighting 꺼야 반영, 4절 Q4)
 (Subsurface일 때) SSSColor ─▶ Subsurface Color ; SSSOpacity ─▶ Opacity   // 레거시 의미: 산란 색/강도
```

### 4.3 Substrate 네이티브로 작성할 경우 (선택)

```
Substrate Slab BSDF
  Diffuse Albedo   ◀ MF_Clay_ColorVariation
  F0               ◀ Constant3(0.04)            // Specular 0.5 상당 [추정]
  Roughness        ◀ MF_Clay_RoughnessVariation
  Normal           ◀ MF_Clay_Fingerprint + BlendAngleCorrectedNormals
  SSS Type         = None (배경) | Wrap (캐릭터) | Diffusion Profile (히어로; Slab·머티리얼 양쪽에 Profile 지정)
  SSS MFP          ◀ Substrate Transmittance-To-MeanFreePath
                        TransmittanceColor ◀ Param "TargetTransmittanceColor"  // 표면에 수직으로 볼 때의 투과색
                        Thickness          ◀ Param "ReferenceThicknessCm"      // 레이어 두께, 단위 cm
  SSS MFP Scale    ◀ Param "MFPScale"
        │
        ▼
  Material Root ── Front Material          // Slab 출력을 루트의 Front Material에 직접 연결
```
- Slab 같은 BSDF와 Operator는 루트의 **Front Material**에 연결한다 [확인: GBuffer 프로그래밍 문서, Overview].
- `Substrate Transmittance-To-MeanFreePath`: `Thickness`는 cm 단위 레이어 두께, `TransmittanceColor`는 표면에 수직으로 볼 때의 투과색이다 [확인: https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionSubstrateTran-?lang=en-US]. MFP는 색이 아니라 **거리**이며 비선형으로 동작한다 [확인(포럼)].
- **레거시 `Subsurface Color`와 `TargetTransmittanceColor`는 의미가 다르다.** 같은 색을 넣어도 4.2 경로와 같은 외관이 나온다는 보장이 없으므로 **두 경로는 따로 튜닝**한다. 검정·흰색에 가까운 색의 결과도 테스트한다(테스트 4).
- 대안: 레거시 입력을 받는 BSDF 노드인 **`Substrate Shading Models`**(UMaterialExpressionSubstrateShadingModels, BaseColor·Specular·ShadingModel 등 입력)를 써서 레거시 파라미터화로 BSDF를 만든 뒤 Front Material에 연결할 수도 있다 [확인: https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionSubstrateShad-]. 이 노드는 Slab 출력을 중계하는 노드가 **아니다**.

**권장**: 4.2 안 A(레거시 입력, 마스터 2개)로 시작한다. 레거시 입력은 Substrate on/off 양쪽에서 동작하고 팀 학습비용이 낮다 [추정]. GBuffer 포맷 제약은 이 선택과 무관하게 그대로 적용된다.

### 4.4 Material Instance 프리셋

```
M_Clay_Opaque
 ├─ MI_Clay_Prop (RoughBase 0.6)
 ├─ MI_Clay_Env_DryClay (RoughBase 0.8, RoughPolished 0.7, FingerprintStrength 0.3)
 └─ MI_Clay_Character_Opaque (RoughBase 0.55, RoughPolished 0.38)
M_Clay_Wrap
 └─ MI_Clay_Character_Wrap → MI_Char_Fox_Orange …
```
- 공식 권고는 static 파라미터 수와 **실제 사용되는 조합 수**를 줄이라는 것이다 [확인: instanced materials 문서].
- "마스터당 Static Switch 2~3개 이내"는 Epic 권고가 아니라 **프로젝트 내부 초기 예산**이다 [추정: 프로젝트 내부 설계 목표].

---

## 5. 성능 / 한계

- 성능 수치는 모두 측정하지 않았다 → 이하 [추정].
  - Default Lit + 텍스처 3~4샘플: 일반 PBR 머티리얼과 같은 수준.
  - Wrap(레거시 Subsurface): 픽셀 셰이딩 비용이 소폭 늘고, 별도 화면공간 패스는 없다.
  - Subsurface Profile/Diffusion: 화면공간 SSS 패스가 추가되고, 화면 점유율이 클수록 비용이 늘 것이다.
- SSS 관련 CVar:
  - `r.SSS.Scale`: 효과의 **스케일/세기** 조정, 0이면 비활성. 품질 조절 용도가 아님 [확인: https://dev.epicgames.com/documentation/ko-kr/unreal-engine/subsurface-profile-shading-model-in-unreal-engine].
  - `r.SSS.SampleSet`: 샘플 수를 줄이면 빨라지고 품질이 떨어진다. 이것이 **품질/비용** 조절 [확인: 같은 문서].
  - `r.SSS.Quality`: Epic 공식 Slay 샘플 문서에 사용 예가 있음 [확인: https://dev.epicgames.com/documentation/ko-kr/unreal-engine/slay-sample-project-for-unreal-engine (리뷰어 제시)]. 5.8 기본값과 허용 범위는 [미확인] (서드파티 참고: https://indxzero.github.io/ue544cvarwiki/articles/r.sss.quality).
- Blendable GBuffer: per-pixel MFP Diffusion, colored specular, Glint, layering이 제한된다 [확인(포럼), 버전 미명시]. Adaptive는 **지원 플랫폼에서만** 동작하고, Overview 기준 쿠킹이 약 15% 늘어난다(프로젝트 실측치 아님). 런타임 비용 증가는 [추정].
- Substrate Material Layers는 Experimental이다 [확인: Overview].
- Lumen과 SSS 재질의 GI 상호작용 품질은 [미확인].

---

## 6. 기술 검증 테스트 제안

1. **Substrate 기본값 확인**: UE 5.8.1로 빈 신규 프로젝트를 만들고 Substrate 활성 여부와 `Substrate GBuffer Format` 값(및 대응 CVar)을 기록한다.
2. **레거시 입력 / From Material Expression 동작**: 4.2 안 A와 안 B를 Substrate on/off 프로젝트에서 렌더해 비교한다. 안 B의 Static Switch 분기가 Substrate 변환 후에도 유지되는지 확인한다.
3. **실물 대비 SSS 필요성**: 실제 점토 구체·얇은 판(2/5/10mm) 역광 사진과, 같은 크기의 렌더(None / Wrap / Diffusion Profile)를 비교한다. 흰·살색·주황·검정 4색을 Blendable과 Adaptive(지원 플랫폼) 각각에서 렌더하고 `stat gpu`·`ProfileGPU`로 SSS 패스 시간을 기록한다.
4. **MFP 경로 튜닝**: Blendable에서 Wrap + `Transmittance-To-MeanFreePath`(TargetTransmittanceColor·ReferenceThicknessCm 스윕)의 반응을 확인한다. 레거시 Subsurface Color 경로와 외관을 맞추는 데 필요한 값을 기록한다.
5. **Roughness 변동 지각 테스트**: 변동 폭(±0.05 / ±0.15 / ±0.25)별로 내부 블라인드 평가를 한다.
6. **퍼뮤테이션 수**: MI 프리셋 구성 후 셰이더 컴파일 수와 쿠킹 시간을 측정한다.
7. **목표 플랫폼별 GBuffer 실제 포맷**: Adaptive 설정 시 각 타깃에서 실제 사용되는 포맷을 확인한다.
8. **Lumen Material AO**: `Allow Static Lighting` on/off에 따라 AO 텍스처 입력 전후의 차이를 확인한다. 베이크 AO, 지오메트리 차폐, Normal 디테일 각각의 기여를 분리해 본다.

---

## 7. 검증 실패 / 미확인 항목

- **dev.epicgames.com 직접 fetch 실패**: Cloudflare 챌린지 때문이다(2026-11-23). WebFetch 도구가 없고 하위 에이전트가 금지되어 검색 발췌로만 확인했다. UE 5.8 릴리스 노트 전문은 열람하지 못했다.
- 5.8에서 Substrate 기본 활성과 Blendable 기본 포맷이 유지되는지 [버전차: 5.7].
- 레거시 단일 Shading Model 폴백 설정의 정확한 이름과 CVar(`r.Substrate.ProjectGBufferFormat`가 포럼에서 언급됨) [미확인].
- Blendable에서 Profile/Wrap 지원과 per-pixel MFP 제한: 포럼 답변의 엔진 버전이 명시되어 있지 않음 [미확인: 5.8 동작].
- Wrap↔Subsurface, Two-Sided Wrap↔Two-Sided Foliage 대응: 리뷰어가 Overview에서 확인했다고 보고했으나, 본 에이전트 검색 발췌에서는 직접 확인하지 못함.
- `Use Subsurface Diffusion` 체크박스의 현행(5.8) 존재 여부 [미확인].
- Toon Shading의 라이트/Lumen/Forward 지원표 [미확인: 2차 기사만].
- Lumen Material AO의 `Allow Static Lighting` 조건: 포럼으로 확인, 공식 문장은 본 에이전트 미확인.
- Plasticine 측정 광학 데이터(MFP, 산란/흡수 계수) [미확인].
- Subsurface Profile 문서 간 Metallic 입력 서술 상충 [미확인].
- `r.SSS.Quality`의 5.8 기본값과 범위 [미확인].
- Lumen과 SSS 재질의 상호작용 [미확인].
- 모든 수치형 권장값(Roughness 범위, 색 변동 폭 등) [추정].

---

## 8. 교차검증 반영 기록

출처: `research/_brief/REVIEW_codex.md` § 01_Clay_PBR. 재확인은 WebSearch로 했다(Epic 문서는 검색 발췌, fetch 불가).

| ID | 판정 | 재확인 내용 | 반영 |
|---|---|---|---|
| 01-01 | **반영** | `UMaterialExpressionSubstrateShadingModels`가 BaseColor·Specular·ShadingModel 입력을 받는 BSDF 파생 노드임을 API 검색 발췌로 확인. 변환 시 Slab→Front Material 연결도 Overview에서 확인 | 4.3 수정: Slab → 루트 Front Material. Substrate Shading Models는 별도 대안으로 기술 |
| 01-02 | **반영** | From Material Expression 문서에서 설정, Shading Model 노드, Static Switch 사용, 인스턴스 단독 지정 시 무동작을 확인 | 4.2를 안 A(마스터 2개)와 안 B(From Material Expression + Shading Model 노드 + StaticSwitchParameter)로 재작성. Substrate에서의 동작은 테스트 2로 |
| 01-03 | **반영** | Overview 발췌: Blendable은 픽셀당 레거시 Shading Model 하나 상당으로 강제, 무 Profile SSS는 DiffuseAlbedo+MFP로 결정, Profile은 블렌딩 불가. 개발자 답변 전문은 본 에이전트가 열람하지 못해 리뷰어 확인에 의존 | 요약 6·7, 1절 표, Q3 표, Q5, 5절 수정: per-pixel MFP Diffusion 제한과 Profile/Wrap 지원 경로를 구분. "자동 변환이 제약을 흡수" 문장 삭제. Profile 히어로 한정은 성능·아트 가설로 |
| 01-04 | **반영** | 5.7 포럼에서 Wrap/Two-Sided Wrap 동작 차이 보고 확인. 레거시 대응표 자체는 직접 발췌 확인 못 함 | Q3 표에서 행 분리, 점토 기본안은 Wrap만. 체크박스 설명은 [미확인: 구버전 참고]로 강등 |
| 01-05 | **반영** | TransmittanceToMFP API 발췌: Thickness(cm), TransmittanceColor(수직 투과색) 확인 | 4.3에 TargetTransmittanceColor / ReferenceThicknessCm / MFPScale 정의, 두 경로 별도 튜닝 명시, 테스트 4 추가 |
| 01-06 | **반영** | 특허는 조성만 다루고 광학 계수는 없음을 재확인 | "가장자리에서만" 단정을 삭제하고 작업 가설 + 실물 역광 비교로 변경 |
| 01-07 | **반영** | 근거 없음에 동의 | "80~90%" 삭제 |
| 01-08 | **반영** | 동의 | Q4를 "SSS·변위 없는 기본안의 한계"로 한정. Emissive는 비물리 아트 보정으로 따로 표시 |
| 01-09 | **반영** | GBuffer 문서 발췌: SM5 등은 Blendable로 실행 | Adaptive 관련 서술에 플랫폼 조건 추가, 테스트 7 추가 |
| 01-10 | **반영** | 5.8 출시 공지는 확인. 릴리스 노트 전문은 미열람 | 요약 1·2에 근거 버전과 [미확인] 유지. Toon의 Forward 미지원은 2차 출처로 강등 |
| 01-11 | **부분 반영** | 포럼 다수에서 `Allow Static Lighting` 비활성 조건 확인. 공식 문서 문장은 본 에이전트 검색 발췌에서 찾지 못함 | 조건을 명시하되 근거 등급은 포럼으로 표기하고, 공식 확인은 리뷰어 보고로 병기. 테스트 8 추가 |
| 01-12 | **반영** | 공식 권고에 정량 상한이 없음 | 4.4에서 "2~3개"를 프로젝트 내부 예산 [추정]으로 분리 |
| 01-13 | **반영** | 같은 문서 발췌에서 Scale=세기, SampleSet=품질/비용 확인 | 5절 수정, 직접 URL 추가. Quality는 Slay 샘플 사용 예(리뷰어 제시)와 함께 기본값 미확인 유지 |
| 01-14 | **반영** | HUE FAQ: Newclay 인수, oil-based·non-drying·non-setting 확인 | Q2 정정, 1차 자료 인용, 공급 이슈와 분리 |

기각한 항목은 없다. 01-03·01-04·01-10·01-11·01-13의 일부 근거는 리뷰어가 전문을 확인했다고 보고했으나 본 에이전트는 검색 발췌로만 부분 확인했다. 해당 부분에는 출처 등급을 그대로 표기했다.
