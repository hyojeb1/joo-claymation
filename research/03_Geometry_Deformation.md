# 03. Geometry Deformation — 점토 굴곡/변형 기법 비교 (UE 5.8)

> 작성: Agent C / 접근일 2026-11-23 / Research Only
> 검증 방식 주의: dev.epicgames.com 문서 페이지는 Cloudflare 챌린지 때문에 curl로 본문을 직접 받지 못했다. 그래서 `[확인: URL]` 태그는 **검색 엔진이 색인한 해당 공식 페이지 본문 발췌로 확인한 것**을 뜻한다. 페이지 전체 열람은 아니다. 자세한 내용은 문서 끝 "검증 실패/미확인 항목"을 참고.

## 요약

- **UE 5.8은 정식 출시되었다** (5.8.1, 5.8.2 핫픽스 존재). 5.8 릴리스 노트에서 이 과제와 직접 관련된 항목은 세 가지이다: Nanite Tessellation의 VSM 런타임 비활성화 CVar 추가, AMD 렌더링 버그 수정, Skeletal Editor의 Morph Target 편집 기능 확장 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes].
- **권장 1순위는 "모델링 단계에서 굴곡을 지오메트리에 굽기"이다.** Modeling Mode의 Displace(Perlin) 툴이나 DCC 스컬프트로 만든다. 이렇게 하면 **런타임 변위 평가와 그로 인한 VSM 캐시 무효화가 줄어든다.** 다만 추가된 지오메트리의 디스크·스트리밍·렌더 비용은 그대로 남는다. Collision과 Distance Field도 굽힌 메시에서 별도로 생성하고 품질을 검증해야 한다 (03-02 반영).
- **WPO는 저주파의 "살아있는 굴곡"과 boiling(프레임별 미세 변화)에만 제한적으로 쓴다.** WPO는 법선을 재계산하지 않는다. Bounds는 자동으로 충분히 확장되지 않을 수 있다(Max WPO Displacement/Bounds Scale 필요). **VSM 캐시는 무효화를 유발한다.** 오프라인에서 생성되는 Mesh Distance Field(Lumen SW RT·DFAO)와 Collision은 변형을 반영하지 않는다 (03-07 반영).
- **고주파(지문·주름)는 지오메트리가 아니라 Normal/Height 셰이딩으로 처리한다** (Agent B 영역). 정점 밀도로 이를 표현하려면 비용이 지나치게 크다.
- **Nanite Tessellation은 공식 문서상 여전히 Experimental이다.** 5.8에서 Production Ready로 바뀌었다는 근거를 찾지 못했다. Skeletal Mesh에서의 동작도 확인되지 않았다. 따라서 **캐릭터에는 채택하지 않는다.** 정적 배경 소품에는 테스트 후 선택적으로 쓸 수 있다.
- **캐릭터(Skeletal Mesh)의 표정·찌그러짐은 Morph Target + 본 애니메이션으로 처리하고, 노이즈 좌표는 `PreSkinnedLocalPosition`으로 고정한다.** 단, Nanite Skeletal Mesh는 Morph Target을 지원하지 않는다는 보고가 있으므로 캐릭터는 비-Nanite로 운용할 것을 권장한다.
- Blender의 Displace Modifier는 CPU에서 동작하는 실제 지오메트리 변형이다. WPO는 GPU 버텍스 셰이더에서 렌더링만 바꾸는 오프셋이다. 이 차이 때문에 법선, 콜리전, 그림자 처리가 근본적으로 다르다.

---

## 1. 기법별 비교

| 기법 | 실행 시점 | 법선 갱신 | Collision 반영 | VSM 캐시 | Lumen(SW RT) | UE 5.8 상태 | 점토 용도 적합성 |
|---|---|---|---|---|---|---|---|
| **World Position Offset (WPO)** | 매 프레임 GPU 버텍스 셰이더 | ✕ (수동 계산 필요) | ✕ | 무효화 유발(설정으로 억제 가능) | ✕ (Distance Field가 WPO를 모름) | 정식 | 저주파 굴곡·boiling |
| **Vertex Color Mask** | WPO 입력 마스크 | – | – | – | – | 정식 | 변형 영역 제한 |
| **Procedural Noise (Material)** | 셰이더 연산 | – | – | – | – | 정식 | WPO 구동원(비용 큼) |
| **Morph Target** | CPU/GPU 블렌드(오프라인 저장된 델타) | 델타 법선 포함 / Skin Cache Recompute Tangents | ✕(Physics Asset 기준) | Skeletal 동적 | ✕ 스키닝 삼각형 추적 미지원 (Screen Traces로만 일부 기여, HW RT는 추적 가능) | 정식, 5.8 편집 툴 확장 | 표정·눌림·찌그러짐 |
| **Skeletal Mesh Deformation (본/Deformer Graph)** | GPU 스키닝 / Compute | ✓ (스키닝) | Physics Asset | 동적 | 제한적 | Deformer Graph: 5.1 Beta(현 상태 미확인) | 스쿼시&스트레치 |
| **Modeling Tools (Displace, Sculpt)** | 에디터 오프라인 | ✓ | △ (굽힌 메시로 콜리전 재생성·검증 필요) | 정적 캐싱 | △ (DF 재생성 필요, 해상도·얇은 형상 제약) | 정식 | **기본 굴곡 굽기 1순위** |
| **Geometry Script** | 에디터(Editor Utility) 굽기 / 런타임은 Game Thread CPU | ✓ (재계산 함수 있음) | △ (갱신 시 재생성) | 갱신 시 무효화 | 갱신 시 | **Beta** (공식 User Guide 기준) | 배치 생성·변형 자동화 |
| **Virtual Heightfield Mesh** | RVT 높이 기반 지형 | – | ✕ | – | – | Experimental 플러그인 | 지형 전용, 비권장 |
| **Nanite Tessellation (런타임 Displacement)** | 런타임 GPU 테셀레이션 | **✕** (셰이딩 불변: 대응 Normal Map 또는 변위 미분 기반 법선 필요) | ✕ | 비용 큼(5.8에서 VSM 비활성 CVar 추가) | – | **Experimental** | 정적 배경 한정 실험 |
| **Nanite Static Displacement (오프라인 어댑티브 테셀레이터)** | 에디터에서 Displacement Map을 Nanite 메시에 굽기 | 굽기 결과 메시 기준 (셰이딩 디테일은 Normal Map 병행 권장) | △ | 정적 캐싱 | △ | **Experimental** | 정적 소품 굽기 후보 |

근거:
- WPO는 정점을 이동시킬 뿐 법선을 갱신하지 않는다 [확인: https://answers.unrealengine.com/questions/247152/view.html (Epic 포럼 답변)] [확인: https://forums.unrealengine.com/t/worldnormal-ignores-world-position-offset/322815].
- WPO는 Collision에 반영되지 않는다 [확인: https://forums.unrealengine.com/t/world-position-offset-and-mesh-collision/123726]. 예외로 Landscape에는 "Bake Material Position Offset Into Collision" 옵션이 있다. 다만 머티리얼을 재컴파일해야 반영되고 관련 버그 보고도 있다 [확인: https://issues.unrealengine.com/issue/UE-150916].
- Modeling Mode의 Displace 툴(Deform 카테고리)은 먼저 Subdivision을 적용한 뒤 정점을 이동시킨다. Perlin 모드는 "Offsets in the normal direction weighted by Perlin Noise"이고, 레이어마다 Frequency와 Intensity를 독립적으로 설정한다. Weight map으로 마스킹할 수 있다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/displace-tool-in-unreal-engine] [확인: https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/MeshModelingTools/FPerlinLayerProperties?lang=en-US].
- Geometry Script에는 `Apply Perlin Noise To Mesh`(Selection 지원)와 `Apply Displace From Texture Map`(Texture2D + UV Channel)이 있다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/BlueprintAPI/GeometryScript/Deformations/ApplyPerlinNoisetoMesh] [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/BlueprintAPI/GeometryScript/Deformations/ApplyDisplacefromTextureMap]. 법선 재계산 계열 함수(`Compute Tangents` 등)도 있다 [확인: https://dev.epicgames.com/documentation/unreal-engine/BlueprintAPI/GeometryScript/Normals/ComputeTangents?lang=en-US]. 문서 버전은 5.1~5.3 Python 레퍼런스가 섞여 있다 [버전차: 5.1~5.3 문서].
  - **상태:** 공식 Geometry Scripting Users Guide(현행)는 **Beta**로 표기하고 출시 시 주의를 경고한다. 5.1 가이드는 Experimental이었다. Blueprint 기반 지오메트리 처리는 Game Thread에서 실행된다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/geometry-scripting-users-guide-in-unreal-engine] [버전차: 현행 문서, 5.8 표기 여부 미확인]. 이 프로젝트에서는 **에디터 전용 굽기 자동화(Editor Utility)** 용도로 한정할 것을 권장한다. 패키지 런타임에서 쓸 수 있는 함수 범위는 별도로 확인해야 한다 [미확인].
