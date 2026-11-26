# Codex 독립 교차검증 리뷰

> **판독 기준:** 아래 개별 지적과 행 번호는 각 문서를 처음 검토한 시점의 원문 기준이다. 검토 도중 다른 작업자가 원문을 개정한 것을 확인했다. 이미 수정된 지적을 현행 결함으로 오인하지 않도록, 문서 끝의 **검토 후 개정본 확인**을 함께 읽어야 한다. 이 리뷰어가 쓴 파일은 `research/_brief/REVIEW_codex.md`뿐이다.

## 01_Clay_PBR

검토일: 2026-11-23. 대상: `research/01_Clay_PBR.md` 1~239행. 원문 수정·코드 작성·설치·Unreal 실행 없이 웹 검색, 공식 API 문서 및 Epic 개발자 답변을 대조했다. 아래 행 번호는 검토 시점 원문 기준이다.

판정: **수정 필요**. 특히 4.2/4.3 그래프와 Blendable GBuffer의 SSS 제한 해석을 수정해야 한다. `[추정]` 표시는 검증 여부를 구분하는 데 유용하지만, 재현 불가능한 그래프나 인용 범위를 넘는 결론을 정당화하지는 않는다.

### 01-01. Slab 뒤에 연결하는 출력 노드가 잘못됨

- **심각도: 높음**
- **위치:** 4.3, 178~185행, 특히 `→ Substrate Shading Model 출력 → Front Material`.
- **문제:** `Substrate Shading Models`는 레거시 입력을 받는 별도의 BSDF 생성 노드다. Slab 결과를 받아 출력하는 필수 중계 노드가 아니다. 공식 표시 이름도 복수형 `Substrate Shading Models`다. 현재 화살표대로 Slab을 이 노드에 통과시키는 그래프는 재현할 수 없다.
- **근거 URL:** [공식 UMaterialExpressionSubstrateShadingModels API](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionSubstrateShad-) — 5.8로 표시된 API에서 BaseColor·Specular·ShadingModel 등 입력과 BSDF 상속 확인. [GBuffer 프로그래밍 문서](https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-with-substrate-gbuffer-formats) — Slabs/Operators를 Front Material에 연결한다고 명시.
- **수정 제안:** `Substrate Slab BSDF → Material Root의 Front Material`로 수정한다. 레거시 호환 노드를 설명하려면 별도 대안으로 실제 이름과 입력을 제시한다.

### 01-02. Static Switch로 Shading Model을 바꾸는 데 필요한 설정·연결 누락