- Virtual Heightfield Mesh는 엔진 소스 경로 `/Engine/Plugins/Experimental/VirtualHeightfieldMesh/` 아래에 있다 [확인: https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/VirtualHeightfieldMesh]. RVT 높이맵 기반 지형 렌더러이므로 캐릭터나 소품 굴곡에는 맞지 않는다. 5.8에서 deprecated인지는 [미확인]이다. 5.8은 지형 용도로 Mesh Terrains(Experimental)를 새로 도입했다 [확인: https://wccftech.com/unreal-engine-5-8-lumen-lite-60-fps-switch-2/ (보도)]. 따라서 이 프로젝트에서 VHM은 고려할 필요가 없다 [추정].
- Deformer Graph는 GPU 전용 버텍스 변형 파이프라인이고 Custom Compute Kernel(HLSL)을 쓴다. Deformer Graph를 사용하면 Skin Cache 경로를 사용하지 않는다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/deformer-graph-in-unreal-engine] [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/skeletal-mesh-rendering-paths-in-unreal-engine]. 5.1에서 Beta였으며 5.8 상태는 [미확인]이다.

---

## 2. 질문별 답

### Q1. WPO로 점토 굴곡 만들기

**가능 여부: 가능.** 표준 패턴은 `WPO = VertexNormalWS × (Noise(안정 좌표) − 0.5) × Amplitude × Mask` 이다.

**구현 난이도: 중.** 오프셋 자체는 쉽다. 어려운 부분은 아래 네 가지이다.
1. **법선 갱신.** WPO는 법선을 바꾸지 않는다. 따라서 굴곡이 실루엣에만 나타나고 셰이딩(하이라이트)에는 나타나지 않는다. 점토에서는 셰이딩 쪽이 더 중요하다. 해결 방법은 세 가지이다.
   - (a) **경로를 둘로 분리한다** (03-05 반영).
     - (a-1) **텍스처 Height 경로:** 노이즈를 Height 텍스처로 구운 경우에만 `NormalFromHeightmap`을 쓸 수 있다. 이 함수의 `Heightmap In` 입력은 스칼라 값이 아니라 **TextureObject**를 받는다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/procedurals-material-functions-in-unreal-engine]. 런타임 Noise 결과나 보간된 스칼라는 연결할 수 없다.
     - (a-2) **절차적 Noise 경로:** 같은 노이즈를 Pixel 단계에서 다시 평가한 스칼라 Height에 `DDX`/`DDY` 기반 `PerturbNormalLQ`(4-D 경로 ②)를 적용하거나, 세 위치에서 Height를 평가하는 `PerturbNormalHQ` 계열(4-D 경로 ③)을 적용한다. 구체적인 방법은 Agent B 문서를 참고한다.
     - `VertexInterpolator`로 보간한 정점 노이즈 값을 Height로 쓰면, 그 미분은 정점 간격에 따라 선형 보간된 값의 미분이다. 원래의 연속적인 노이즈 미분과 같지 않으므로 **품질이 정점 밀도에 묶인다**.
   - (b) 버텍스 단계에서 노이즈를 이웃 두 점에서 추가 샘플(유한차분)해 법선을 재구성하고, `VertexInterpolator`로 픽셀 단계에 전달한다 [추정: 일반적 기법, 공식 문서 미확인]. 노이즈를 3번 평가하므로 버텍스 비용이 약 3배가 된다 [추정].
   - (c) 저주파 굴곡은 진폭이 작으므로 법선 오차를 감수한다 [추정].
   - WPO 변형 뒤 법선을 재구성하는 공식 노드는 찾지 못했다 [미확인]. 커뮤니티에서는 NormalFromHeightmap(이 경우 Height가 텍스처여야 함)이나 Cross product 방식을 쓴다는 보고가 있다. 경로 구분은 4-D 공통 도식을 따른다 [확인: https://forums.unrealengine.com/t/setting-triangle-normal-low-poly-water/46116/2].
2. **안정 좌표.** World Position으로 노이즈를 샘플하면 오브젝트가 움직일 때 노이즈가 표면 위를 흘러간다. Static Mesh는 `LocalPosition`을 쓰고, Skeletal Mesh는 `PreSkinnedLocalPosition`을 쓴다 (Q4 참고).
3. **Bounds, Shadow, Collision** — Q5 참고.
4. **모션 벡터.** WPO가 시간에 따라 변하면(boiling) TSR/TAA에서 고스팅이 생길 수 있다. 머티리얼의 "Output Velocity"(WPO 기반 속도 출력) 설정과 `PreviousFrameSwitch` 노드로 속도를 보정한다. 커뮤니티 보고에 따르면 PreviousFrameSwitch는 WPO에만 적용되고 Displacement에는 적용되지 않는다 [확인: https://forums.unrealengine.com/t/previous-position-velocity-in-material-no-bp/417981] [버전차: UE4~5.1 포럼 정보]. 12fps 단위로 계단식으로 바뀌는 boiling은 변화 프레임에서 순간 속도가 튄다. 이 문제는 Agent D 문서와 연계해 테스트가 필요하다 [추정].

**결론:** WPO만으로 "점토 굴곡의 기본형"을 만드는 것은 권장하지 않는다. 기본형은 메시에 굽고, WPO는 그 위에 작은 진폭(수 mm~1cm 수준 [추정])의 **동적 성분**에만 쓴다.

### Q2. 저/중/고주파 Noise의 역할

| 대역 | 시각적 역할 | 권장 처리 방식 | 이유 |
|---|---|---|---|
| **저주파** (오브젝트 크기의 1/2~1/5 파장) | 손으로 빚은 비대칭, 덩어리감, "완벽하지 않은 구" | **메시에 굽기**(Modeling Displace/스컬프트) 또는 작은 진폭 WPO | 실루엣을 바꾸므로 지오메트리가 필요하다. 정점 밀도가 낮아도 표현된다. |
| **중주파** (수 cm, 손가락 누른 자국·도구 자국·작은 요철) | 손작업 흔적 | **Normal Map(베이크) + 선택적 Height**. 큰 소품은 메시 굽기도 가능 | 실루엣 기여가 작다. WPO로 하려면 정점 밀도가 높아야 한다. |
| **고주파** (mm, 지문·미세 결) | 클레이 정체성의 핵심 | **Normal/Height 셰이딩 전용** + Roughness 변조 | 정점으로 표현하면 수십만~수백만 정점이 필요하다 [추정]. Nanite Tessellation으로도 비용이 크다. |
| **시간 성분** (boiling) | 프레임마다 미세하게 달라지는 손자국 | 12fps 양자화된 시드로 Normal 오프셋/UV 지터 (+ 매우 작은 WPO) | Agent D와 연계 |

SouthernShotty 영상도 같은 분리 구조로 알려져 있다. Displacement Modifier가 저주파 형태를 만들고, Bump(지문, Noise)가 표면을 만든다. 이 내용은 브리프에서 제공된 개요 기준이며 영상을 직접 확인하지는 않았다 [미확인].

### Q3. 정점 밀도와 변위 품질

- 변위 품질은 **나이퀴스트 한계**를 따른다. 노이즈 파장 λ를 표현하려면 정점 간격이 λ/2 이하여야 하고, 실제로 매끈하게 보이려면 λ/4~λ/8 정도가 필요하다 [추정: 샘플링 이론 기반 일반론].
- 따라서 저주파 WPO는 게임용 중간 밀도 메시(캐릭터 1만~3만 삼각형 [추정])에서도 충분하다. 중주파 이상을 WPO로 하면 계단 현상, 앨리어싱, 셰이딩 깨짐이 생긴다.
- Modeling Mode의 Displace 툴은 먼저 Subdivision을 적용하므로 폴리곤 수가 빠르게 늘어난다. 공식 문서도 변위 효과를 텍스처(노멀맵)로 저장해 저해상도 메시에 쓰라고 권장한다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/displace-tool-in-unreal-engine].
- **Nanite 정적 메시**를 쓰면 런타임 변위 평가 없이 고밀도로 구운 굴곡을 배경 소품에 쓸 수 있다. Nanite의 렌더 삼각형 수는 화면 픽셀에 비례한다는 공식 설명이 있다. 그러나 **디스크 용량·스트리밍·지오메트리 메모리 비용은 소스 밀도에 따라 증가한다** [버전차: 현행(5.9 표기) Nanite Technical Details https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-technical-details]. Distance Field도 오프라인에서 생성되며 해상도와 얇은 형상에 제약이 있다 [버전차: https://dev.epicgames.com/documentation/unreal-engine/mesh-distance-fields-in-unreal-engine?lang=en-US]. 따라서 "고밀도 굽기 + Nanite"는 유력한 후보이지만 **비용이 0은 아니며** T9로 메시 크기·GPU 시간·충돌·DF 품질을 비교해야 한다 (03-02 반영).
- 정적 메시에는 Nanite의 **오프라인 어댑티브 테셀레이터**(Static Mesh Editor에서 Displacement Map을 구워 최적화된 Nanite 메시 생성, Trim Relative Error로 밀도 제어)도 쓸 수 있다. **공식 문서상 Experimental**이다 [확인: https://dev.epicgames.com/documentation/unreal-engine/working-with-naniteenabled-content] [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-virtualized-geometry-in-unreal-engine]. 이 기능은 런타임 변위 평가를 하지 않는다는 점에서 "Blender Displace Modifier 적용(Apply)"에 가장 가까운 대응이다. 굽힌 메시 자체의 저장·렌더 비용은 별개이다.

### Q4. Skeletal Mesh에서 변형 좌표계 안정화

- **`PreSkinnedLocalPosition` / `PreSkinnedNormal`** 머티리얼 표현식이 존재한다. API 클래스는 `UMaterialExpressionPreSkinnedPosition`, `UMaterialExpressionPreSkinnedNormal`, `UMaterialExpressionPreSkinnedLocalBounds`이다 [확인: https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionPreSkinnedPos-] [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MaterialExpressionPreSkinnedPosition]. 스키닝 이전(참조 포즈)의 로컬 좌표를 주므로 노이즈가 피부에 "붙어" 움직인다.
- 포즈가 적용된 `LocalPosition`을 쓰면 포즈를 따라 늘어나 노이즈가 미끄러진다는 보고가 있다 [확인: https://forums.unrealengine.com/t/how-do-i-sample-localposition-in-material-of-skeletalmesh-before-pose-deformation-is-applied/484439].
- **제약:**
  - PreSkinned 계열은 버텍스 단계 전용 데이터라서 Pixel 단계에서 쓰려면 보간 처리가 필요하다. 머티리얼 함수 안에서 쓸 때 픽셀 셰이더 호환성 검사로 막힌다는 보고가 있다 [확인: https://forums.unrealengine.com/t/get-pre-skinned-local-position-inside-a-material-function/464661]. 실무에서는 `VertexInterpolator`나 Custom UV로 픽셀 단계에 넘긴다 [추정].
  - **Morph Target 델타는 PreSkinned 위치에 포함되는지가 불분명하다** [미확인]. 표정 Morph가 크면 노이즈가 미세하게 흐를 수 있으므로 테스트 항목이다.
  - Nanite Skinned Mesh에서 `LocalPosition` 표현식 버그가 5.7에서 수정되었다는 보고가 있다 [확인: https://forums.unrealengine.com/t/material-localposition-node-does-not-work-correctly-with-nanite-skinned-meshes/2689274]. 5.8 Nanite Skinned 환경에서 `PreSkinnedLocalPosition`이 정상 동작하는지는 [미확인]이다.
- **WPO의 방향:** 노이즈 값은 PreSkinned 좌표로 샘플하고, 오프셋 방향은 **현재(스키닝 후) 월드 법선** `VertexNormalWS`를 쓴다. 이렇게 하면 포즈와 무관하게 표면 수직으로 부풀린다 [추정]. 5.6부터 Skeletal Mesh 정점 법선이 매 프레임 재계산되므로 법선 방향 WPO가 동작한다는 Epic 포럼 답변이 있다 [확인: https://forums.unrealengine.com/t/is-there-a-way-to-add-local-position-offset-in-material/2652029] [버전차: 5.6 언급].
- **스케일:** PreSkinned 좌표는 로컬 cm 단위이다. 캐릭터 크기별로 노이즈 스케일을 맞추려면 `PreSkinnedLocalBounds`로 정규화할 수 있다 [추정].

### Q5. WPO의 Bounds, Shadow(VSM), Collision 문제

**Bounds / 컬링**
- WPO는 정점을 Bounds 밖으로 밀어낼 수 있고, 그러면 잘못 컬링되어 깜빡임이 생긴다. 해결책은 두 가지이다: 머티리얼의 **Max World Position Offset Displacement**를 설정하거나, 컴포넌트의 **Bounds Scale**을 키운다. Bounds를 키우면 성능과 그림자 품질이 떨어진다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/working-with-naniteenabled-content] [확인: https://issues.unrealengine.com/issue/UE-247597].
- Nanite에서는 Max WPO Displacement가 클러스터 단위 Bounds 확장과 오프셋 클램프로 쓰인다. 값이 크면 Nanite 컬링 효율이 떨어진다 [확인: https://dev.epicgames.com/documentation/unreal-engine/working-with-naniteenabled-content?lang=zh-CN] [확인: https://rohithateappple.github.io/World-Bending-Shaders-Docs/getting-started/performance (커뮤니티)].
- 점토 굴곡처럼 진폭이 작으면 Max WPO Displacement를 진폭 최댓값(예: 1~2cm)으로 정확히 지정하는 것이 가장 깔끔하다 [추정].

**Shadow / VSM 캐시 무효화**
- 공식 VSM 문서: "WPO를 쓰면 실제 변위가 렌더링 전에는 알 수 없으므로 캐시 시스템은 오브젝트를 다시 그려야 한다고 가정해야 한다. 실제 변위가 변하지 않았어도 마찬가지이다." [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-shadow-maps-in-unreal-engine]
- 완화 수단은 공식 문서 기준 네 가지이다.
  - `Shadow Cache Invalidation Behavior` (enum `EShadowCacheInvalidationBehavior`)
    - **Rigid**: WPO로 인한 무효화를 억제한다. 정적인 WPO에 쓴다.
    - **Static**: Rigid에 더해 트랜스폼 변화로 인한 무효화도 억제한다. 움직이면 결과가 정의되지 않는다.
    - **Auto**: 기본값.
    - **Always**: 항상 무효화한다.
    - 출처: [확인: https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EShadowCacheInvalidationBehavior] [버전차: 5.3 Python 문서 https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/ShadowCacheInvalidationBehavior?application_version=5.3]
  - **World Position Offset Disable Distance**: 거리 밖에서는 WPO를 끄고, 이로써 원거리 무효화를 방지한다 [확인: 위 VSM 문서].
  - **Evaluate World Position Offset** 컴포넌트 플래그. Nanite 시각화 모드 "Evaluate WPO"로 디버깅한다 [확인: https://dev.epicgames.com/documentation/unreal-engine/nanite-technical-details?lang=en-US].
  - 공식 문서는 WPO 대신 스켈레탈 애니메이션이나 인스턴스 트랜스폼을 쓰라고 제안한다 [확인: 위 VSM 문서].
- **점토 게임에 대한 적용:**
  - **정적 배경의 "굽지 않은 WPO 굴곡"** (시간 불변): Rigid로 설정하면 캐시 문제를 없앨 수 있다. 하지만 시간 불변이라면 애초에 메시에 굽는 편이 낫다.
  - **boiling WPO** (시간 가변): Rigid로 두면 그림자가 갱신되지 않아 그림자와 표면이 어긋난다. 진폭이 작으면 시각적으로 감수할 수 있다 [추정]. 캐릭터는 원래 동적이므로 추가 손해가 작다 [추정].
- **주의 (커뮤니티 및 이슈 보고):**
  - "Max WPO Displacement = 0으로는 캐시 무효화가 줄지 않는다"는 Epic 직원 답변이 있다 [확인: https://forums.unrealengine.com/t/wpo-causes-shadow-glitches-when-rendering-with-vsm-using-caching-default/2707254].
  - Static으로 설정해도 WPO 오브젝트가 동적 캐시에 그려진다는 이슈가 있다 [확인: https://issues.unrealengine.com/issue/UE-219540].
  - Nanite Skeletal Mesh는 Rigid로 설정해도 VSM을 무효화한다는 이슈가 있다 [확인: https://issues.unrealengine.com/issue/UE-328823].
  - 5.8 포럼 답변에 따르면, 깨끗한 5.8 프로젝트에서 Cached Pages가 전부 파랗게(동적) 보이는 것은 `r.Shadow.Virtual.UseReceiverMaskDirectional=1`(기본값) 때문일 가능성이 크다. receiver mask가 켜져 있으면 동적 페이지는 부분 페이지 캐싱이 안전하지 않아 캐시되지 않지만, 정적 페이지는 캐시된다. 실제 무효화를 조사하려면 Shadow Casters 뷰를 쓰라고 권장한다 [확인: https://forums.unrealengine.com/t/vsm-cached-page-mode-in-5-8/2843727] [확인: https://forums.unrealengine.com/t/constant-invalidation-of-vsm-dynamic-shadows-in-5-7-0/2686534].
  - 이 CVar가 primitive별 캐시 동작 override(Rigid 등)를 무력화한다는 사용자 보고가 있다 [확인: https://forums.unrealengine.com/t/vsm-r-shadow-virtual-usereceivermaskdirectional-breaks-cache-behavior-overrides/2729511 (커뮤니티)]. 0으로 끄면 다른 아티팩트가 생길 수 있다는 이슈 보고도 있다 [확인: https://issues.unrealengine.com/issue/UE-351204]. 따라서 Rigid의 효과는 5.8에서 실측으로 확인해야 한다 (T2).
- **Nanite Tessellation + VSM:** 5.8 릴리스 노트에 "VSM에서 Nanite Tessellation을 런타임에 끄는 콘솔 변수 추가(scalability/performance 목적)"가 있다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes]. CVar의 정확한 이름은 [미확인]이다. 포럼에서 `r.Shadow.Virtual.Nanite.AllowTessellationDirectional`(기본 off로 언급)이 거론되지만 공식 문서가 아니며, 5.8 신규 CVar와 같은 것인지 확인하지 못했다. `...AllowTessellationLocal`은 검색으로 확인되지 않았다 [미확인: https://forums.unrealengine.com/t/ue5-runtime-landscape-deformation-cause-vsm-artifacts/2743691]. 05 문서와 같은 상태표로 정리할 것.

**Collision**
- WPO는 렌더링에만 적용되므로 Collision은 원본 메시 기준이다 [확인: https://forums.unrealengine.com/t/world-position-offset-and-mesh-collision/123726]. 점토 굴곡의 진폭(수 mm~cm)은 게임플레이 Collision에서 무시해도 되는 수준이다 [추정]. 큰 굴곡이 퍼즐 판정에 영향을 주는 소품이라면 메시에 굽는 것이 필수이다.
- 캐릭터 Collision은 Physics Asset / Capsule 기준이므로 WPO나 Morph와 무관하다.

**Q5-통합. WPO 변형이 어디에 반영되는가 (X-01 반영, 문서 간 공통 기준표)**

"WPO가 그림자에 반영되는가"는 **그림자 기법에 따라 답이 다르다.** 아래 표를 통합본의 단일 기준으로 제안한다.

| 소비 경로 | WPO 반영 여부 | 비고·근거 |
|---|---|---|
| 래스터 Base Pass / Depth / Velocity | **반영** (매 패스 버텍스 셰이더에서 평가) | Velocity는 Output Velocity 설정 필요(Q1). 패스마다 평가하는 것은 렌더 파이프라인 일반 구조에 근거한 [추정] |
| 래스터 그림자 (VSM, 일반 Shadow Map) | **반영** — 셰도우 뎁스 렌더 시 WPO가 평가된다. 그 대가로 **VSM 캐시 무효화가 발생**한다 | 공식 VSM 문서는 "WPO 변위는 렌더링 전에는 알 수 없어 다시 그려야 한다고 가정"한다고 설명한다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-shadow-maps-in-unreal-engine]. Rigid/Static 설정을 쓰면 캐시가 갱신되지 않아 그림자가 이전 변위에 머문다. 원거리에서는 WPO Disable Distance에 따라 꺼진다 |
| Mesh Distance Field (DF Shadow, DFAO, Lumen SW RT) | **미반영** — 오프라인에서 생성된 원본 형상 기준 | [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine] |
| HW Ray Tracing (RT Shadow, Lumen HW RT) | **기본 미반영, 옵트인 시 반영** — 메시별 "Evaluate World Position Offset in Ray Tracing"(또는 관련 CVar)을 켜야 BLAS가 동적으로 재빌드된다. 카메라 근거리(문서상 120m)로 제한되고 비용이 크다 | [확인: https://dev.epicgames.com/documentation/unreal-engine/ray-tracing-performance-guide-in-unreal-engine?lang=en-US] [확인: https://forums.unrealengine.com/t/ray-traced-shadows-with-world-position-offset-on-instanced-static-mesh-or-foliage/143582 (커뮤니티)]. 5.6 Nanite/ISM의 RT 그림자가 WPO에 반응하지 않는다는 회귀 보고가 있다 [확인: https://forums.unrealengine.com/t/hardware-raytraced-shadow-of-nanite-meshes-do-not-react-to-wpo-animations/2512912] [버전차: 5.6] |
| Collision / 물리 | **미반영** | [확인: https://forums.unrealengine.com/t/world-position-offset-and-mesh-collision/123726] |
| 컬링 Bounds | **자동 미반영** — Max WPO Displacement 또는 Bounds Scale로 수동 확장 필요 | Q5 Bounds 항목 |

- 따라서 "WPO는 기본 그림자에 반영되지 않는다"는 서술은 **RT 그림자와 DF 그림자에 대해서만** 맞다. 이 프로젝트의 기본 구성(VSM)에서는 그림자가 WPO를 따라가며, 그 비용이 캐시 무효화로 나타난다. 통합 문서는 이 표 기준으로 F 문서와 05 문서의 표현을 맞출 것을 권장한다.

### Q6. Nanite · Lumen 호환성

**Nanite**
- Nanite는 WPO를 지원한다(Programmable Raster). 다만 비용과 Bounds 문제는 위에서 다룬 대로이다. `nanite_pixel_programmable_distance`(5.6 Python 문서) 같은 거리 기반 프로그래머블 래스터 비활성 속성이 있다 [버전차: 5.6 Python 문서 https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/NaniteDisplacedMeshComponent?application_version=5.6].
- **Nanite Tessellation (런타임 Displacement):** 공식 문서는 "Displacement map 또는 procedural material로 런타임에 Nanite 메시를 수정하는 동적·프로그래머블 변위"이며 "Material-driven and animated displacement"를 지원한다고 설명한다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-virtualized-geometry-in-unreal-engine].
  - 활성화하려면 `r.Nanite.AllowTessellation=1`(읽기 전용, 프로젝트 config에 설정)과 `r.Nanite.Tessellation=1`(런타임 토글 가능)이 필요하다. 머티리얼에서는 Nanite 설정의 **Enable Tessellation**을 켜고 Displacement 입력(0–1 범위)을 연결한다. 비-Nanite 메시에서는 무시된다. 변위는 보간된 정점 법선 방향의 스칼라만 지원한다 [확인: https://dev.epicgames.com/documentation/unreal-engine/working-with-naniteenabled-content] [보조: https://indxzero.github.io/ue544cvarwiki/articles/r.nanite.allowtessellation (5.4.4 CVar 위키)].
  - **법선:** 공식 문서는 "Displacement doesn't change shading (unlike offline renderers). You need to supply a corresponding normal map or derive a normal from the displacement derivatives"라고 명시한다. 따라서 **Nanite Tessellation은 법선을 자동으로 갱신하지 않는다** (03-01 반영) [확인: 같은 문서].
  - **상태:** 공식 Nanite 콘텐츠 문서는 런타임 Tessellation과 Static Displacement 모두 **Experimental**로 표기한다 [확인: 같은 문서]. 5.4 릴리스 노트도 Experimental로 기재했다 [버전차: 5.4 https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5.4-release-notes?application_version=5.4].
  - 상태: CVar 도움말은 "highly experimental"이라고 쓴다. 5.6 공식 문서도 여전히 Experimental로 표기한다는 포럼 증언이 있다 [확인: https://forums.unrealengine.com/t/nanite-tessellation-usage-recommendation/2663223]. **5.8 릴리스 노트에서 상태가 바뀌었다는 항목은 찾지 못했다** [미확인 → Experimental로 간주].
  - 5.8의 알려진 문제: Landscape Nanite Displacement가 5.7.4에서는 동작하지만 5.8에서는 동작하지 않는다는 보고 [확인: https://forums.unrealengine.com/t/nanite-displacement-bugged-in-exact-same-landscape-in-ue-5-8-but-not-in-ue-5-7/2739815], Z 스케일 지형에서 변위 방향 오류 UE-367789 [확인: https://forums.unrealengine.com/t/nanite-tessellation-pushes-displacement-in-the-wrong-direction-on-landscapes-with-z-scale-ue-367789-still-in-5-8/2845653].
  - 커뮤니티에서 화면 점유가 크면 GPU 2ms 수준이라는 보고가 있다 [추정: 포럼 단일 보고, 측정 조건 불명 — https://forums.unrealengine.com/t/nanite-tessellation-usage-recommendation/2663223].
- **Nanite Skeletal Mesh:**
  - 5.5에서 도입되었다(커뮤니티 기준 Beta/Experimental). 5.7 릴리스 노트에 "Nanite Foliage and Skinning (Experimental)"이 있다 [확인: https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-7-release-notes] [버전차: 5.7].
  - **Morph Target과 Cloth는 미지원**이라는 보고가 있다 [확인: https://forums.unrealengine.com/t/nanite-skeletal-meshes-morph-targets-cloth/2062994] [버전차: 5.5].
  - 2026년 Epic 포럼 답변에 따르면 5.8 이후를 검토 중이지만 skinning 관련 기능 대부분(morph, cloth 등)이 여전히 빠져 있다 [확인: https://forums.unrealengine.com/t/status-of-skinned-meshes-and-metahuman-and-nanite-support/2835575].
  - Nanite Skeletal Mesh에서 Nanite Tessellation이 동작하는지는 [미확인]이다. 5.5에서는 Skeletal Mesh Displacement가 깨진다는 보고가 있다 [확인: https://forums.unrealengine.com/t/ue5-5-skeletal-mesh-nanite-displacement-problem/2212080].
  - **결론: 동물 캐릭터는 비-Nanite Skeletal Mesh + Morph Target으로 운용할 것을 권장한다.**

**Lumen**
- Lumen Software Ray Tracing은 오프라인에서 생성된 Mesh Distance Field를 쓰므로 **WPO와 변위를 알지 못해 셀프 섀도잉 아티팩트가 생길 수 있다.** 기술 문서는 WPO를 SW RT 미지원 항목으로 명시한다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine].
- **기하 추적과 Surface Cache는 별개이다** (03-04 반영).
  - **SW RT 기하:** Lumen Scene에는 Static Mesh, Instanced/HISM, Landscape만 포함된다. **Skinned Mesh의 삼각형은 SW RT로 추적되지 않는다.** Skinned Mesh는 Screen Traces를 통해서만 화면에 보이는 범위에서 간접광을 주고받는다 [확인: https://dev.epicgames.com/documentation/unreal-engine/lumen-technical-details-in-unreal-engine?lang=en-US] [확인: https://dev.epicgames.com/documentation/unreal-engine/valley-of-the-ancient-sample-game-for-unreal-engine].
  - **HW RT:** Skinned Mesh 추적을 지원한다. 단, 매 프레임 가속 구조 갱신 비용이 스키닝된 삼각형 수에 비례한다 [확인: https://dev.epicgames.com/documentation/unreal-engine/hardware-ray-tracing-in-unreal-engine] [확인: Lumen Technical Details].
  - **Surface Cache 카드:** "Skeletal Mesh는 Pre-skinned Bounding Box 둘레에 카드 6장"이라는 설명은 현행(5.9 표기) 문서에서 확인했다 [버전차: 현행 문서, 5.8 근거 미확보]. 카드가 있다고 해서 SW RT가 변형된 표면을 추적한다는 뜻은 아니다.
- HW RT에서 WPO를 반영하려면 BLAS를 동적으로 재빌드해야 하며, 기본적으로 카메라 근처 거리(문서상 120m)로 제한된다 [확인: https://dev.epicgames.com/documentation/unreal-engine/ray-tracing-performance-guide-in-unreal-engine?lang=en-US]. Lumen World Cache(HW RT 전용, 기본 꺼짐)는 히트 기반이라 WPO 메시에도 동일하게 동작한다고 설명한다 [확인: https://dev.epicgames.com/documentation/unreal-engine/lumen-world-cache-in-unreal-engine] [버전차: 신규 문서, 도입 버전 미확인].
- **실무 판단:** 점토 굴곡의 진폭이 작으면 GI 오차는 거의 보이지 않는다 [추정]. 큰 WPO는 Distance Field AO와 그림자에서 문제가 된다. 5.8의 **Lumen Lite**(irradiance field 기반, 보도)와 WPO의 상호작용은 [미확인]이다 (Agent E 영역).

### Q7. 실시간 변형 점토 캐릭터 비용

수치는 모두 미측정이며 [추정]이다. 아래는 상대 비교이다.

| 구성 | 추가 GPU 비용(상대) | 비고 |
|---|---|---|
| 굽힌 메시 + Normal/Height 셰이딩 (기준) | 기준선 (런타임 변위 평가 추가 비용 없음. 단 메시·텍스처의 렌더·메모리·스트리밍·텍스처 조회 비용은 존재) | 권장 기본 |
| + 저주파 WPO (텍스처 노이즈 1회 샘플, LocalPos/PreSkinned) | 낮음 | 버텍스 수 × 텍스처 1탭. 비-Nanite 캐릭터 2~3만 정점이면 미미할 것 [추정] |
| + WPO (ALU 3D 노이즈, 다중 옥타브) | 중 | Noise 노드 옥타브 × 정점. 셰도우 패스(VSM) · Depth · Velocity 패스마다 재실행 → 실질 3~5배 [추정] |
| + WPO 법선 재구성(유한차분) | 중~높음 | 노이즈 평가 3배 [추정] |
| Morph Target (표정 몇 개 동시) | 낮음~중 | GPU Morph + Skin Cache, Recompute Tangents 사용 시 Compute 2 패스 추가 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/skeletal-mesh-rendering-paths-in-unreal-engine] |
| Deformer Graph 커스텀 커널 | 중 | Skin Cache 미사용 경로, 커스텀 HLSL 유지비 |
| Nanite Tessellation (캐릭터) | 높음 + 미지원 리스크 | 비권장 |

- **핵심 비용 요인:** WPO는 Base Pass뿐 아니라 **Shadow Depth(VSM 페이지별), Depth Prepass, Velocity** 패스에서도 평가된다. 따라서 "한 번의 노이즈"가 여러 번 실행된다 [추정: 렌더 파이프라인 일반 구조].
- **절감책:**
  - 3D 노이즈 대신 **타일링 3D 노이즈 볼륨 텍스처나 2D 텍스처 1~2탭**을 쓴다. Procedural Noise를 굽는 방식이며 Agent E와 연계한다.
  - 원거리에서는 `World Position Offset Disable Distance`로 끈다.
  - LOD1 이상에서는 WPO가 없는 머티리얼로 전환한다(LOD별 머티리얼 슬롯) [추정].
  - Shadow용으로는 WPO를 생략하는 방안을 검토한다. 예를 들어 `ShadowPassSwitch`로 그림자 패스에서는 오프셋 0을 쓴다. 진폭이 작으면 차이가 거의 보이지 않는다 [추정].

---

## 3. Blender Displace Modifier vs Unreal WPO

| 항목 | Blender Displace Modifier | Unreal WPO | Unreal의 가장 가까운 등가 |
|---|---|---|---|
| 실행 | 모디파이어 스택(CPU), 결과 메시를 생성 | GPU 버텍스 셰이더, 매 프레임 | **Modeling Mode Displace / Geometry Script `Apply Perlin Noise To Mesh`** (오프라인 굽기) |
| 공식 | `offset = (texture − Midlevel) × Strength` (기본값 Midlevel 0.5, Strength 1.0) [확인: https://docs.blender.org/manual/en/latest/modeling/modifiers/deform/displace.html] [확인: https://docs.blender.org/api/current/bpy.types.DisplaceModifier.html] | 사용자가 직접 구성: `(Noise − 0.5) × Amp × Normal` | 동일 수식으로 재현 가능 |
| 방향 | X/Y/Z, Normal, Custom Normal, RGB to XYZ | 임의 벡터 | `VertexNormalWS`, 로컬 축은 `TransformVector` |
| 좌표 | Local / Global / Object / UV | WorldPosition / LocalPosition / PreSkinnedLocalPosition / TexCoord | Local ≈ `LocalPosition`, Global ≈ `AbsoluteWorldPosition`, UV ≈ `TextureCoordinate` |
| 법선 | 변형 후 자동 재계산(셰이딩에 반영) | **재계산 안 함** | 굽기 툴은 재계산함 / WPO는 수동 |
| 정점 밀도 | 보통 Subdivision Surface와 함께 사용 | 메시 정점만큼만 | Displace 툴의 Subdivision 프로퍼티 |
| 그림자·충돌·GI | 렌더러가 실제 메시로 취급 | Collision ✕, DF ✕, VSM 무효화 | 굽기 = 렌더 메시에 반영. 단 Collision·DF는 굽힌 메시로 재생성·검증 필요 |
| 애니메이션 | 텍스처 좌표/노이즈를 키프레임하면 매 프레임 재평가(오프라인 렌더에서는 실시간 예산 제약이 상대적으로 작음) | Time 기반 셰이더 애니메이션 | Agent D의 양자화 시간 파라미터(MPC/CPD) |
| 스톱모션 boiling | Constant 보간된 시드 → 프레임마다 다른 변위 | 양자화된 시드(floor(Time×12)) 입력 | 동일 개념 재현 가능 |

**정확도 평가:** 정적 형태는 "동일"하게 재현할 수 있다(굽기). 실시간 애니메이션 변위는 "근사"이다(WPO, 법선/그림자/콜리전 차이). Eevee 오프라인 수준의 고밀도 변위를 실시간 캐릭터에 그대로 쓰는 것은 "사실상 불가(비용)"이다 [추정].

---

## 4. Material Graph / 노드 구성 (텍스트 다이어그램)

### 4-A. 캐릭터용 저주파 WPO + boiling (비-Nanite Skeletal Mesh)

```
[PreSkinnedLocalPosition] ──► [Multiply: NoiseScale(Scalar Param, 예 0.02)] ─┐
                                                                             ├─► [Add] ─► [Noise] (Function: Simplex/Gradient-Texture Based, Levels 1~2, Output Min -1 Max 1)
[ScalarParameter: BoilSeed] (Agent D: 12fps 양자화 값, MPC 또는 CustomPrimitiveData)
        └─► [Multiply: (17.3, 9.1, 5.7) 상수 벡터] ─────────────────────────┘
                                                        │
[VertexColor].R (변형 마스크: 귀/꼬리=1, 눈/관절 주변=0) ─┤
[ScalarParameter: WPO_Amplitude_cm (예 0.3)] ─────────────┤
                                                        ▼
                                          [Multiply] (Noise × Mask × Amp)
                                                        │
[VertexNormalWS] ───────────────────────────────────────► [Multiply] ─► World Position Offset
                                                        
Material Details:
  Max World Position Offset Displacement = WPO_Amplitude 최댓값 (예 0.5)
  (Output Velocity from WPO: 활성 — 정확한 설정명은 5.8에서 재확인 필요 [미확인])
Component:
  World Position Offset Disable Distance = 예 3000 (30m) [추정 값]
```
- 셰이딩 법선 보정은 두 경로 중 하나를 고른다 (03-05 반영).
  - (1) 노이즈를 Height 텍스처로 구운 경우: `TextureObject` → `NormalFromHeightmap` (4-D 경로 ①).
  - (2) 절차적 경우: Pixel 단계에서 같은 노이즈(같은 PreSkinned 좌표와 Seed)를 다시 평가 → `PerturbNormalLQ`(DDX/DDY, 4-D 경로 ②) 또는 `PerturbNormalHQ` 계열(세 위치 평가, 경로 ③).
  - `VertexInterpolator`로 넘긴 정점 노이즈 스칼라는 `NormalFromHeightmap`에 연결할 수 없다. 미분 기반으로 쓰더라도 품질이 정점 밀도에 묶인다. Normal 생성 체인은 Agent B 문서를 따른다.
- 노이즈 노드 대신 **3D 노이즈를 구운 Volume Texture를 `TextureSample`로 1탭 샘플**하는 버전을 성능 비교 대상으로 둔다.

### 4-B. 정적 소품/유적: 굽기 파이프라인 (런타임 WPO 없음)

```
원본 블록아웃 메시
  └─► Modeling Mode › Deform › Displace
         Displacement Type = Perlin Noise
         Subdivisions = N (밀도 확보)
         Perlin Layers: L0 (저주파, 큰 Intensity) / L1 (중주파, 작은 Intensity)
         Weight Map (선택: 모서리 보존)
  └─► (선택) Bake → Normal Map 로 중주파 이관 후 Simplify/Remesh
  └─► Nanite 활성 Static Mesh (고밀도 유지) 또는 LOD 생성 (비-Nanite)
Material: 4-A의 WPO 없음. 지문/미세 결은 Normal/Height (Agent B)
```
- 대량 처리는 Geometry Script(Editor Utility)의 `Apply Perlin Noise To Mesh` 및 `Compute Tangents`/법선 재계산 체인으로 자동화할 수 있다. 시드를 소품마다 다르게 주면 반복감을 없앨 수 있다 [추정].

### 4-C. Morph Target 기반 "찌그러짐/눌림" (캐릭터)
```
DCC(Blender Shape Key) 또는 UE 5.8 Skeletal Editor(Morph 편집·Symmetrize·Lattice) 
  → Morph Targets: Squash_Y, Stretch_Z, Press_Cheek_L/R, Blink ...
AnimBP / Control Rig / Sequencer 커브 → Morph Target Weight
Skeletal Mesh: Skin Cache + Recompute Tangents (Section 단위, Vertex Color 채널로 블렌드 마스크 가능)
```
- 5.8 Skeletal Editor 기능(공식 노트 발췌 기준): mesh element 선택과 soft selection, morph symmetrize 단축키, flip, vertex map으로 분할, Lattice deformer, Move Brush 개선, surface 기반 brush falloff [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes].
- Recompute Tangents는 Compute 2패스이고, 청크 경계에서 시임이 생길 수 있다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/skeletal-mesh-rendering-paths-in-unreal-engine].

### 4-D. Height → Normal 공통 도식 (X-04 반영, 타입별 3경로 분리)

공식 근거:
- `NormalFromHeightmap`의 `Heightmap In`은 TextureObject 입력이다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/procedurals-material-functions-in-unreal-engine].
- `PerturbNormalLQ`/`PerturbNormalHQ` 계열은 tangent space 없이 높이 미분으로 법선을 만든다. HQ는 DDX/DDY 2×2 근사보다 정밀한 미분을 계산한다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/bump-mapping-without-tangent-space-in-unreal-engine].

```
경로 ① TextureObject 기반 (Height가 텍스처일 때만)
  [TextureObject: T_ClayHeight] ─► NormalFromHeightmap (Heightmap In)
  [TexCoord 또는 Triplanar 좌표] ─► (Coordinates)
  [Scalar: Height Bias, Height]  ─► 
        └─► Tangent-space Normal ─► (Agent B 블렌드 체인) ─► Normal
  ※ 런타임 Noise 결과, VertexInterpolator 스칼라, 합성된 Height 스칼라는 연결 불가 (타입 불일치)

경로 ② 스칼라 Height + 화면 미분 (DDX/DDY) 기반
  [Pixel 단계 스칼라 Height]  (예: Noise(PreSkinned 좌표 보간값 + Seed) × Amp,
                               또는 TextureSample 결과의 합성)
        └─► PerturbNormalLQ  (DDX/DDY 2×2 근사, 저비용·블록 아티팩트 가능)
        └─► 결과는 World-space Normal → 머티리얼 Tangent Space Normal 설정 해제 또는 변환 필요
  ※ VertexInterpolator로 넘긴 정점 Noise를 Height로 쓰면 미분이 정점 보간 기준이 되어 품질이 정점 밀도에 묶인다

경로 ③ 세 위치 Height 평가 기반 (HQ)
  PreparePerturbNormalHQ / PerturbNormalHQ 계열: 
  현재 픽셀 위치와 화면 x·y 방향으로 이웃한 위치에서 Height를 평가해(총 3회) 정밀한 미분을 얻는다
        └─► World-space Normal
  ※ Height 생성 서브그래프(Noise 등)를 3회 평가하므로 비용이 약 3배 [추정]
  ※ 각 함수의 정확한 입력 핀 이름과 타입(위치 입력 vs Height 값 입력)은 직접 열람하지 못했다 [미확인] → 에디터에서 확인 후 Agent B 문서와 통일할 것
```

- 이 문서의 권장 구성: **캐릭터의 고정 패턴(지문 등)은 경로 ①(UV 또는 구운 텍스처, Agent B 기본안)**, WPO 노이즈와 짝을 이루는 셰이딩 보정은 **경로 ② 또는 ③** (T5에서 비교).
- 정점 유한차분 방식(Q1 (b))은 버텍스 단계의 별도 경로이며 위 세 경로와 섞지 않는다.

---

## 5. 성능 / 한계 정리

1. WPO 법선 미갱신 → 셰이딩에는 굴곡이 반영되지 않는다. 같은 노이즈로 Normal을 별도 생성해야 한다 (Agent B와 통합).
2. WPO는 VSM 캐시를 무효화한다. Rigid/Disable Distance로 완화할 수 있지만, 시간 가변 WPO는 본질적으로 동적이다.
3. Lumen SW RT와 Distance Field는 WPO를 무시하므로 큰 진폭은 피한다.
4. Collision은 WPO를 무시한다. 게임플레이에 영향을 주는 형태는 메시에 굽는다.
5. Nanite Tessellation은 Experimental이고 5.8에서도 지형 관련 회귀 보고가 있다. 캐릭터에는 쓰지 않는다.
6. Nanite Skeletal은 Morph를 지원하지 않는다(보고 기준). 캐릭터는 비-Nanite로 둔다.
7. Deformer Graph는 강력하지만 HLSL 유지 비용이 크고 5.8 상태는 미확인이다. 소규모 팀에는 후순위이다.
8. 모든 성능 수치는 미측정이다. 아래 테스트로 검증해야 한다.

---

## 6. 기술 검증 테스트 제안

| # | 테스트 | 방법 | 판정 기준 |
|---|---|---|---|
| T1 | WPO 노이즈 비용 | 동물 캐릭터 1종(비-Nanite, ~2만 tri) 10/50/100체 배치. (a) WPO 없음 (b) 텍스처 노이즈 1탭 (c) Noise 노드 3옥타브. `stat gpu`, `ProfileGPU`, Unreal Insights로 BasePass/ShadowDepths/Velocity 비교 | 60fps 목표 대비 캐릭터 WPO 총합 ≤ 0.3ms [목표치, 추정] |
| T2 | VSM 무효화 | 정적 유적에 WPO(시간 불변) 적용 + Shadow Cache Invalidation Behavior를 Auto/Rigid/Static으로 비교. `r.Shadow.Virtual.Cache`, VSM 시각화(Cached Pages **및 Shadow Casters**), `stat gpu`의 ShadowDepths 시간, `r.Shadow.Virtual.UseReceiverMaskDirectional` 값 기록 (5.8 기본 1에서는 동적 페이지가 Cached Pages에 파란색으로 표시되어 실제 무효화로 오인할 수 있음) | 대상 primitive의 무효화 원인 식별 + ShadowDepths 비용 감소 확인 (Cached Pages 색만으로 "무효화 0"을 판정하지 않음), 시각 오류 없음 |
| T3 | boiling + TSR 고스팅 | 12fps 양자화 Seed로 WPO 진폭 0.1/0.3/1.0cm. Output Velocity on/off | 고스팅/지글거림 육안 판정, 스크린샷 비교 |
| T4 | 좌표 안정성 | `LocalPosition` vs `PreSkinnedLocalPosition`으로 걷기·달리기·표정 Morph 재생 | 노이즈 미끄러짐 없음 (Morph 포함 여부 확인) |
| T5 | 법선 재구성 | WPO만 / WPO+(구운 Height 텍스처→NormalFromHeightmap) / WPO+(Pixel 재평가 Noise→PerturbNormalLQ / HQ) / 정점 유한차분 4가지를 Rect Light 그레이징 조명에서 비교 | 셰이딩에 굴곡이 보이는지, 비용 차이 |
| T6 | Nanite Tessellation (정적 소품) | 5.8에서 `r.Nanite.AllowTessellation=1` 후 바위·유적 1종. 5.8 신규 VSM Tessellation 비활성 CVar 확인 | 안정성(크래시 없음), GPU ms, 굽기 대비 이점 유무 |
| T7 | Nanite Skeletal 가능성 | 5.8에서 Nanite Skeletal + Morph Target 실제 동작 확인 | 미지원 시 비-Nanite 확정 |
| T8 | Lumen 아티팩트 | WPO 진폭 큰 소품의 SW RT vs HW RT 결과 비교 | 셀프섀도 얼룩 여부 |
| T9 | 굽기 파이프라인 | Modeling Displace(Perlin 2 레이어) → Nanite 소품 vs 노멀 베이크 저폴리 | 메모리(디스크/스트리밍), 시각 차이 |

---

## 7. 검증 실패 / 미확인 항목

- **dev.epicgames.com 본문 직접 열람 실패:** curl로 접근하면 Cloudflare 챌린지 페이지가 반환되었다(릴리스 노트와 문서 JSON API 모두). 공식 문서 내용은 WebSearch가 색인한 해당 페이지 발췌로 확인했다. 원문 전체 문맥은 사람이 브라우저에서 재확인할 것을 권장한다.
- **5.8 Nanite Tessellation 공식 상태:** 교차검증 후 공식 "Working with Nanite-Enabled Content" 문서에서 런타임 Tessellation과 Static Displacement 모두 Experimental로 표기된 것을 확인했다. 다만 이 문서 색인이 5.8판인지는 직접 열람하지 못해 확정하지 못했다. 5.8 릴리스 노트에는 상태 변경 기재가 없다.
- **5.8에 추가된 "VSM에서 Nanite Tessellation 런타임 비활성화" CVar의 정확한 이름:** [미확인].
- **Nanite Skeletal Mesh의 5.8 상태와 Tessellation/Morph 지원 여부:** 공식 표 없음. 포럼 근거만 있다 [미확인].
- **Virtual Heightfield Mesh의 5.8 deprecated 여부:** [미확인]. Experimental 경로만 확인했다.
- **Deformer Graph의 5.8 상태(Beta 유지 여부):** [미확인].
- **"Output Velocity" 계열 머티리얼 설정의 5.8 정확한 명칭과 위치:** 포럼(UE4~5.1)만 근거 [미확인].
- **PreSkinnedLocalPosition에 Morph Target 델타가 포함되는지:** [미확인]. T4로 검증한다.
- **WPO 후 법선 재구성의 공식 권장 노드:** 찾지 못함 [미확인].
- **5.8 VSM 캐시 모드 포럼 스레드:** 교차검증 시 검색 발췌로 내용을 확인해 Q5와 T2에 반영했다. 답변자가 Epic 직원인지는 발췌만으로 확정하지 못했다 [미확인].
- **Skeletal Surface Cache "카드 6장"의 5.8 문서 근거:** 현행(5.9 표기) 문서에서만 확인했다 [버전차].
- **Geometry Script 패키지 런타임 사용 가능 함수 범위:** [미확인].
- **Lumen Lite와 WPO 상호작용:** [미확인] (Agent E 영역).
- **SouthernShotty 영상의 Displacement Modifier 세부 설정:** 영상을 직접 시청하지 않음. 브리프 개요 기준 [미확인] (Agent F 영역).

---

## 8. 교차검증 반영 기록

출처: `research/_brief/REVIEW_codex.md` § 03_Geometry_Deformation. 재확인일 2026-11-23. 각 항목은 WebSearch로 공식 문서 색인 발췌를 다시 확인한 뒤 판정했다(dev.epicgames.com 직접 열람 불가 조건은 동일).

| ID | 판정 | 재확인 내용 | 반영 내용 |
|---|---|---|---|
| 03-01 | 반영 | 공식 Working with Nanite-Enabled Content: "Displacement doesn't change shading (unlike offline renderers). You need to supply a corresponding normal map or derive a normal from the displacement derivatives." 런타임 Tessellation과 Static Displacement가 별도 섹션이며 둘 다 Experimental | 1절 표의 Nanite Tessellation 법선을 `✕`로 수정. Static Displacement를 별도 행으로 분리. Q6에 법선 불변 인용, 활성화 절차(Enable Tessellation, 0–1 Displacement, 정점 법선 방향 스칼라)를 공식 근거로 보강 |
| 03-02 | 반영 | Nanite Technical Details(현행 5.9 표기)는 디스크·스트리밍·지오메트리 비용을 구분한다. Mesh Distance Fields 문서는 오프라인 생성, 해상도, 얇은 형상 제약을 설명한다 | 요약·Q3·3절 표의 "비용 0/문제 없음/거의 부담 없이/런타임 비용 없음/비용 무관" 표현을 "런타임 변위 평가와 캐시 무효화 감소"로 한정. Collision·DF 재생성·검증 필요를 명시. 1절 Modeling Tools 행을 △로 수정 |
| 03-03 | 반영 | 현행 Geometry Scripting Users Guide는 Beta로 표기하고 출시 시 주의를 경고한다. 5.1판은 Experimental이었다. Blueprint 처리는 Game Thread에서 실행된다 | 표 상태를 "Beta(공식 User Guide 기준)"로 수정. 에디터 굽기 용도로 한정할 것을 권장. 런타임 함수 범위는 미확인으로 기록 |
| 03-04 | 반영 | Lumen Technical Details: Lumen Scene은 Static/ISM/HISM/Landscape만 포함한다. Skinned Mesh는 Screen Traces로만 기여한다(Valley of the Ancient 문서). HW RT 문서: Skinned Mesh 추적 지원, 갱신 비용은 스키닝 삼각형 수에 비례 | 표의 Morph 행 Lumen 열을 "SW RT 추적 미지원(Screen Traces만), HW RT 가능"으로 수정. Q6에서 기하 추적과 Surface Cache 카드를 분리하고, "카드 6장"은 [버전차]로 재표기 |
| 03-05 | 반영 | Procedurals Material Functions: `NormalFromHeightmap`의 `Heightmap In`은 TextureObject 입력이다 | Q1(a)를 텍스처 Height 경로(NormalFromHeightmap)와 절차적 경로(Pixel 재평가 + DDX/DDY·PerturbNormalHQ)로 분리. VertexInterpolator 사용 시 품질이 정점 밀도에 묶이는 한계를 명시. 4-A 주석과 T5를 수정 |
| 03-06 | 반영 | 5.8 포럼 답변: 기본 `r.Shadow.Virtual.UseReceiverMaskDirectional=1`이면 Cached Pages에 동적 페이지가 파랗게 표시된다. Shadow Casters 뷰로 조사할 것을 권장. 이 CVar가 cache override를 무력화한다는 사용자 보고와, 끄면 다른 아티팩트가 생긴다는 이슈(UE-351204)도 있다 | T2 판정 기준을 Shadow Casters, ShadowDepths 시간, CVar 값 기록, 원인 식별·비용 감소로 교체. Q5에 5.8 receiver mask 설명 추가. 미확인 목록 갱신(답변자의 Epic 직원 여부는 미확정) |
| 03-07 | 반영 | 공식 VSM 문서: WPO는 캐시 무효화를 유발하며 primitive별로 억제할 수 있다. 본문 Q5와 일치하고 요약 문장만 반대로 읽혔다 | 요약 문장을 Bounds(자동 확장 불충분), VSM(무효화 유발), DF·Collision(변형 미반영)으로 분리 |
| 기타(2ms 출처) | 반영 | 포럼 "Nanite Tessellation usage recommendation"에 GPU 2ms 언급이 있다 | Q6의 2ms 문장에 직접 URL 추가. [추정] 유지 |
| 기타(Tessellation 상태 근거) | 부분 | 공식 Nanite 콘텐츠 문서에서 Experimental, CVar 2종, Enable Tessellation 실재를 확인했다. 해당 색인이 5.8판인지는 직접 확인 불가 | 근거를 5.4.4 CVar 위키에서 공식 문서로 교체(위키는 보조 근거로 유지). Skeletal Tessellation 지원과 5.8 신규 VSM Tessellation CVar 이름은 계속 미확인 |
| X-01 | 반영 | 공식 VSM 문서: WPO는 셰도우 렌더 시 평가되며 그 때문에 캐시 무효화가 생긴다. Ray Tracing Performance Guide: HW RT의 WPO는 옵트인 방식이며 BLAS를 재빌드하고 거리 제한이 있다. 포럼: RT 그림자는 기본적으로 WPO를 평가하지 않고 "Evaluate World Position Offset in Ray Tracing"이 필요하다. Lumen 문서: DF는 WPO를 반영하지 않는다. F 문서의 "기본 그림자 미반영"은 RT·DF 그림자에만 해당한다 | Q5 끝에 "Q5-통합" 지원표(래스터 패스 / 래스터·VSM 그림자 / DF / HW RT / Collision / Bounds) 추가. VSM에서는 반영되지만 캐시가 무효화되고, Rigid/Static이면 그림자가 갱신되지 않는 점을 명시. 통합본 기준표로 제안 |
| X-04 | 반영 | Procedurals 문서: `NormalFromHeightmap` 입력은 TextureObject이다. Bump Mapping Without Tangent Space 문서: Perturb 계열은 높이 미분을 쓰고, HQ는 DDX/DDY보다 정밀한 미분을 계산한다. HQ 함수의 정확한 입력 핀 구성은 이번 검색 발췌로 확인되지 않았다 | 4-D "Height → Normal 공통 도식"을 신설해 ① TextureObject 경로, ② 스칼라 DDX/DDY(LQ) 경로, ③ 세 위치 Height 평가(HQ) 경로로 분리. 타입이 맞지 않는 연결(스칼라→NormalFromHeightmap)을 금지 사항으로 명시. Q1 (a-2), 4-A, T5의 "DDX/DDY 기반 HQ" 혼용 표현 수정. HQ 핀 이름은 [미확인] 유지 |
| X-06 | 반영 | Epic Nanite 콘텐츠 문서와 03-02 재확인 내용: 굽기 후에도 지오메트리의 저장·스트리밍·렌더 비용과 텍스처 조회 비용은 남는다 | Q7 표의 기준선 "0"을 "런타임 변위 평가 추가 비용 없음(메시·텍스처 렌더·메모리·스트리밍·조회 비용은 존재)"으로 수정. 요약·Q3·3절은 03-02에서 이미 같은 표현으로 통일했음을 확인. 남은 "비용 0" 표현이 없음을 검색으로 확인 |
| (공통 인계) | 부분 | 05 문서가 제시한 `r.Shadow.Virtual.Nanite.AllowTessellationDirectional`은 포럼에서만 언급되었다(기본 off). `...Local`은 검색되지 않았다 | Q5 Nanite Tessellation + VSM 항목에 포럼 근거와 [미확인] 상태를 추가하고, 05와 같은 상태표로 정리할 것을 권고. 5.8 신규 CVar의 정확한 이름은 계속 미확인 |