- **심각도: 높음**
- **위치:** 4.2, 163~171행 및 4.4, 194~197행.
- **문제:** 머티리얼 속성을 `Default Lit`으로 둔 상태에서는 `UseWrapSSS`라는 Static Switch만 추가해 `Subsurface`로 전환할 수 없다. 제안에는 Shading Model 입력으로 연결되는 분기 자체가 없으므로 캐릭터 프리셋을 켜도 서술한 동작이 성립하지 않는다.
- **근거 URL:** [공식 From Material Expression 설명](https://dev.epicgames.com/documentation/ko-kr/unreal-engine/from-material-expression-shading-model-in-unreal-engine) — 검색 색인에서 5.8 표시, `From Material Expression` 설정과 `Shading Model` 노드·Switch 사용 절차 확인. [4.27 공식 설명](https://dev.epicgames.com/documentation/en-us/unreal-engine/from-material-expression?application_version=4.27)도 같은 전제와 Static Switch 예시를 제공한다. 후자는 버전차 자료다.
- **수정 제안:** 속성을 `From Material Expression`으로 설정하고, Default Lit/Subsurface를 각각 지정한 `Shading Model` 노드를 `StaticSwitchParameter`로 선택해 루트의 Shading Model 입력으로 연결한다고 명시한다. 또는 처음 제안한 마스터 2개를 사용한다. Substrate 활성 프로젝트에서도 이 구성이 유지되는지는 별도 검증 대상으로 남긴다.

### 01-03. Blendable 제한을 SSS Profile·Wrap까지 넓혀 해석함

- **심각도: 높음**
- **위치:** 요약 6~7(16~17행), 1절 표(34행), Q3(82행), Q5(119행), 4.3(184행), 5절(209행).
- **문제:** 금지되는 per-pixel MFP 기반 Diffusion과 Profile 기반 SSS를 명확히 구분하지 않았다. 인용된 스레드의 Epic 개발자는 Blendable에서 SSS Profile을 사용하라고 답한다. 같은 답변에서 Wrap은 동작하며 MFP 제어를 조정해야 한다고 설명한다. 따라서 `SSS MFP` 입력 전반이 무의미하다는 인상, Profile의 제약 때문에 Adaptive가 필요하다는 인상은 부정확하다. 4.2의 자동 변환이 포맷 제한을 “흡수”한다는 설명(188행)도 제한이 해소된다는 보장은 아니다.
- **근거 URL:** [SSS controls do nothing — 개발자 답변 #2·#4](https://forums.unrealengine.com/t/sss-controls-do-nothing-in-basic-substrate-bsdf/2838173) — 2026-09-04/07 답변 전문 확인. [Second Roughness — 개발자 답변](https://forums.unrealengine.com/t/substrate-second-roughness-leads-to-no-visual-change-when-using-the-blendable-gbuffer-format/2719356) — 2026-04-01의 더 포괄적인 제한 설명. 두 글 모두 정확한 엔진 패치 버전은 명시하지 않는다.
- **수정 제안:** “Blendable에서는 **Profile 없는 per-pixel MFP Diffusion이 제한됨**. Profile 기반 SSS와 Wrap은 별도 지원 경로”로 구분한다. Profile의 히어로 한정은 호환성 결론이 아닌 프로젝트의 성능·아트 가설로 표시한다. 자동 변환은 레거시 입력 호환성 설명으로 한정한다.

### 01-04. `Two-Sided Wrap`을 `Subsurface`의 동등한 대응으로 나열

- **심각도: 중간**
- **위치:** Q3 표, 90행.
- **문제:** `Wrap`과 `Two-Sided Wrap`을 같은 레거시 `Subsurface` 대응으로 묶었다. 후자는 `Two-Sided Foliage`에 대응하는 별도 모델이므로 닫힌 점토 캐릭터에서 교환 가능한 선택지가 아니다. `Use Subsurface Diffusion` 해제와 새 `Sub-Surface Type` 선택을 병렬 안내하면서 적용 버전도 구분하지 않았다.
- **근거 URL:** [공식 Substrate Overview](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-substrate-materials-in-unreal-engine) — 5.8 표시 검색 색인에서 Wrap/Subsurface와 Two-Sided Wrap/Two-Sided Foliage 대응 확인. [5.8 EMaterialSubSurfaceType](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EMaterialSubSurfaceType?application_version=5.8), [Slab Python API](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MaterialExpressionSubstrateSlabBSDF).
- **수정 제안:** 두 대응을 별도 행으로 분리하고 점토 기본안에는 Wrap만 제안한다. 체크박스 설명은 원래 답변의 날짜·버전을 확보할 때까지 구버전 참고 또는 미확인으로 내린다.

### 01-05. 레거시 SSS 색과 Slab 투과색의 의미·단위가 생략됨

- **심각도: 중간**
- **위치:** 4.2~4.3, 171·184행.
- **문제:** 동일한 `SSSColor`를 `Transmittance-To-MeanFreePath`에 넣으면 레거시 Subsurface Color와 동등해지는 것처럼 읽힌다. 이 노드는 정면에서 본 투과색과 두께(cm)를 사용하며 MFP는 거리다. 변환 노드를 쓰는 것 자체는 유효하나, 목표 투과색·두께·강도 정책이 없으므로 제안한 두 경로의 외관 동등성을 기대할 근거가 없다.
- **근거 URL:** [공식 UMaterialExpressionSubstrateTransmittanceToMFP API](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionSubstrateTran-?lang=en-US) — 5.8 표시, `Thickness`와 `TransmittanceColor` 의미 확인. [Epic 개발자 답변 #4](https://forums.unrealengine.com/t/sss-controls-do-nothing-in-basic-substrate-bsdf/2838173) — MFP와 Subsurface Color는 달라 입력을 그대로 재연결할 수 없다고 설명.
- **수정 제안:** `TargetTransmittanceColor`, `ReferenceThicknessCm`, MFP 스케일 등 파라미터의 의미를 정의하고 두 경로의 별도 튜닝을 명시한다. 색이 검정/흰색에 가까울 때의 결과도 테스트한다.

### 01-06. 조성에서 “SSS가 얇은 가장자리에서만 의미 있음”을 도출

- **심각도: 중간**
- **위치:** 요약 4(14행), Q1 산란 행(57행), Q3 근거 1(81행).
- **문제:** 특허는 탄화수소/왁스와 고농도 필러 조성을 뒷받침하지만 Plasticine의 산란·흡수 계수를 측정하지 않는다. 짧은 MFP를 물체 전체의 투과 거리와 동일시할 수도 없다. 산란의 화면상 중요도에는 흡수, 비등방성, 형상 크기, 픽셀 크기 등이 필요하다. `[추정]` 표시는 적절하지만 “가장자리와 터미네이터에서만”이라는 제한은 과하다.
- **근거 URL:** [인용 특허 US11274193B2](https://patents.google.com/patent/US11274193B2/en) — 배경 설명에서 조성 확인, 광학 측정 근거는 아님. [Jensen 등의 A Practical Model for Subsurface Light Transport](https://www.cs.cornell.edu/courses/cs667/2005sp/readings/jensen01.pdf) — 산란·흡수·위상함수를 구분하는 물리 모델.
- **수정 제안:** “선정한 점토와 촬영 조건에서는 약한 SSS로 충분할 수 있다는 작업 가설”로 낮춘다. 실제 점토의 두께별 역광 사진과 동일 크기의 렌더 비교로 판단한다.

### 01-07. “룩의 80~90%”는 평가 기준 없는 정량화

- **심각도: 중간**
- **위치:** 요약 5, 15행.
- **문제:** 달성률의 분모, 목표 이미지, 평가자, 실험이 없다. `[추정]`이 붙어 있어도 독자가 정확도나 작업 완성도의 수치로 재인용할 수 있다. 물리 조성 자료와 PBR 입력 설명은 이 비율을 뒷받침하지 않는다.
- **근거 URL:** [공식 Physically Based Materials](https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine) — 입력의 의미를 설명할 뿐 클레이 룩 달성률 자료가 아니다. 위 특허도 해당 비율을 제공하지 않는다.
- **수정 제안:** 비율을 삭제하고 “Base Color·Roughness·Normal을 먼저 조정하고 SSS 필요성은 비교 평가한다”로 바꾼다. 수치를 남기려면 평가 방법과 결과를 추가한다.

### 01-08. PBR과 SSS·형상 변위를 서로 배타적인 범주로 취급

- **심각도: 중간**
- **위치:** 요약 5(15행), Q4, 100~110행.
- **문제:** 여기서 “PBR만으로”는 사실상 “Default Lit 표면 입력만으로”를 뜻한다. SSS는 물리 기반 광수송에 포함될 수 있고, WPO/변위는 형상을 바꾸는 수단이어서 PBR을 벗어나는 근거가 아니다. 현재 표현은 브리프가 요구한 PBR 유지 여부에 대한 판단을 혼동시킨다.
- **근거 URL:** [Jensen 등의 SSS 논문](https://www.cs.cornell.edu/courses/cs667/2005sp/readings/jensen01.pdf) — 물리 기반 표면하 광수송 모델. [공식 Slab API](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionSubstrateSlab-?application_version=5.8) — 같은 Slab에 표면·SSS 관련 입력이 공존함.
- **수정 제안:** 질문을 “SSS·형상 변위 없이 Base Color/Roughness/Normal만 사용하는 기본안의 표현 한계”로 한정한다. Emissive 트릭은 별도의 아트 보정으로 표시한다.

### 01-09. Adaptive 전환 권고에 플랫폼 제한 누락

- **심각도: 중간**
- **위치:** 1절 표(34행)의 “Adaptive로 바꾸면 동작”, Q5(119행), 5절(209행).
- **문제:** Adaptive를 선택해도 모든 타깃에서 이 포맷이 사용되지는 않는다. 플랫폼 폴백을 빠뜨린 채 기능 복구를 보장한다.
- **근거 URL:** [공식 Overview의 Adaptive GBuffer·설정 설명](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-substrate-materials-in-unreal-engine) — 5.8 표시 검색 색인에서 지원 플랫폼/SM6 조건과 미지원 플랫폼의 Blendable 폴백 확인.
- **수정 제안:** “Adaptive 지원 플랫폼에서 해당 고급 기능을 검토할 수 있음”으로 제한하고 목표 플랫폼을 먼저 정한다.

### 01-10. 버전 차이·미확인 고지가 요약의 확정적 문장에 반영되지 않음

- **심각도: 중간**
- **위치:** 요약 1·7(11·17행), 1절 Toon 행(35행), 5절(212행)과 7절(230~233행)의 관계.
- **문제:** 본문 끝에서는 5.8 릴리스 노트 전문 및 기본값 유지 여부가 미확인이라고 했지만, 요약에서는 5.8 사실로 단정한다. 2026-04-01 포럼 답변도 엔진 버전을 명시하지 않아 그것만으로 5.8 지원표를 확정할 수 없다. 버전 없는 Epic URL은 이번 검색에서 5.8/5.9 색인이 함께 반환됐다. 이는 내용이 거짓이라는 증거가 아니라 **5.8 근거의 추적성 문제**다. Toon의 “Forward 미지원”도 이번 공식 API 확인 범위를 넘어선다.
- **근거 URL:** [원문이 인용한 5.8 릴리스 노트](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes) — 이번 직접 열람은 제목/본문 확보 실패. [버전이 명시된 5.8 Toon API](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionSubstrateToon-?application_version=5.8) — 실재·Experimental·ToonProfile 확인 가능, 전체 렌더 경로 지원표는 아님. [4월 포럼 답변](https://forums.unrealengine.com/t/substrate-second-roughness-leads-to-no-visual-change-when-using-the-blendable-gbuffer-format/2719356).
- **수정 제안:** 요약에도 근거 버전과 `[미확인]`을 유지한다. `application_version=5.8`, 문서 제목/헤더, 관련 절을 함께 기록하고 검색 발췌 확인과 전문 확인을 구분한다. 다른 버전의 문장을 5.8 구현 확인으로 승격하지 않는다.

### 01-11. Lumen에서 AO 입력이 작동하기 위한 조건 누락

- **심각도: 중간**
- **위치:** Q4(104행), 4.2(172행).
- **문제:** AO 텍스처를 Ambient Occlusion에 연결하면 Lumen에서 홈 차폐가 바로 생기는 것처럼 제시한다. 문서화된 프로젝트 설정 조건이 없으며, Lumen이 미세 노멀의 지문 홈을 기하학적 홈과 동일하게 차폐한다고 보장할 수도 없다.
- **근거 URL:** [공식 Lumen — Material Ambient Occlusion](https://dev.epicgames.com/documentation/unreal-engine/lumen-global-illumination-and-reflections-in-unreal-engine?lang=en-US) — 5.8 표시 검색 색인에서 `Allow Static Lighting` 비활성화와 AO 출력 조건 확인.
- **수정 제안:** Lumen 사용 시 해당 설정을 명시하고 AO 입력 전후를 검증한다. 베이크 AO, 지오메트리 차폐, Normal 디테일을 구분한다.

### 01-12. Static Switch “2~3개”를 Epic 권고로 오인하게 표시

- **심각도: 낮음**
- **위치:** 4.4, 199행.
- **문제:** 공식 문서는 사용되는 static parameter 조합마다 컴파일이 필요하므로 파라미터/퍼뮤테이션을 줄이라고 설명한다. “조합 수 2~3개”라는 정량 상한은 그 출처에서 확인되지 않는다. 스위치 개수와 실제 사용하는 조합 수도 구분해야 한다.
- **근거 URL:** [공식 Material Instances — Static Parameters](https://dev.epicgames.com/documentation/unreal-engine/instanced-materials-in-unreal-engine).
- **수정 제안:** 공식 설명과 팀의 초기 예산을 분리한다. 2~3개를 유지하려면 `[추정: 프로젝트 내부 설계 목표]`로 표시한다.

### 01-13. SSS CVar의 역할과 인용 URL 정리 필요

- **심각도: 낮음**
- **위치:** 5절, 208행 및 7절, 237행.
- **문제:** `r.SSS.Scale`을 품질 조절로 묶은 것은 부정확하다. 문서는 효과의 스케일/세기와 0일 때 비활성화를 설명하며, 샘플 수에 따른 품질·성능은 `r.SSS.SampleSet`의 설명이다. “zh-CN 문서”, “서드파티 위키”에는 실제 URL도 없다. `r.SSS.Quality`는 실재하지 않는 CVar로 판정할 사안은 아니다.
- **근거 URL:** [공식 Subsurface Profile — 확장성 및 콘솔 명령](https://dev.epicgames.com/documentation/ko-kr/unreal-engine/subsurface-profile-shading-model-in-unreal-engine), [공식 Slay 샘플의 CVar 사용 예](https://dev.epicgames.com/documentation/ko-kr/unreal-engine/slay-sample-project-for-unreal-engine) — `r.SSS.Quality` 사용 확인. 사용 예가 기본값/전체 허용값의 증거는 아님.
- **수정 제안:** Scale은 효과 강도, SampleSet은 샘플 품질/비용으로 설명한다. 직접 URL을 붙이고 Quality의 5.8 기본값·지원 범위는 계속 미확인으로 유지한다.

### 01-14. Newplast의 비건조 특성을 불필요하게 미확인으로 남김

- **심각도: 낮음**
- **위치:** Q2, 73행 및 7절, 235행.
- **문제:** Newplast가 air-drying인지에 관한 2차 기사 혼동을 해소할 수 있는 제조·브랜드 계승자의 1차 자료가 있다. 현재 서술은 실제 재질 선택에 관련된 성질을 불확실하게 남긴다.
- **근거 URL:** [HUE 공식: Is HUE Clay the same as Newplast?](https://huehd.com/ufaqs/newplast/) — Newclay 브랜드 인수와 Newplast의 non-drying/non-setting 특성, HUE Clay로 재생산을 설명한다.
- **수정 제안:** Newplast는 비건조·비경화 모델링 재료라고 정정하고 공식 자료를 인용한다. 2023년 공급 우려 보도와 현재 제품 성질을 분리한다.

### 오류로 판정하지 않은 항목

- **UE 5.8 및 5.8.1 실재:** [Epic 공식 5.8 출시 공지](https://forums.unrealengine.com/t/unreal-engine-5-8-released/2729274)에서 확인했다. 접근이 실패한 릴리스 노트 본문을 근거로 “5.8은 존재하지 않는다”고 판정하지 않았다.
- **5.7 Substrate Production Ready·신규 프로젝트 기본 활성:** [Epic 공식 발표](https://www.unrealengine.com/news/highlights-from-the-unreal-fest-stockholm-opening-session)에서 확인했다. 다만 5.7 사실과 5.8 설정 확인은 구분해야 한다.
- **SSS 열거형과 폴백:** [5.8 EMaterialSubSurfaceType](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EMaterialSubSurfaceType?application_version=5.8), [Slab Python API](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MaterialExpressionSubstrateSlabBSDF)에서 None/Wrap/Two-Sided Wrap/Diffusion/Diffusion Profile/Simple Volume/Transmittance Shadow의 실재, 비-Opaque Diffusion의 Wrap 폴백, Profile 양쪽 지정 설명을 확인했다. 열거값 실재가 모든 조합의 렌더 지원을 보장하지는 않는다.
- **쿠킹 약 15% 증가:** [공식 Overview](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-substrate-materials-in-unreal-engine)의 Adaptive 설명에 근거가 있다. 프로젝트 실측·보장치로 해석하면 안 되지만 무근거 수치로 판정하지 않았다.
- **Roughness 등 권장값과 5절 성능 예상:** 원문에서 `[추정]` 및 미측정을 고지했다. 측정 결과로 둔갑시켰다는 지적은 하지 않는다. 실제 비용 비교는 아직 입증되지 않았다.

### 이번 검증의 한계

Epic 영문 릴리스 노트와 일부 `application_version=5.8` 페이지의 직접 열람은 실패했다. 공식 문서 일부는 검색 색인 발췌로 확인했으며, 버전 없는 URL은 최신 문서로 바뀔 수 있다. 특히 Toon의 전체 라이트/Lumen/Forward 지원표, 5.8의 모든 Substrate 변경점, Plasticine의 측정 광학 계수, 실제 GPU 비용은 이번 검토에서 확정하지 않았다. 위 지적은 기능 실재 오류·그래프 오류·근거 부족을 구분한 것이며 에디터 실행 검증을 대체하지 않는다.

## 03_Geometry_Deformation

검토일: 2026-11-23. 원문 1~281행 기준. 판정: **수정 필요**. WPO의 Collision·Distance Field 한계와 VSM 무효화에 관한 기본 방향은 타당하지만, 다음 오류·과장이 있다.

### 03-01. Nanite Tessellation이 법선을 자동 갱신한다는 표

- **심각도: 높음**
- **위치:** 1절 비교표 30행, 법선 갱신 `✓`.
- **문제:** Nanite 런타임 Displacement는 변위에 맞춰 셰이딩 법선을 자동 생성하지 않는다. 이를 오프라인 메시 변형의 법선 재계산과 혼동했다.
- **근거 URL:** [공식 Working with Nanite-Enabled Content](https://dev.epicgames.com/documentation/unreal-engine/working-with-naniteenabled-content) — 5.8 표시 검색 색인에서 변위는 셰이딩을 바꾸지 않으며 별도 Normal Map 또는 변위 미분이 필요하다고 명시.
- **수정 제안:** `✕: 대응 Normal Map 또는 미분 기반 법선 필요`로 바꾸고 런타임 Tessellation과 오프라인 Static Displacement Mapping을 분리한다.

### 03-02. 굽기·Nanite를 비용 및 아티팩트가 없는 방식으로 과장

- **심각도: 중간**
- **위치:** 요약 9행, Q3 76~77행, Blender 비교 178~179행.
- **문제:** 굽기는 동적 변위 연산을 없애지만 추가 지오메트리의 저장·스트리밍·렌더 비용까지 0으로 만들지 않는다. Collision과 Distance Field는 별도 표현을 생성·검증해야 한다. “문제가 생기지 않는다”, “거의 부담 없이”, “런타임 비용이 없는”, 오프라인 렌더라 “비용 무관”은 보장할 수 없다.
- **근거 URL:** [공식 Nanite Technical Details](https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-technical-details) — 현재 5.9 문서이므로 버전차 참고: 디스크·텍스처·스트리밍/지오메트리 비용을 구분. [공식 Mesh Distance Fields](https://dev.epicgames.com/documentation/unreal-engine/mesh-distance-fields-in-unreal-engine?lang=en-US) — 현재 5.9 문서: 오프라인 생성·해상도·얇은 형상 제약. 이 자료를 5.8 실측으로 취급하지 않음.
- **수정 제안:** “런타임 변위 평가와 그에 따른 캐시 무효화를 줄인다”로 한정한다. 원본/굽기 메시의 크기·GPU 시간·충돌·DF 품질을 비교한다.

### 03-03. Geometry Script를 정식 플러그인으로 표기

- **심각도: 중간**
- **위치:** 1절 비교표 28행.
- **문제:** 플러그인의 실재와 Production Ready 상태는 다르다. 공식 사용자 가이드는 Beta로 표시한다.
- **근거 URL:** [공식 Geometry Scripting User Guide](https://dev.epicgames.com/documentation/unreal-engine/geometry-scripting-users-guide-in-unreal-engine) — 5.8 표시 검색 색인에서 Beta 고지 확인.
- **수정 제안:** `Beta(공식 가이드 기준)`로 수정한다. 에디터 전용 굽기와 패키지 런타임 사용 가능 함수도 구분한다.

### 03-04. Skeletal Surface Cache 카드를 Software RT 지원으로 오해할 수 있음

- **심각도: 중간**
- **위치:** 비교표 25행 `Lumen(SW RT): Skeletal 카드 6장`, Q6 141~142행.
- **문제:** Surface Cache의 카드 배치와 광선이 교차하는 기하 표현은 별개다. 카드 6장이 있다는 사실은 Software RT가 Skeletal Mesh의 변형 표면을 추적한다는 뜻이 아니다. 또한 이번에 확인한 “6장” 상세 설명은 5.9로 표시된 최신 문서에서 나왔으므로 5.8 단정의 근거 버전도 확보해야 한다.
- **근거 URL:** [공식 Lumen Technical Details](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine) — 현재 5.9: SW RT의 기하 제한, HW RT의 skinned mesh 추적, Surface Cache 설명을 별도 제공.
- **수정 제안:** 표의 SW RT 열은 “스키닝된 삼각형 추적 미지원; Screen Traces/Surface Cache는 별도”로 구분한다. 카드 수와 Lumen World Cache 설명은 5.8 문서·도입 버전 확보 전 버전차/미확인으로 유지한다.

### 03-05. Noise 스칼라를 `NormalFromHeightmap`에 재사용할 수 있다는 설명

- **심각도: 중간**
- **위치:** Q1 50행, 4-A 209행, T5 260행.
- **문제:** `NormalFromHeightmap`은 스칼라 Height 값이 아니라 TextureObject를 받는다. 런타임 Noise 결과 또는 VertexInterpolator로 보간한 스칼라를 그대로 연결하는 경로가 아니다. 보간된 정점 Noise의 미분도 원래의 연속적인 Noise 미분과 동일하지 않다.
- **근거 URL:** [공식 Procedurals Material Functions](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedurals-material-functions-in-unreal-engine) — 5.8 표시, Heightmap In의 TextureObject 타입 확인.
- **수정 제안:** 텍스처 Height 경로와 Noise의 `DDX`/`DDY`·`PerturbNormalHQ` 경로를 분리한다. VertexInterpolator를 쓰면 정점 샘플링 밀도에 따른 품질 한계를 명시한다.

### 03-06. 5.8 VSM 테스트의 Cached Pages 판정 기준이 불완전함

- **심각도: 중간**
- **위치:** T2 257행 및 미확인 목록 279행.
- **문제:** Cached Pages만 보고 “Rigid에서 무효화 0”을 판정하면 5.8의 기본 receiver mask에 따른 표시를 실제 무효화로 오인할 수 있다. 원문이 미열람으로 남긴 스레드에 이에 대한 개발자 설명이 있다.
- **근거 URL:** [VSM Cached Page mode in 5.8 — Epic 개발자 답변](https://forums.unrealengine.com/t/vsm-cached-page-mode-in-5-8/2843727) — `r.Shadow.Virtual.UseReceiverMaskDirectional=1`과 파란 표시, Shadow Casters를 통한 무효화 조사 설명 확인.
- **수정 제안:** Shadow Casters·GPU ShadowDepths 시간·통계를 함께 보고 receiver mask 설정을 기록한다. “무효화 0” 대신 대상 primitive의 무효화 원인과 비용 감소를 확인한다.

### 03-07. 요약에서 VSM 캐시 영향이 본문과 반대로 읽힘

- **심각도: 낮음**
- **위치:** 요약 10행 “Bounds, VSM 캐시 무효화, …에 반영되지 않는다”.
- **문제:** WPO는 VSM 무효화를 유발한다. 본문 98행은 이를 올바르게 설명하지만 요약은 영향을 받지 않는 것처럼 썼다.
- **근거 URL:** [공식 Virtual Shadow Maps](https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-shadow-maps-in-unreal-engine) — WPO로 인한 캐시 무효화와 primitive별 억제 설정 설명.
- **수정 제안:** “Bounds는 자동으로 충분히 확장되지 않을 수 있고, VSM 캐시를 무효화하며, 오프라인 Distance Field와 Collision은 변형을 반영하지 않는다”로 문장을 분리한다.

### 확인 결과 및 남은 한계

- [5.8 표시 Nanite 콘텐츠 문서](https://dev.epicgames.com/documentation/unreal-engine/working-with-naniteenabled-content)에서 **Nanite Tessellation과 Nanite Static Displacement Mapping 모두 Experimental**, `r.Nanite.AllowTessellation`, `r.Nanite.Tessellation` 실재와 Material의 Enable Tessellation 설정을 확인했다. 이 결론 자체는 오류가 아니다. 원문의 “5.4.4 위키만 근거/5.8 미확인”은 공식 근거로 보강 가능하다. Skeletal Tessellation 지원은 확정하지 않았다.
- [Epic 개발자의 2026-08-31 답변](https://forums.unrealengine.com/t/status-of-skinned-meshes-and-metahuman-and-nanite-support/2835575)은 5.8에서 morph·cloth 등 다수 기능이 여전히 빠졌다는 취지를 뒷받침한다. 비-Nanite 캐릭터 권고는 합리적인 보수안이다.
- `PreSkinnedLocalPosition`의 참조 포즈 좌표 역할은 [공식 Vector Expressions](https://dev.epicgames.com/documentation/en-us/unreal-engine/vector-material-expressions-in-unreal-engine)로 확인했다. VertexInterpolator/Custom UV 전달도 [공식 4.14 출시 설명](https://forums.unrealengine.com/t/4-14-released/78333)에서 확인되지만 이는 버전차 자료다. Morph 델타 포함 여부는 원문처럼 미확인으로 남긴다. “5.8 Pixel 단계에서 반드시 전달 노드가 필요한가”의 최신 컴파일 경로는 실행 검증하지 않았다.
- WPO가 Collision을 자동 갱신하지 않는다는 설명은 [관련 포럼](https://forums.unrealengine.com/t/world-position-offset-and-mesh-collision/123726), DF가 변형을 모른다는 설명은 [공식 DF 문서](https://dev.epicgames.com/documentation/unreal-engine/mesh-distance-fields-in-unreal-engine?lang=en-US)와 부합한다. 이를 VSM이나 HW RT에도 그대로 일반화하면 안 된다.
- 2ms·3~5배·0.3ms 등은 추정/목표로 표시돼 있어 실측으로 오인시키는 수치라고 판정하지 않았다. 다만 단일 포럼 GPU 2ms에는 직접 URL이 없어 삭제하거나 출처를 추가해야 한다. 5.8 영문 릴리스 노트 전문·신규 VSM Tessellation CVar의 정확한 이름은 이번 단계에서도 확정하지 않았다.

## 05_Lighting_Performance

검토일: 2026-11-23. 원문 1~277행 기준. 판정: **수정 필요**. 성능 예상과 인용 수치를 구분한 점은 적절하다. 다음은 그래도 남는 설정·비용 해석 문제다.

### 05-01. High 대 Medium 테스트가 실제로는 Epic 대 Medium

- **심각도: 높음**
- **위치:** T2, 248행.
- **문제:** High를 비교한다고 쓰고 `sg.GlobalIlluminationQuality 3/1`, `sg.ReflectionQuality 3/1`을 사용한다. High는 2이며 3은 Epic이다. 이 테스트로는 “High 대비 2배” 주장을 검증할 수 없다. Lumen off 조건도 구체적으로 정의되지 않았다.
- **근거 URL:** [공식 Lumen Performance Guide](https://dev.epicgames.com/documentation/unreal-engine/lumen-performance-guide-for-unreal-engine) — 현재 5.9 페이지의 PS5 High 예시는 두 값을 2로 설정. [원문이 인용한 5.8 정리](https://tomlooman.com/unreal-engine-5-8-performance-highlights/)는 Medium을 두 값 1로 설명.
- **수정 제안:** High/Medium 비교를 2/1로 고친다. Epic(3)은 별도 조건으로 둔다. GI·반사 품질을 함께 낮춘 통합 비교와 GI 방식만 바꾼 비교를 분리하고, 실제 적용 CVar·해상도·GPU 패스 시간을 기록한다.

### 05-02. Texture Based Noise의 메모리·대역폭 비용을 “없음”으로 표기

- **심각도: 중간**
- **위치:** Q4 표 120행, 112·276행의 “Perlin 77 instructions” 설명.
- **문제:** Simplex/Gradient의 Texture Based 모드는 텍스처 조회를 사용한다. 외부 아트 텍스처를 쓰지 않는다는 것과 GPU 텍스처 접근이 없다는 것은 다르다. 또한 공식 표의 약 77 instructions/4 lookups는 Simplex(Texture Based)에 해당하며 Perlin 일반값이 아니다.
- **근거 URL:** [공식 Utility Material Expressions](https://dev.epicgames.com/documentation/unreal-engine/utility-material-expressions-in-unreal-engine?lang=pt-BR) — 5.8 표시 색인에 Simplex/Gradient/Fast Gradient별 조회 수와 구 Gradient의 Perlin 명칭 설명. [4.27 공식 표](https://dev.epicgames.com/documentation/en-us/unreal-engine/utility-expressions?application_version=4.27)에서도 구분 확인.
- **수정 제안:** Noise Function별 ALU·texture lookup을 나눈다. 77이라는 수치의 출처 불명 표기를 해소하되 특정 모드의 문서상 대략값/버전차 수치로 표시하고 5.8 GPU 시간으로 환산하지 않는다.

### 05-03. `TC_Grayscale`과 BC4를 동의어로 취급

- **심각도: 중간**
- **위치:** Q7, 166행.
- **문제:** `BC4(TC_Grayscale/TC_Alpha)`는 서로 다른 압축 설정을 하나로 묶었다. Grayscale은 sRGB 등 조건에 따라 비압축 저장이 되므로 메모리 예산이 달라질 수 있다. RGBA 패킹은 단일채널 BC4와 별도 전략이다.
- **근거 URL:** [공식 TextureCompressionSettings Python 5.8 API](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/TextureCompressionSettings) — TC_ALPHA의 single-channel compressed 설명, TC_GRAYSCALE의 sRGB 시 RGBA8 및 BC4 권장 설명 확인.
- **수정 제안:** 단일채널 Alpha/BC4, 비압축 Grayscale, 다중 마스크 패킹을 분리한다. 타깃 플랫폼의 실제 Pixel Format·크기·sRGB 상태를 Texture Editor에서 확인한다.

### 05-04. 거리 페이드가 텍스처/셰이딩 비용 제거와 혼동됨

- **심각도: 중간**
- **위치:** Q5 135행 및 3.2 그래프 201~209행.
- **문제:** `FlattenNormal`과 Lerp로 영향도를 0으로 만드는 것은 화면상 디테일 제거다. 앞단 TextureSample이 계속 평가되는 그래프이므로 이것만으로 샘플 비용이 사라지지 않는다. “단순 버전”으로 바꾸는 LOD별 머티리얼과 비용 효과가 다르다.
- **근거 URL:** [공식 Material Instances의 Static Parameters](https://dev.epicgames.com/documentation/unreal-engine/instanced-materials-in-unreal-engine) — 컴파일 시 제외되는 분기와 일반 파라미터 제어의 차이. 원문의 3.2 그래프에도 샘플 우회 분기가 없다.
- **수정 제안:** 거리 페이드는 앨리어싱 완화, LOD별 단순 머티리얼/정적 품질 변형은 실행 비용 절감으로 구분한다. Platform Stats와 GPU 시간으로 각각 확인한다.

### 05-05. MegaLights의 “라이트당 추가 비용 거의 없음”에 조건 누락

- **심각도: 중간**
- **위치:** 5절 232행.
- **문제:** 픽셀당 고정 샘플 예산을 전체 렌더 비용의 라이트 수 독립성으로 일반화했다. 라이트 선택·컬링, 장면/RT 데이터, VSM shadow method의 라이트별 shadow depth 비용이 남는다. 겹치는 라이트 수가 늘면 같은 예산에서 품질도 달라진다.
- **근거 URL:** [공식 MegaLights 설명](https://dev.epicgames.com/documentation/unreal-engine/megalights-in-unreal-engine?lang=en-US) — 현재 5.9 문서의 고정 샘플 원리·품질 저하·light culling·VSM의 라이트별 비용 설명. 5.8에 그대로 적용하는 실측 근거는 아님.
- **수정 제안:** “RT shadow 경로의 직접광 평가 비용 증가를 완화하는 방식”으로 한정하고, 같은 화질/같은 샘플 예산의 비교인지 구분한다. VSM 경로는 별도 측정한다.

### 05-06. “2배”와 “8~12%”를 같은 지표처럼 비교

- **심각도: 중간**
- **위치:** 39행, 231행.
- **문제:** 전자는 Lumen 품질 경로의 비용 주장이고 후자는 조건이 제시되지 않은 X 게시물의 향상률이다. 전체 FPS·프레임 시간·GI 패스 시간 중 어떤 값인지 모르면 반론으로 비교할 수 없다. `[추정]` 고지는 적절하지만 지표 불일치를 해결하지 않는다.
- **근거 URL:** [공식 Lumen Performance Guide](https://dev.epicgames.com/documentation/unreal-engine/lumen-performance-guide-for-unreal-engine) — GI/반사별 품질 경로와 예산 설명. [인용된 X 게시물](https://x.com/theredpix/status/2071658240367108607)은 이번 직접 접근에서 403으로 검증 실패.
- **수정 제안:** 8~12%는 지표·하드웨어·장면·버전·원문을 확보하기 전 삭제하거나 검증 실패 목록으로 이동한다. Lumen 패스 절감률과 전체 프레임 절감률을 별도로 기록한다.

### 05-07. 지문 AO를 Lumen 기능과 직접 연결하는 설명이 불명확

- **심각도: 중간**
- **위치:** Q2 89행, 리그 191행.
- **문제:** Normal/Height만 있는 지문은 실제 깊이 홈이 아니다. Lumen Short-Range AO가 그 홈을 기하학적 홈처럼 차폐한다고 보장할 수 없다. 대안으로 제안한 Material AO도 Lumen 사용 시 설정 전제를 생략했다.
- **근거 URL:** [공식 Lumen Material Ambient Occlusion](https://dev.epicgames.com/documentation/unreal-engine/lumen-global-illumination-and-reflections-in-unreal-engine?lang=en-US) — 5.8 표시 색인에서 `Allow Static Lighting` 비활성화와 AO 출력 조건 확인.
- **수정 제안:** 메시/Depth의 코너 차폐와 Height에서 만든 미세 AO 마스크를 구분한다. Short-Range AO가 지문에 영향을 준다는 결론은 A/B 이미지로 확인하고, Material AO의 프로젝트 조건을 명시한다.

### 05-08. 프로파일러의 버전·검증 상태를 보강할 필요

- **심각도: 낮음**
- **위치:** 150~151·157행.
- **문제:** `ProfileGPU` 자체의 실재와 4.27식 팝업 UI의 5.8 동작은 별개다. `Trace.Start`도 최신 가이드의 권장 경로와 다르며, VSM Cached Pages만으로 무효화를 읽는 방식은 5.8에서 주의가 필요하다.
- **근거 URL:** [Epic의 새 GPU profiler 강연](https://dev.epicgames.com/community/learning/tutorials/7Ox6/unreal-engine-new-gpu-profiler-and-rhi-submission-pipeline) — 적용 버전 5.6/5.7. [공식 Insights Reference](https://dev.epicgames.com/documentation/unreal-engine/unreal-insights-reference-in-unreal-engine-5?lang=en-US) — `Trace.File`·`Trace.Send` 사용법. [5.8 VSM 개발자 설명](https://forums.unrealengine.com/t/vsm-cached-page-mode-in-5-8/2843727) — receiver mask와 Shadow Casters 설명.
- **수정 제안:** ProfileGPU는 우선 로그/Insights 결과를 기준으로 안내하고 ShowUI의 5.8 적용은 미확인으로 둔다. 트레이스는 `Trace.File`/`Trace.Send`를 우선 안내한다. VSM 진단에는 Shadow Casters와 실제 ShadowDepths 시간을 함께 사용한다.

### 중점 확인 결과 및 한계

- MegaLights Production Ready와 Lumen Lite Beta라는 큰 상태 설명은 오류로 판정하지 않는다. [Epic의 프랑스어 릴리스 노트 검색 색인](https://dev.epicgames.com/documentation/fr-fr/unreal-engine/unreal-engine-5-7-release-notes)에는 제목/본문이 **5.8**로 표시되고 해당 상태 및 신규 CVar가 나온다. 다만 URL은 `5-7`이어서 버전 메타데이터가 일치하지 않는 자료다. 독립적인 5.8 API/릴리스 노트 본문 또는 에디터 확인으로 고정해야 한다.
- 위 색인과 [5.8 정리 글](https://tomlooman.com/unreal-engine-5-8-performance-highlights/)에서 `r.MegaLights.Supported`, `r.MegaLights.ScreenTraces.Quality`, `r.MegaLights.LightAttenuationFalloff`, `r.DOF.PreferLowerBitDepth` 표기는 확인됐다. 현재 5.9 MegaLights 문서는 falloff를 `r.LightCulling.*`로 설명하므로 최신 문서의 이름을 5.8 이름의 오류 증거로 삼지 않았다. 나머지 신규 CVar의 정확한 기본값은 미확인이다.
- Lumen Lite/Medium의 Irradiance Field Gather, `r.Lumen.FinalGatherMethod 0`, Medium 반사의 SSR 전환은 [공식 Performance Guide](https://dev.epicgames.com/documentation/unreal-engine/lumen-performance-guide-for-unreal-engine)에 존재한다. 현재 5.9 페이지임을 구분해야 한다. “Lite는 보도명일 뿐 공식 명칭 미확인”은 최신 공식 문서의 Lumen Lite 절로 보강 가능하다.
- [RenderDoc 기본 활성](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-renderdoc-with-unreal-engine), [PIX `-AttachPix`](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-command-line-arguments-reference?lang=en-US), [새 GPU profiler의 5.6 도입](https://dev.epicgames.com/community/learning/tutorials/7Ox6/unreal-engine-new-gpu-profiler-and-rhi-submission-pipeline)은 근거가 있다. 설치/실행은 하지 않았다.
- 원문 227행 및 각 표의 `[추정]` 표시, UE4 Noise instruction 수의 버전 고지는 적절하다. 숫자를 실제 5.8 측정치로 제시한 것으로 판정하지 않았다. 셰이더 instruction 수는 GPU 시간의 배율이 아니다.

## F_Blender_Mapping

검토일: 2026-11-23. 원문 1~188행 기준. 판정: **수정 필요**. Improved Perlin의 시대 구분과 on twos의 핵심 근거는 타당하다. “불가” 판정 및 아래 그래프는 수정해야 한다.

### F-01. Stepped F-Modifier 대응을 “불가”로 분류한 판정이 과함

- **심각도: 중간**
- **위치:** 요약 13행, 매핑 표 88행, 미확인 목록 185행.
- **문제:** 유사 필터가 있는지 확인하지 않은 상태에서 직접 대응 부재를 불가로 분류했다. UE Curve Editor에는 일정 프레임/시간 간격으로 커브를 굽는 Bake Filter가 있다. Bake 후 Constant를 적용하면 샘플·홀드라는 목적을 달성할 수 있다. Blender처럼 원본 F-Curve에 얹는 비파괴 modifier와는 다르다.
- **근거 URL:** [UE 5.8 UCurveEditorBakeFilter API](https://dev.epicgames.com/documentation/unreal-engine/API/Editor/CurveEditor/UCurveEditorBakeFilter?application_version=5.8) — BakeInterval·CustomRange 확인. [공식 Curve Editor 가이드](https://dev.epicgames.com/documentation/unreal-engine/animation-curve-editor-in-unreal-engine?lang=en-US) — 5.8 표시 색인에서 Bake Interval in Frames/Seconds와 생성되는 linear 키 설명.
- **수정 제안:** `근사: Curve Editor Bake(예: 24fps에서 2프레임 간격) → 생성 키 Constant`를 추가한다. 원본 커브를 보존하고 범위/위상을 명시한다. 동일한 비파괴 modifier 스택의 존재는 미확인으로 남기되 “유사 기능 없음”과 구분한다. `FMovieSceneTimeWarpVariant`의 FrameRate 변환 API는 실재하지만 그것만으로 시간 양자화가 보장되는 것은 아니므로 별도 검증 대상이다.

### F-02. WPO가 그림자에 반영되지 않는다는 설명

- **심각도: 높음**
- **위치:** 매핑 표 82행 “기본 섀도/콜리전/바운즈에도 반영되지 않는다”.
- **문제:** WPO는 래스터 그림자에 반영될 수 있으며 VSM 캐시를 무효화한다. 그림자, 오프라인 Distance Field, Collision을 한 문장으로 묶어 미반영이라고 한 것은 잘못이다.
- **근거 URL:** [공식 Virtual Shadow Maps](https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-shadow-maps-in-unreal-engine) — WPO 변형 때문에 shadow map 재렌더가 필요하다고 명시. [5.8 VSM 개발자 답변](https://forums.unrealengine.com/t/vsm-cached-page-mode-in-5-8/2843727).
- **수정 제안:** “래스터/VSM 그림자는 반영하며 캐시 비용이 발생; DF·Collision은 자동 변형 미반영; HW RT는 별도 Evaluate WPO 설정/경로 제약”으로 분리한다.

### F-03. HQ Bump 그래프에 필요한 세 Height 평가가 보이지 않음

- **심각도: 중간**
- **위치:** 4절 133~139행, 5절 162행.
- **문제:** 단일 합성 Height H를 `PreparePerturbNormalHQ(H) → PerturbNormalHQ`로 전달하는 표기는 세 샘플 위치에서 Height 함수를 평가하는 절차를 생략한다. 임의 스칼라 결과를 준다고 함수가 상위 Noise/Texture 그래프 전체를 자동 복제한다고 단정할 근거도 없다. 공식 페이지 자체도 Prepare의 설명은 “샘플 위치”, 표는 “스칼라 값”이라 모호하다.
- **근거 URL:** [공식 Bump Mapping Without Tangent Space](https://dev.epicgames.com/documentation/en-us/unreal-engine/bump-mapping-without-tangent-space-in-unreal-engine) — 현재 5.9 문서: PerturbNormalHQ의 center/right/down 입력과 세 위치 평가 설명. 5.8 함수 핀은 미확인.
- **수정 제안:** 위치 준비 → 각 위치에서 동일 Height 함수 평가 → center/right/down을 PerturbNormalHQ의 대응 입력으로 연결하는 구조를 명시하고 5.8 함수 자산으로 검증한다. 단일 Height의 DDX/DDY 경로는 별도 대안으로 둔다. 3배 비용도 실제 3회 평가한 Height 부분에 한정한다.

### F-04. `WorldAlignedTexture` 출력을 TextureSample UV로 취급

- **심각도: 중간**
- **위치:** 4절 133행.
- **문제:** `TextureSample(UV = … 또는 WorldAlignedTexture)`는 타입과 역할이 맞지 않는다. WorldAlignedTexture는 TextureObject를 받아 투영·샘플·블렌드한 색 출력을 제공하는 함수이며 UV 생성 전용 노드가 아니다.
- **근거 URL:** [공식 Texturing Material Functions](https://dev.epicgames.com/documentation/en-us/unreal-engine/texturing-material-functions-in-unreal-engine) — WorldAlignedTexture의 TextureObject 입력과 XY/XYZ Texture 출력.
- **수정 제안:** `TextureObject → WorldAlignedTexture → R` 경로와 `UV → TextureSample → R` 경로를 분리한다. HQ에서 사용할 경우 각 샘플 위치가 투영 위치에도 반영되는지 확인한다.

### F-05. Improved Perlin 근사 옵션의 옛 UE 이름 설명이 어긋남

- **심각도: 낮음**
- **위치:** 매핑 표 74행.
- **문제:** 공식 Utility 표에서 “예전에 Perlin Noise로 불림”은 Gradient(Texture Based)의 설명이다. 이를 `Gradient - ALU`의 옛 이름 근거처럼 인용했다. ALU Gradient를 룩 근사로 선택할 수는 있지만 그 명칭 이력이 알고리즘 일치를 보장하지 않는다.
- **근거 URL:** [공식 Utility 표의 5.8 표시 색인](https://dev.epicgames.com/documentation/unreal-engine/utility-material-expressions-in-unreal-engine?lang=pt-BR), [4.27 공식 표](https://dev.epicgames.com/documentation/en-us/unreal-engine/utility-expressions?application_version=4.27).
- **수정 제안:** 역사적 라벨 설명을 Texture Based 항목으로 옮긴다. Blender Improved Perlin과의 정확한 구현 일치는 미확인으로 두고 여러 Gradient 모드를 시각 비교한다.

### F-06. 음각은 Height 단계에서만 만들어야 한다는 단정

- **심각도: 중간**
- **위치:** 매핑 표 79행.
- **문제:** G만 반전하면 음각이 아니라는 지적은 맞다. 그러나 높이장의 기울기에서 만든 tangent-space Normal은 디코딩된 X·Y를 함께 반전하고 Z를 유지하면 기울기를 반전할 수 있다. 따라서 반드시 Height 단계여야 한다는 결론은 과하다. 복잡한 하이폴리 베이크의 모든 효과가 반전된다는 뜻은 아니다.
- **근거 URL:** [공식 Bump Mapping 설명](https://dev.epicgames.com/documentation/en-us/unreal-engine/bump-mapping-without-tangent-space-in-unreal-engine) — 높이의 두 방향 미분으로 단위 Normal을 만드는 원리. [관련 재현 논의](https://forums.unrealengine.com/t/how-to-inverted-normal-heights/2678313). 원리에서 도출한 수학적 판단이다.
- **수정 제안:** Height 반전을 권장 원본 워크플로로 남기고, 디코딩된 tangent Normal의 XY 동시 부호 반전을 제한적 대안으로 추가한다. 02 문서의 설명과 맞춘다.

### F-07. 출력 FPS 선택을 기능상 “불가”로 분류

- **심각도: 낮음**
- **위치:** 매핑 표 90행.
- **문제:** 60fps 렌더+12Hz 포즈가 이 게임의 권장 설계인 것과 UE에서 낮은 출력 FPS가 불가능한 것은 다르다. 컷신·오프라인 출력과 실시간 플레이를 혼동한 분류다.
- **근거 URL:** [공식 Sequencer Toolbar](https://dev.epicgames.com/documentation/en-us/unreal-engine/sequencer-toolbar-reference) — FPS/Display Rate와 평가 설정. [공식 Movie Render Queue](https://dev.epicgames.com/documentation/en-us/unreal-engine/movie-render-queue).
- **수정 제안:** “실시간 게임은 60fps 렌더와 12Hz 표현을 분리 권장; 시네마틱 출력 FPS는 별도 설정 가능”로 바꾸고 정확도는 개념별로 평가한다.

### 요청된 중점 항목의 확인 결과

- **Improved Perlin 해석:** [Blender 2.80 공식 레거시 텍스처 문서](https://docs.blender.org/manual/fr/2.80/render/materials/legacy_textures/introduction.html)에 Improved Perlin Noise Basis가 있다. [Blender 4.0 공식 노트](https://developer.blender.org/docs/release_notes/4.0/shading/)의 Normalize/Lacunarity 추가, [4.1 공식 노트](https://developer.blender.org/docs/release_notes/4.1/rendering/)의 Musgrave 통합은 별도 사건이다. F의 시대 구분은 타당하다. 다만 영상이 실제 Clouds/Improved Perlin을 선택했는지는 자막/화면 미확인으로 유지한다.
- **Aardman on twos:** [Will Becher의 Post Magazine 인터뷰](https://postmagazine.com/publications/2024/november-december-2024/animation-wallace-gromit-vengeance-most-fowl/)에서 캐릭터의 twos, 카메라의 24프레임 이동, 카메라 무브 시 one-and-a-half 보정을 직접 확인했다. 따라서 주장의 핵심은 근거가 있다. 이를 “모든 샷의 모든 캐릭터가 예외 없이 12동작”이라고 일반화해서는 안 된다. 캡슐 추적 카메라가 제작 현장의 보정과 같은 결과를 보장한다는 부분은 원문처럼 추정이다.
- 원본 YouTube 영상의 화면·자막 및 노드값을 이번 검토에서도 직접 확인하지 못했다. 원문이 이를 추정으로 분리한 것은 적절하다. `NormalFromHeightmap`은 [공식 Procedurals 문서](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedurals-material-functions-in-unreal-engine)에 TextureObject와 입력 설명이 있으므로 “공식 근거가 없는 함수”로 취급할 필요는 없다. 5.8 실제 핀 이름과 문서 이름 차이는 실행 미검증이다.

## 02_Fingerprint_Surface

검토일: 2026-11-23. 원문 1~383행 기준. 판정: **수정 필요**. UV+베이크 Normal을 우선하는 방향은 합리적인 제안이다. 다음은 실제 이름·타입·공간 및 비용 해석의 문제다.

### 02-01. Pre-skinned Normal의 API 클래스명이 틀림

- **심각도: 중간**
- **위치:** Q5 114행 및 G6 316행의 이름 표기.
- **문제:** `UMaterialExpressionPreSkinnedLocalNormal`이라는 API명을 제시했지만 공식 클래스는 `UMaterialExpressionPreSkinnedNormal`이다. UI의 Pre-Skinned Local Normal과 C++ 이름을 혼동했다.
- **근거 URL:** [공식 5.8 UMaterialExpressionPreSkinnedNormal](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionPreSkinnedNor-?application_version=5.8), [공식 Vector Expressions](https://dev.epicgames.com/documentation/en-us/unreal-engine/vector-material-expressions-in-unreal-engine).
- **수정 제안:** UI 이름과 API 이름을 각각 표기하고 잘못된 클래스/링크를 고친다. 위치의 공식 클래스 `UMaterialExpressionPreSkinnedPosition`과도 구분한다.

### 02-02. 합성 Height 스칼라와 `NormalFromHeightmap` 타입 불일치

- **심각도: 높음**
- **위치:** G2 232행의 “G3 중 택1”, 성능표 340행.
- **문제:** G2 결과는 여러 샘플을 합성한 스칼라 H다. G3-c는 TextureObject를 요구하므로 이 결과를 직접 받을 수 없다. `4 + (3~4)`라는 비용 합산도 성립하지 않는다. 전체 합성 Height를 이웃 위치에서 평가하려면 각 위치에서 합성식에 필요한 조회가 다시 필요하다.
- **근거 URL:** [공식 Procedurals — NormalFromHeightmap](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedurals-material-functions-in-unreal-engine) — TextureSample 대신 TextureObject 입력을 요구한다고 명시.
- **수정 제안:** G2 결과는 DDX/DDY 또는 세 위치 평가 방식으로 변환하거나 먼저 텍스처로 베이크한 뒤 G3-c로 보낸다. 후자의 생성 비용과 런타임 샘플 수를 분리한다.

### 02-03. HQ 준비 함수 입력이 모호하고 공개 상태의 주어가 바뀜

- **심각도: 중간**
- **위치:** G3-b 255~263행.
- **문제:** Prepare에 H 결과를 넣는다고 쓰면서 출력은 샘플 위치라고 써 타입·역할이 불명확하다. 또한 “ComputeFilterWidth는 라이브러리에 노출되지 않는다”는 인용은 원문과 다르다. 공식 페이지의 비공개 라이브러리 고지는 `PerturbNormalLQ`에 붙어 있다.
- **근거 URL:** [공식 Bump Mapping 문서](https://dev.epicgames.com/documentation/en-us/unreal-engine/bump-mapping-without-tangent-space-in-unreal-engine), [문서의 Prepare 입력 혼동을 지적한 재현 질문](https://forums.unrealengine.com/t/prepareperturbnormalhq-usage/21980) — 2015 자료라는 버전차 있음.
- **수정 제안:** H를 평가할 좌표와 H 값을 분리하고 center/right/down 평가를 명시한다. ComputeFilterWidth에 대한 잘못된 인용은 삭제한다. 문서 내부의 Prepare 설명/표 불일치는 5.8 함수 핀 검증 전 미확인으로 둔다.

### 02-04. `PerturbNormalLQ`를 바로 쓸 수 있는 공개 함수처럼 안내

- **심각도: 중간**
- **위치:** 161행, G3-a 251행, T1 360행.
- **문제:** 공식 설명은 LQ가 참고용이며 Material Function Library에 노출되지 않는다고 한다. “직접 짜지 말고 엔진 함수를 쓴다”는 안내에는 접근 경로가 빠졌다. 실재하는 함수와 검색 메뉴에 공개된 함수는 다르다.
- **근거 URL:** [공식 Bump Mapping 문서의 PerturbNormalLQ 절](https://dev.epicgames.com/documentation/en-us/unreal-engine/bump-mapping-without-tangent-space-in-unreal-engine) — 현재 5.9 문서, 5.8 노출 상태는 실행 미확인.
- **수정 제안:** 5.8에서 실제 검색/자산 경로를 확인하기 전에는 제공한 DDX/DDY 일반 수식을 대안으로 설명한다. 함수가 허위라고 판정하는 대신 공개 여부를 미확인으로 표시한다.

### 02-05. `NormalFromHeightmap` 공식 문서가 없다는 단정

- **심각도: 낮음**
- **위치:** 163·374행 및 G3-c 267~273행.
- **문제:** 공식 Procedurals 문서에 해당 함수와 TextureObject/Coordinates/Height Bias/Height 입력 설명이 있다. “공식 문서 페이지 없음”은 검색 실패를 기능 문서 부재로 일반화한 것이다.
- **근거 URL:** [공식 Procedurals Material Functions](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedurals-material-functions-in-unreal-engine) — 5.8 표시 색인.
- **수정 제안:** 해당 공식 링크로 보강한다. 실제 5.8 핀 이름/출력 공간과 오래된 설명의 일치 여부는 별도로 미확인으로 유지한다.

### 02-06. Pre-skinned 패턴 고정과 노멀 변환을 동일 문제로 취급

- **심각도: 중간**
- **위치:** 요약 15행, G6 315~330행.
- **문제:** 참조 포즈에서 만든 N_local을 `TransformVector Local→Tangent/World`로 옮기는 것만으로는 뼈별 스키닝 변형이 적용되지 않는다. 원문도 330행에서 이를 인정하지만 제안 그래프에는 보정이 없어 완성된 캐릭터 Normal 경로로 재현할 수 없다. 참조 노멀과 현재 노멀 한 쌍만으로는 노멀축 주위의 twist도 유일하게 결정되지 않는다.
- **근거 URL:** [공식 Transform 설명](https://dev.epicgames.com/documentation/en-us/unreal-engine/vector-operation-material-expressions-in-unreal-engine) — 좌표계 변환 기능. [Epic 개발자 답변](https://forums.unrealengine.com/t/is-there-a-way-to-add-local-position-offset-in-material/2652029) — 정점별 bone transform의 간단한 전달 시스템이 없으며 Pre/Post 위치·현재 법선 등을 활용해야 한다고 설명(5.6 언급 자료).
- **수정 제안:** “BaseColor/스칼라 패턴의 참조 포즈 고정”과 “스키닝을 따르는 Normal 방향”을 분리한다. 후자는 참조 포즈 tangent basis와 현재 basis를 연결하는 검증된 경로가 필요하다고 표시하고, 출시 기본안은 UV 기반 Normal로 유지한다.

### 02-07. World Triplanar Normal의 출력 공간을 미확인으로 둔 채 직접 Flatten/연결

- **심각도: 중간**
- **위치:** G5 300~306행, 101·376행.
- **문제:** 공간에 따라 평탄 노멀의 방향이 다르다. 출력 공간을 모르는 상태에서 일반 `FlattenNormal`과 Material Normal로 바로 연결하는 것은 재현 가능한 완성 그래프가 아니다. 같은 공간으로 바꾸는 것 외에 월드 법선을 어떤 기준 노멀로 페이드할지도 정해야 한다.
- **근거 URL:** [공식 WorldAlignedNormal 설명](https://dev.epicgames.com/documentation/unreal-engine/texturing-material-functions-in-unreal-engine), [공식 Transform 설명](https://dev.epicgames.com/documentation/en-us/unreal-engine/vector-operation-material-expressions-in-unreal-engine). 둘은 각각 투영 및 좌표계 변환 역할을 설명한다.
- **수정 제안:** WorldAlignedNormal/HQ의 실제 출력 공간을 기록한 뒤, tangent 출력이면 Flatness 경로, world 출력이면 원래 world surface normal로 보간하는 경로를 제시한다. Tangent Space Normal 설정도 명시한다.

### 02-08. WPO/Displacement 표현 불가 및 비용 배율을 과장

- **심각도: 중간**
- **위치:** Q1 39행, 요약 13행, T6 365행과 164~165행.
- **문제:** 작은 지문은 일반 게임 메시의 WPO로 비효율적이라는 결론과 “Displacement로 표현할 수 없다”는 결론은 다르다. Nanite Tessellation은 새 삼각형을 만들 수 있다. “수 배~수십 배” 비용도 instruction 수만으로 일반화할 수 없다. 베이크 Normal 사용 역시 런타임 변환 비용은 없애지만 샘플링 비용까지 0으로 만들지는 않는다.
- **근거 URL:** [공식 Nanite Tessellation](https://dev.epicgames.com/documentation/unreal-engine/working-with-naniteenabled-content), [공식 Noise Utility 표](https://dev.epicgames.com/documentation/unreal-engine/utility-material-expressions-in-unreal-engine?lang=pt-BR), [Epic Noise 베이크 설명](https://www.unrealengine.com/en-US/tech-blog/getting-the-most-out-of-noise-in-ue4) — 마지막은 UE4 시기 버전차 자료.
- **수정 제안:** “목표 해상도·카메라·밀도에서 지문은 Normal 처리가 우선인 설계 제안”으로 한정한다. 배율은 실제 동일 룩 A/B 측정 전 삭제하고, 베이크는 “런타임 생성/변환 비용 제거, 텍스처 조회는 남음”으로 정정한다.

### 노드 실재·인용 대조 및 남은 한계

- TextureCoordinate·DDX/DDY·WorldAlignedTexture/Normal·NormalFromHeightmap·PerturbNormalHQ의 실재는 공식 문서로 확인했다. [5.8 FEmitter::VertexInterpolator](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FEmitter/VertexInterpolator?lang=en-US)는 vertex에서 계산해 보간한 값을 pixel에서만 사용한다고 명시한다. WPO로 다시 되돌리는 경로는 아니다.
- `BlendAngleCorrectedNormals`의 평탄 입력 결과가 비정규화일 수 있다는 [인용 스레드](https://forums.unrealengine.com/t/is-blendanglecorrectednormals-the-correct-way-to-combine-two-normals/115323)는 실제로 있다. 다만 이 스레드는 일반 사용자 논의이며 원문의 “Epic 포럼 답변”을 Epic 직원의 공식 보증으로 읽으면 안 된다. [RNM 원저자 설명](https://blog.selfshadow.com/publications/blending-in-detail/)은 flat 기준축과 재지향 원리를 제공한다. 단순히 임의 두 world normal을 넣는 연산과는 구분해야 한다.
- Height의 음각 반전과 디코딩된 tangent Normal의 XY 동시 반전 설명은 높이장 기울기의 수학과 부합한다. Normal sampler 뒤의 -1 곱과 인코딩된 0~1 색 채널의 반전은 혼동하지 않아야 한다.
- [Draw Material to Render Target 공식 API](https://dev.epicgames.com/documentation/unreal-engine/BlueprintAPI/Rendering/DrawMaterialtoRenderTarget)는 실재한다. Render Target의 gamma/포맷·출력 공간·노멀 압축 및 실제 5.8 자산 생성 메뉴는 실행 검증하지 않았다. Texture Variation/WorldAlignedNormal_HighQuality의 5.8 자산 세부도 이번에 확정하지 않았다.

## 04_StopMotion_Animation

검토일: 2026-11-23. 원문 1~348행 기준. 판정: **수정 필요**. 60fps 렌더와 12Hz 포즈를 분리하는 설계 원리는 타당하지만, 제안 스케줄러의 동기화와 아래 단정은 아직 성립하지 않는다.

### 04-01. 전역 OnStep과 URO의 동기화를 구현한 것으로 서술

- **심각도: 높음**
- **위치:** 요약 14~15행, 권장안 119~128행, 7.4 283~288행.
- **문제:** MPC 업데이트는 머티리얼 값을 바꾸지만 AnimGraph 평가 프레임을 제어하지 않는다. 프레임 기반 URO의 rate를 5로 정하는 것과 시간 기반 OnStep에 평가를 맞추는 것은 별개다. 원문에 Shift·tick 순서·동적 URO 파라미터 재설정 등 연결 절차가 없으므로 “평가는 OnStep 프레임에만”이라는 결과가 보장되지 않는다. Created delegate에서 한번 설정하는 방식의 지속성도 검증되지 않았다.
- **근거 URL:** [공식 5.8 FAnimUpdateRateParameters](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FAnimUpdateRateParameters?lang=en-US) — UpdateRate/EvaluationRate/ShiftBucket과 skip/interpolate 상태가 구분됨. [Epic 개발자 예시](https://forums.unrealengine.com/t/making-bones-teleport-in-an-exporter-skeletal-animation/2543609) — Created delegate의 예시는 MaxEvalRateForInterpolation을 설정하는 예시이며 전역 시계 동기화 구현은 아님.
- **수정 제안:** “60fps 고정 URO 룩 프로토타입”과 “가변 FPS에서도 전역 12Hz와 동기화할 스케줄러 설계”를 분리한다. 후자는 평가 프레임·누적 delta·보간·Shift·tick 순서를 기록한 검증 과제로 남긴다. MPC만으로 포즈 동기화가 완성된다고 쓰지 않는다.

### 04-02. 히치 시 전역 스텝 시계가 실제 시간에서 뒤처짐

- **심각도: 중간**
- **위치:** 121행의 단일 `if`와 StepIndex 1회 증가.
- **문제:** 한 프레임이 두 스텝 이상 길어져도 하나만 증가시켜 다음 프레임들에서 밀린 스텝을 순차 처리한다. 이는 본문이 권장한 시간 기반 12Hz의 최신 샘플 시각과 다르며, 큰 히치 후 한동안 프레임마다 boiling이 바뀔 수 있다. 수식 자체에서 확인되는 논리 문제다.
- **근거 URL:** [공식 URO 시간 누적·catch-up 설명](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FAnimUpdateRateParameters?lang=en-US) — 시간 누적과 평가율을 별개로 취급하는 참고. 구체적인 오류는 원문 121행의 산술로 판정.
- **수정 제안:** 경과한 전체 스텝 수와 나머지를 계산해 최신 StepIndex를 선택하는 정책, 또는 모든 스텝 이벤트를 처리할 정책을 명시한다. 렌더할 포즈와 Notify/게임 이벤트의 catch-up 정책도 분리한다. 이 리뷰에서는 코드를 작성하지 않는다.

### 04-03. Pixel boiling이면 TSR 문제 없다는 단정

- **심각도: 높음**
- **위치:** 154행.
- **문제:** 속도 벡터가 없는 UV/Normal 애니메이션도 TSR의 temporal accumulation·flickering 판정과 충돌한다. “형상 불변 → TSR/모션블러 문제 없음”은 성립하지 않는다.
- **근거 URL:** [공식 TSR — Materials with Pixel Animation](https://dev.epicgames.com/documentation/en-us/unreal-engine/temporal-super-resolution-in-unreal-engine) — 5.8 표시 색인에서 opaque texture panning의 무속도 픽셀 애니메이션이 ghosting을 유발할 수 있고 `Has Pixel Animation` 설정을 제공한다고 설명.
- **수정 제안:** “기하 변위 속도 오류는 줄지만 pixel animation의 TSR ghosting은 별도 테스트 필요”로 바꾼다. Has Pixel Animation on/off와 여러 boiling 진폭·주기를 비교한다.

### 04-04. CustomRotator의 회전 단위와 Normal 방향 보정 누락

- **심각도: 중간**
- **위치:** 7.1, 242~247행.
- **문제:** `Rand01 × 6.2832`는 라디안 값인데 `Rotation Angle(0..1)`은 1이 한 바퀴다. 여러 번 회전하는 값으로도 결과는 나오지만 의도한 0~1 회전 매핑이 아니며 분포도 바뀐다. UV를 회전한 Normal의 XY 방향 보정도 그래프에 없다.
- **근거 URL:** [공식 CustomRotator 설명](https://dev.epicgames.com/documentation/unreal-engine/texturing-material-functions-in-unreal-engine) — 1=360도. [RNM 원저자의 방향 벡터 설명](https://blog.selfshadow.com/publications/blending-in-detail/) — Normal은 색과 달리 방향으로 다뤄야 함.
- **수정 제안:** CustomRotator에는 Rand01을 그대로 회전 fraction으로 사용한다. Normal 텍스처의 좌표 회전에 맞춘 벡터 보정을 명시하거나 오프셋만 사용하는 기본안으로 한정한다.

### 04-05. 포즈 홀드 프레임의 속도를 0으로 일반화

- **심각도: 중간**
- **위치:** 188·192행과 권장안 129·133행의 관계.
- **문제:** component/캡슐 이동과 카메라를 60Hz로 유지하면 local bone pose가 홀드돼도 화면상 motion vector는 0이 아닐 수 있다. 따라서 나머지 4프레임의 blur=0이라는 설명도 정지 component/정지 camera라는 조건이 필요하다.
- **근거 URL:** [공식 TSR의 motion vector/reprojection 설명](https://dev.epicgames.com/documentation/en-us/unreal-engine/temporal-super-resolution-in-unreal-engine), [원문 인용 모션블러 스레드](https://forums.unrealengine.com/t/is-it-possible-to-disable-camera-motion-blur-but-leave-object-motion-blur-intact/530067) — 카메라 움직임도 벡터에 관여함.
- **수정 제안:** bone 변형 속도, component transform 속도, camera motion을 분리한다. 모션블러 끄기는 유효한 아트 선택이지만 잘못된 0 속도 전제와 분리한다.

### 04-06. 루트모션·Notify를 “평가 12Hz”에 일괄 귀속

- **심각도: 중간**
- **위치:** 201·203행.
- **문제:** URO는 animation Update와 pose Evaluation을 구분하며 서로 다른 레이트를 가질 수 있다. pose evaluation이 12Hz라는 사실만으로 Notify 발화와 루트모션 소비/캡슐 이동도 반드시 12Hz가 된다고 단정할 수 없다. 인용 UE-42117도 영향 버전이 4.14.3/4.15인 오래된 이슈다.
- **근거 URL:** [공식 5.8 URO API](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FAnimUpdateRateParameters?lang=en-US) — UpdateRate/EvaluationRate·root motion interpolation 구분. [UE-42117](https://issues.unrealengine.com/issue/UE-42117) — 영향 버전/상태 확인.
- **수정 제안:** Update·Evaluation·보간·RootMotionMode를 명시한 조합별로 검사한다. 오래된 이슈에는 버전차를 붙이고 5.8 재현 증거로 쓰지 않는다. 시간 진행과 최종 시각 포즈 홀드를 분리하는 설계를 우선 검토한다.

### 04-07. Budget Allocator 등록 제외와 `bNeverThrottle`을 혼동

- **심각도: 중간**
- **위치:** 103행.
- **문제:** 인용 개발자 답변은 bNeverThrottle을 “최소한 interpolate는 하게 하는” 용도로 설명한다. 등록 제외 또는 반드시 매 프레임 full update하는 의미로 읽으면 잘못이다. 스톱모션에서는 해당 보간도 원하지 않을 수 있다.
- **근거 URL:** [Epic 개발자 답변 #3](https://forums.unrealengine.com/t/animationbudgetallocator-doesnt-utilize-interpolation-on-registered-components-and-it-feels-like-framerate-drop-what-is-a-proper-way-to-address-it/2663219) — SetComponentSignificance의 플래그와 interpolation bucket 설명.
- **수정 제안:** allocator에서 제외하는 선택과 allocator 안에서 skip을 제한하는 선택을 구분한다. 주인공을 고정 스타일 스케줄러로 관리하는 권고는 유지하되 정확한 등록/플래그 의미를 사용한다.

### 04-08. URO 파라미터 이름 오기 및 버전 불명확한 단정

- **심각도: 낮음**
- **위치:** 84·340행 `BaseVisibleDistanceFactorThresholds`, 요약 11행의 “전용 신기능은 없다”.
- **문제:** 실제 공개 이름은 철자가 특이하게도 `BaseVisibleDistanceFactorThesholds`다. 또한 릴리스 노트 전문을 못 읽은 상태의 “발견 못함”(32행)을 요약에서 기능 부재로 바꿨다.
- **근거 URL:** [공식 5.8 FAnimUpdateRateParameters](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FAnimUpdateRateParameters), [5.8 출시 공지](https://forums.unrealengine.com/t/unreal-engine-5-8-released/2729274).
- **수정 제안:** 식별자 철자를 실제 API대로 고친다. 신기능은 “직접 확인한 자료에서 발견하지 못함”으로 통일한다. SetTrailMode 시그니처는 5.8 API 목록으로 보강할 수 있다.

### 04-09. 24fps Step과 on twos를 자동으로 동일시

- **심각도: 낮음**
- **위치:** 매핑 표 218행.
- **문제:** 24fps 자산의 모든 프레임에 서로 다른 포즈가 있으면 Step이어도 초당 24포즈다. 12Hz/on twos가 되려면 두 샘플씩 같은 포즈를 유지하거나 실제 샘플 시간을 양자화해야 한다.
- **근거 URL:** [공식 EAnimInterpolationType](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EAnimInterpolationType?lang=en-US) — Step은 키 사이 보간 방식. [Aardman 인터뷰](https://postmagazine.com/publications/2024/november-december-2024/animation-wallace-gromit-vengeance-most-fowl/) — 두 프레임마다 동작 변경이라는 별도 시간 조건.
- **수정 제안:** `24fps 샘플 중 연속 두 샘플의 포즈 동일 + Step` 또는 `12fps 샘플 + Step`으로 조건을 명시한다.

### 04-10. 오브젝트별 모션블러 불가라는 결론의 인용 범위 부족

- **심각도: 낮음**
- **위치:** 요약 17행, 189행, 221행.
- **문제:** 인용 스레드는 camera blur만 끄고 object blur는 유지하는 다른 문제를 다루며 엔진/플러그인 우회도 논의한다. 이 자료만으로 UE 5.8의 모든 머티리얼/렌더 경로에서 오브젝트별 제어가 불가능하다고 증명하지는 못한다.
- **근거 URL:** [원문 인용 스레드](https://forums.unrealengine.com/t/is-it-possible-to-disable-camera-motion-blur-but-leave-object-motion-blur-intact/530067) — 2022~2023 논의라는 버전차 있음.
- **수정 제안:** “일반 opaque 캐릭터의 기본 노출 설정에서 검증된 per-object opt-out을 확보하지 못함”으로 범위를 줄인다. 전역 Amount=0 권고와 기능 부재 주장을 분리한다. 속도 버퍼를 임의로 제거하면 TSR도 영향받으므로 해결책으로 단정하지 않는다.

### 요청된 API·기능 확인 결과와 한계

- [EAnimInterpolationType::Linear/Step](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EAnimInterpolationType?lang=en-US), [FAnimUpdateRateParameters의 bInterpolateSkippedFrames·SetTrailMode·SetLookAheadMode](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FAnimUpdateRateParameters?lang=en-US)는 5.8 표시 공식 API에서 확인했다. Step과 URO의 skipped-frame 보간 충돌은 [2025년 Epic 개발자 답변](https://forums.unrealengine.com/t/making-bones-teleport-in-an-exporter-skeletal-animation/2543609)이 뒷받침한다. URO가 켜져 있어도 skip·보간이 발생하지 않는 경우까지 항상 깨진다는 뜻은 아니다.
- `a.URO.Enable/Draw/ForceAnimRate/ForceInterpolation/DisableInterpolation`은 [공식 CVar Reference](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-console-variables-reference)에도 실재한다. 현재 5.9 문서이므로 5.8 기본값을 새로 확정한 것은 아니다. ForceAnimRate의 설명은 “지원 가능한 메시” 조건이 있어 전역 명령 두 개만으로 모든 메시의 최종 평가율이 보장되지는 않는다.
- [Animation Budget Allocator](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-budget-allocator-in-unreal-engine)는 예산/중요도 기반 기능이므로 이를 고정 12Hz 타이머의 대체물로 삼지 않는 판단은 타당하다. [MPC](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-parameter-collections-in-unreal-engine)의 1024 scalar/1024 vector와 전역 값 전달도 공식 설명과 일치한다.
- [UPrimitiveComponent의 SetCustomPrimitiveDataFloat](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UPrimitiveComponent/SetCustomPrimitiveDataFloat)는 실재한다. CPD는 개체별 데이터 전달 기능이며 모든 Skeletal Mesh의 draw call 병합을 보장하는 기능으로 확대 해석하면 안 된다. 실제 기본값/직렬화와 5.8 batching 결과는 실행 미검증이다.
- [Lock to Display Rate의 SetMaxFPS 동작](https://forums.unrealengine.com/t/sequencer-lock-to-display-rate/2713942)은 개발자 설명과 일치한다. 따라서 60fps 게임플레이에서 낮은 Display Rate로 묶지 않는 권고는 타당하다. Sequencer의 `Bake + Constant` 유사 stepped 워크플로는 F-01에 별도로 정리했다.
- `Teleport To Explicit Time`의 notify/root-motion 설명은 [공식 5.1 문서](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/AnimNode_SequenceEvaluator?application_version=5.1)에 근거가 있다. 다만 sync group은 진행을 강제할 수 있어 예외가 있으며, 5.8에서의 전체 동작을 검증한 것은 아니다. MRQ의 URO 강제 off 및 물리/cloth·post-process AnimBP·모프 홀드 조합도 이번에 실행 확인하지 않았다.

## 문서 간 모순

아래는 개별 지적의 통합 정리다. 같은 결함을 별도의 독립 발견 건수로 중복 계산하지 않는다. 위치는 위 검토 시점의 행 번호다.

### X-01. WPO 그림자 반영 여부

- **심각도: 높음**
- **위치:** F 82행 ↔ 03 98~117행, 05 102행.
- **문제:** F는 WPO가 기본 그림자에 반영되지 않는다고 하고, 03/05는 VSM이 WPO로 무효화·재렌더된다고 한다. 둘을 동시에 구현 전제로 삼을 수 없다.
- **근거 URL:** [공식 VSM](https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-shadow-maps-in-unreal-engine).
- **수정 제안:** 래스터/VSM·DF·HW RT·Collision별로 지원표를 하나로 통합한다. F-02와 03-07을 반영한다.

### X-02. 음각 Normal을 만드는 단계

- **심각도: 중간**
- **위치:** F 79행 ↔ 02 17·52·172행.
- **문제:** F는 반드시 Height 단계에서 반전해야 한다고 하고, 02는 tangent Normal XY 반전도 가능하다고 한다.
- **근거 URL:** [높이 미분과 Normal 생성의 공식 설명](https://dev.epicgames.com/documentation/en-us/unreal-engine/bump-mapping-without-tangent-space-in-unreal-engine).
- **수정 제안:** 높이장에서 파생한 Normal에는 디코딩된 XY 동시 반전이 가능하다는 제한적 수학적 설명으로 통일한다. G만 반전하는 규약 변환과 구분한다.

### X-03. 프로시저럴 Noise의 texture lookup 비용

- **심각도: 중간**
- **위치:** 05 120행 ↔ 02 71~74행, F 72행.
- **문제:** 05는 Simplex/Gradient Noise의 메모리·대역폭이 없다고 하지만 다른 문서는 Texture Based 모드의 lookup 비용을 기록한다.
- **근거 URL:** [공식 Noise 옵션별 비용](https://dev.epicgames.com/documentation/unreal-engine/utility-material-expressions-in-unreal-engine?lang=pt-BR).
- **수정 제안:** ALU 전용과 Texture Based를 분리한 동일 표를 사용한다. 77 instructions/4 lookups의 주어는 Simplex(Texture Based)로 맞춘다.

### X-04. Height→Normal 함수의 입력 타입과 평가 구조

- **심각도: 높음**
- **위치:** 03 50·209행, F 138행 ↔ 02 256~272행 및 232·340행.
- **문제:** `NormalFromHeightmap`을 스칼라 Noise/합성 Height 변환에 쓰는 제안과 TextureObject 전용이라는 설명이 충돌한다. PreparePerturbNormalHQ도 위치와 Height 값이 문서마다 뒤섞였다.
- **근거 URL:** [공식 Procedurals](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedurals-material-functions-in-unreal-engine), [공식 Bump 함수 설명](https://dev.epicgames.com/documentation/en-us/unreal-engine/bump-mapping-without-tangent-space-in-unreal-engine).
- **수정 제안:** TextureObject 기반, scalar DDX/DDY 기반, 세 위치 Height 평가 기반을 공통 도식으로 분리한다. 타입 불일치 경로는 삭제하고 모호한 실제 핀은 미확인으로 표시한다.

### X-05. Pre-skinned Normal의 API 이름과 공간 보정

- **심각도: 중간**
- **위치:** 02 114·324~330행 ↔ 03 81·87행, 04 257~262행.
- **문제:** 02의 API 이름은 03과 다르며 공식 클래스와도 다르다. 또한 스칼라 Noise를 참조 포즈에 고정하는 WPO 설계와 참조 포즈에서 생성한 방향 Normal을 스키닝시키는 문제를 같은 “미끄러짐 방지”로 통합하면 잘못된 그래프가 된다.
- **근거 URL:** [5.8 PreSkinnedNormal API](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionPreSkinnedNor-?application_version=5.8), [Epic 개발자의 Pre/Post 위치·법선 설명](https://forums.unrealengine.com/t/is-there-a-way-to-add-local-position-offset-in-material/2652029).
- **수정 제안:** 공식 API 이름을 통일하고, 고정할 scalar 패턴과 변환할 vector 방향을 별도로 정의한다. 캐릭터 Normal의 기본안은 검증된 UV 경로로 유지한다.

### X-06. 베이크 후 “런타임 0”의 의미

- **심각도: 중간**
- **위치:** 03 9·77행, 02 164~165·365행 ↔ 05 119·122행.
- **문제:** 일부 문서는 굽기 후 비용이 0 또는 없다고 쓰지만 05는 베이크 texture sample의 대역폭 비용을 인정한다. 지오메트리 굽기에도 렌더/스트리밍 비용은 남는다.
- **근거 URL:** [Epic Noise 베이크 설명](https://www.unrealengine.com/en-US/tech-blog/getting-the-most-out-of-noise-in-ue4), [공식 Nanite 콘텐츠 문서](https://dev.epicgames.com/documentation/unreal-engine/working-with-naniteenabled-content).
- **수정 제안:** “런타임 생성·변위 평가의 추가 비용 제거”로 표현을 통일하고 텍스처 조회/지오메트리 비용을 별도로 기록한다.

### X-07. Stepped 처리 가능 여부

- **심각도: 중간**
- **위치:** F 88행의 불가 ↔ 04 216행의 근사.
- **문제:** 같은 목적의 기능을 F는 직접 대응 부재를 이유로 불가, 04는 시간 양자화/베이크를 근사로 분류한다. 두 문서 모두 UE Curve Editor Bake Filter의 구체적 사용을 빠뜨렸다.
- **근거 URL:** [5.8 Bake Filter API](https://dev.epicgames.com/documentation/unreal-engine/API/Editor/CurveEditor/UCurveEditorBakeFilter?application_version=5.8).
- **수정 제안:** 기능 목적은 근사 가능, Blender와 같은 비파괴 modifier 스택의 직접 동등성은 미확인으로 분리한다. Bake + Constant를 양쪽 매핑에 추가한다.

### 공통 인계 누락

03은 VSM Tessellation CVar 이름을 미확인으로 남겼고 05는 `r.Shadow.Virtual.Nanite.AllowTessellationDirectional/Local`을 제시한다. 이는 곧바로 기술 모순은 아니지만 통합본에서 같은 상태표로 정리해야 한다. 01의 Substrate 기본값·SSS Profile/Wrap 설명과 02/F의 미확인 항목도 서로 자동으로 검증을 완료한 것으로 취급하면 안 된다. 버전 없는 공식 URL의 5.8/5.9 혼재와 릴리스 노트의 지역화 경로 불일치는 전체 문서가 공유하는 근거 추적 문제다.

이번 추가 검토에서는 **03·05·F·02·04 및 문서 간 모순 섹션만 이 리뷰 파일에 추가**했다. 대상 원문·참고문헌 파일·프로젝트에는 쓰지 않았으며 코드 작성·설치·에디터 실행을 하지 않았다. 각 `hc send`는 요청대로 시도했지만 로컬 Windows 파이프 접근 거부로 전달되지 않았다.

### 검토 후 개정본 확인

2026-11-23 14:26~14:28 재열람 기준. 원문이 병행 개정되고 있으므로 이는 해당 시점의 확인 기록이며, 이후 판본까지 승인한다는 뜻은 아니다. 최초 지적은 이력으로 보존했다. 반영 여부는 본문과 반영 기록을 대조한 문서 검토이며 Unreal 5.8 실행 검증이 아니다.

| 문서 | 개정본에서 확인한 주요 반영 | 남은 확인 범위 |
|---|---|---|
| 01 | r2에 Slab 출력 연결, Shading Model 분기 전제, SSS Profile/Wrap 구분 및 수치·근거 제한 반영 | 실제 5.8 머티리얼 핀과 렌더 경로 검증은 별도 |
| 03 | Nanite 변위의 셰이딩 노멀 미갱신, Geometry Script Beta, WPO/VSM 관계, Height 입력 타입, 베이크 잔존 비용 정정 | HQ 실제 핀, LQ 접근성, 5.9 Surface Cache 근거를 5.8로 확대하지 않기 |
| 05 | High=2 비교, Texture Based Noise 조회 비용, BC4 설정, 거리 fade 비용 한계, MegaLights 부대 비용, Lumen 성능 지표 구분, AO 전제와 프로파일러 버전 한계 반영 | 아래 R-03의 새 Noise 표 오류, 5.8 도구 UI·정확한 프로파일 조건 |
| F | Stepped를 근사로 변경하고 Bake+Constant 추가, WPO 그림자와 충돌 분리, 세 위치 Height 평가, WorldAlignedTexture 출력 타입, 제한적 XY 반전 및 Aardman 일반화 정정 | 아래 R-01~R-02·R-04, 5.8 실제 함수 핀 |
| 02 | PreSkinnedNormal API 이름, scalar/TextureObject 경로 분리, LQ 비공개 고지, HQ 세 위치 평가, 스칼라 좌표 고정과 방향 Normal 보정 구분, 베이크 비용 정정 | 캐릭터 Normal 방향의 실제 변형·공간 검증, WorldAlignedNormal 출력 공간 |
| 04 | 전역 시계와 URO 동기화 미설계 명시, 누락 스텝 정책, pixel animation/TSR 위험, CustomRotator 단위, 월드 이동 속도, URO Update/Evaluation 구분 등을 본문에서 정정 중인 것을 확인 | 고정 60fps 룩 프로토타입과 제품용 12Hz 스케줄러는 별도 검증. 현재 수정 중인 본문을 완성·실증으로 판정하지 않음 |

X-01~X-07은 최초 문서 간 불일치의 이력이다. 개정본에서 상당 부분 해소됐지만, 아래 잔여 사항이 있으므로 통합본 전체를 검증 완료로 간주하면 안 된다.

#### R-01. 개정 F에 새로 남은 Lumen HWRT/WPO 제한의 잘못된 귀속

- **심각도: 중간**
- **위치:** 개정 `F_Blender_Mapping.md` 표 #14(82행), §5 통합표(199행), F-02/X-01 반영 기록.
- **문제:** “Lumen HWRT에는 WPO 미지원”이라고 덧붙였지만, Lumen Technical Details의 해당 제한은 **Software Ray Tracing** 절에 속한다. 인용한 Ray Tracing Performance Guide는 Static Mesh WPO의 기본 미반영과 opt-in/BLAS 비용을 설명한다. 같은 표의 HWRT opt-in 설명 및 03·05의 경로 구분과도 충돌한다.
- **근거 URL:** [Lumen의 Software RT 제한 절](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine), [WPO의 RT opt-in 설명](https://dev.epicgames.com/documentation/unreal-engine/ray-tracing-performance-guide-in-unreal-engine?lang=en-US). 이번 검색 색인은 둘 다 **5.9**로 표시되므로 5.8 동작 확정 자료로 사용하지 않는다.
- **수정 제안:** HWRT 전체 미지원 문장을 삭제하고 SWRT/DF 제한으로 귀속한다. 5.8의 Static Mesh opt-in, Skeletal/Nanite/인스턴스별 지원은 각각 근거와 미확인 상태를 유지한다.

#### R-02. 개정 03·F의 PerturbNormalLQ 사용 안내가 02의 정정과 아직 다름

- **심각도: 중간**
- **위치:** 개정 03 Q1(a-2)·4-A·4-D(54·237·283행), F 표 #8 및 그래프·테스트(76·152·165·212행) ↔ 개정 02 G3-a(299행).
- **문제:** 02는 LQ가 참고용이며 Material Function Library에 노출되지 않는다는 공식 고지를 반영했지만, 03/F는 여전히 바로 삽입할 수 있는 함수처럼 안내한다. 원리의 실재와 5.8 에디터에서의 함수 접근 가능 여부는 다른 검증 항목이다.
- **근거 URL:** [공식 Bump Mapping 설명](https://dev.epicgames.com/documentation/en-us/unreal-engine/bump-mapping-without-tangent-space-in-unreal-engine), [동일 고지가 있는 4.27 문서](https://dev.epicgames.com/documentation/en-us/unreal-engine/bump-mapping-w/o-tangent-space?application_version=4.27). 전자는 현행판, 후자는 버전차 자료이며 5.8 에셋 경로는 직접 확인하지 못했다.
- **수정 제안:** 공통 이름을 “DDX/DDY 수식(LQ 원리)”로 쓰고, 엔진 함수를 직접 쓰는 경로는 5.8 검색·에셋 접근 확인 전까지 미확인으로 둔다.

#### R-03. 개정 05의 새 비용 표가 Gradient 수치를 Simplex의 버전 변화로 오인

- **심각도: 중간**
- **위치:** 개정 05 Q4 Noise Function별 표(134행 부근) 및 05-02 반영 기록.
- **문제:** Simplex에 “구 77/4 → 신 비타일 61/8·타일 74/8”이라는 버전 변화를 추가했다. 그러나 공식 Utility 설명에서 61/74와 8 lookups는 **Gradient(Texture Based)**이며 Simplex는 77/4·타일 불가다. 4.27에도 같은 구분이 있어 신·구 Simplex 차이라는 결론을 뒷받침하지 않는다. 검색된 5.5 ENoiseFunction 자동 생성 표는 이름이 여러 행에서 동일하게 반복돼, 행 경계가 손상된 API 발췌를 곧바로 모드/버전 변경으로 읽기 어렵다.
- **근거 URL:** [현행 Utility의 모드별 구분(검색 색인 5.9)](https://dev.epicgames.com/documentation/en-us/unreal-engine/utility-material-expressions-in-unreal-engine), [4.27의 같은 구분](https://dev.epicgames.com/documentation/en-us/unreal-engine/utility-expressions?application_version=4.27), [5.5 ENoiseFunction 생성 표](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/Materials/ENoiseFunction?application_version=5.5).
- **수정 제안:** 61/74·8을 Gradient 행으로 옮기고 Simplex의 신·구 변화 단정을 제거한다. 문서상 대략값과 5.8 실측은 계속 구분한다. 5.8 구현 변화라는 별도 근거가 발견되면 원문 enum과 함수별 행을 확인한 뒤 추가한다.

#### R-04. Stepped의 비파괴 대응 유무에 대한 요약·본문 불일치

- **심각도: 낮음**
- **위치:** 개정 F 요약 3(13행) ↔ 표 #20(88행).
- **문제:** 표는 비파괴 Stepped 스택의 직접 동등성을 미확인으로 적절히 제한했지만, 요약은 “비파괴 모디파이어는 없지만”으로 부재를 다시 단정한다. Bake+Constant의 실재는 다른 비파괴 기능이 없다는 증거가 아니다.
- **근거 URL:** [5.8 Bake Filter API](https://dev.epicgames.com/documentation/unreal-engine/API/Editor/CurveEditor/UCurveEditorBakeFilter?application_version=5.8). 이 URL은 Bake 기능의 근거이며 비파괴 대안 전체의 부재를 증명하지 않는다.
- **수정 제안:** 요약도 “Blender와 동일한 비파괴 스택의 직접 대응은 미확인이나, Bake+Constant로 결과를 근사할 수 있다”로 통일한다.
