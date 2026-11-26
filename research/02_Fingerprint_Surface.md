# 02. Fingerprint & Surface Detail — UE 5.8 클레이 표면 디테일 조사 (Agent B)

> 작성일 2026-11-23 · Research Only · 상태 태그: `[확인: URL]` 직접 확인 / `[버전차: 5.x 문서]` / `[추정]` / `[미확인]`
> **검증 방식 주의:** dev.epicgames.com 문서는 Cloudflare 챌린지 때문에 curl 직접 접근이 실패했다. Epic 문서 내용은 WebSearch가 돌려준 해당 URL의 본문 발췌로 확인했다. "확인" 태그는 "그 URL 본문 발췌에서 해당 서술을 봤다"는 뜻이며, 페이지 전체를 읽었다는 뜻은 아니다. 아래 "검증 실패/미확인 항목" 참조.

---

## 요약

1. UE 5.8은 정식 출시됐고 5.8.1 핫픽스도 나와 있다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes] [확인: https://forums.unrealengine.com/t/5-8-1-hotfix-released/2738864]. 다만 이번 과제에 쓰는 머티리얼 노드(PerturbNormalHQ, WorldAlignedNormal, PreSkinnedLocalPosition, Noise)의 레퍼런스는 대부분 "버전 표기 없는 현행 문서"이거나 4.26/4.27 문서다. **5.8에서 바뀌었다는 근거는 찾지 못했다.**
2. **목표 해상도·카메라 거리·일반 게임 메시 밀도를 전제로 하면, 지문은 Normal Map(BC5 압축 Detail Normal)으로 처리하는 것을 우선하는 것이 이 문서의 설계 제안이다.** 밉맵으로 안정적으로 필터링되고 샘플 1회로 끝나기 때문이다. Nanite Tessellation 같은 기하 변위로도 원리상 표현할 수는 있지만 비용 대비 효율이 낮다고 본다 [추정]. **원본 데이터는 Height로 관리**하고(반전·합성·마스크가 쉬움) 최종 Normal은 미리 베이크하는 하이브리드 방식을 권장한다.
3. Height를 런타임에 Normal로 바꾸는 방법은 세 가지다.
   - **DDX/DDY 기반:** 2x2 블록 아티팩트가 있다. 공식 문서상 이 방식의 `PerturbNormalLQ`는 "참고용이며 Material Function Library에 노출되지 않는다". 그래서 노드 수식을 직접 구성해야 할 수 있다.
   - **`PerturbNormalHQ`:** 세 위치에서 Height를 평가한다.
   - **`NormalFromHeightmap`:** Texture Object를 받아 오프셋 샘플을 여러 번 뜬다. 공식 Procedurals 문서에 있다.
   - 셋 다 미리 만든 Normal 텍스처 1회 샘플보다 연산이 많다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/bump-mapping-without-tangent-space-in-unreal-engine] [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/procedurals-material-functions-in-unreal-engine].
4. 프로시저럴 `Noise`는 공식 문서 기준 레벨당 약 53~143 instruction(ALU 방식)이고, Voronoi는 셀당 약 20 instruction이다. Epic은 **룩 개발에만 쓰고 베이크**하라고 권고한다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/ENoiseFunction]. 텍스처 샘플 대비 몇 배인지는 instruction 수만으로 일반화할 수 없으므로, 동일 룩 A/B 측정(T2) 전에는 배율을 제시하지 않는다.
5. UV가 없는 메시에도 Triplanar(`WorldAlignedTexture`/`WorldAlignedNormal`)나 3D 위치 기반 Noise로 지문을 입힐 수 있다. 다만 **World 공간 투영은 움직이는 오브젝트에서 텍스처가 "흐른다(swimming)"**. 정적 배경에만 World 투영을 쓰고, 움직이는 소품은 Local 공간 투영을 쓴다.
6. 애니메이션 캐릭터는 **UV 기반 지문이 가장 견고하고, 출시 기본안이다.** UV가 곤란하면 Pre-Skinned Local Position / Pre-Skinned Local Normal 노드(C++: `UMaterialExpressionPreSkinnedPosition` / `UMaterialExpressionPreSkinnedNormal`)로 기준 포즈 좌표에서 Triplanar 투영을 할 수 있다. 이 노드는 정점 단위 출력이라 `VertexInterpolator`(또는 Customized UV)로 픽셀 셰이더에 넘겨야 한다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/vector-material-expressions-in-unreal-engine]. 다만 이 방법은 **스칼라·컬러 패턴을 기준 포즈에 고정하는 것까지만 확실하다.** 그 패턴에서 만든 Normal의 방향을 스키닝(뼈 회전)에 맞춰 돌리는 경로는 검증되지 않았다(G6).
7. 타일링 반복은 여러 방법을 섞어 줄인다. 저주파 노이즈 마스크로 지문을 "군데군데" 배치하고, RGBA 채널에 지문 4종을 담아 서로 다른 스케일·회전으로 섞고, 인스턴스별 랜덤 오프셋을 준다. 필요하면 Texture Variation/Hex-tiling을 쓴다.
8. Blender Bump 노드는 이렇게 옮긴다. Height × Distance를 Height→Normal 변환에 넣고, 원래 노멀과 Strength로 Lerp한다. Invert는 Height 부호 반전이다. **음각은 Height 단계에서 반전하는 것이 기준이다.** 높이장에서 파생한 Normal에 한해 디코딩된 XY(R·G)를 동시에 반전해도 수학적으로 같다(2.3). G만 뒤집는 것은 OpenGL↔DirectX 규약 변환이지 음각이 아니다.
9. **비용 표현 규칙(X-06):** 이 문서에서 "베이크하면 비용이 없다"는 **런타임 생성·변환·변위 평가의 추가 연산이 없어진다**는 뜻이다. 텍스처 조회(대역폭·캐시), 텍스처 메모리·스트리밍 비용은 남으며 별도로 적는다.

---

## 0. 전제 확인

| 항목 | 내용 | 상태 |
|---|---|---|
| UE 5.8 존재 | 정식 릴리스 노트 페이지 존재, 5.8.1 핫픽스(260+ 수정) 존재 | [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes], [확인: https://forums.unrealengine.com/t/5-8-1-hotfix-released/2738864] |
| 5.8 렌더링 신기능 중 본 과제 관련 | Substrate Toon Shading(Experimental)이 Substrate Blendable GBuffer(legacy) 모드 위에 구축됨. 표면 디테일(Normal) 파이프라인 자체가 바뀌었다는 서술은 발췌에서 보지 못함 | [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes] (발췌 일부 생략됨) |
| Substrate 사용 시 | Normal은 Substrate Slab BSDF의 Normal 입력으로 연결한다. Substrate가 기본값인지는 Agent A 담당 | [추정] — Agent A 문서 참조 |
| 사용 문서의 버전 | Bump mapping/Vector expressions/Texturing functions 문서는 버전 표기 없는 현행 dev.epicgames.com 문서. Noise 비용표·Render Target·Detail Texturing 일부는 4.26/4.27 문서 | 각 항목에 [버전차] 표기 |

---

## 1. 질문별 답

### Q1. 지문을 Normal Map으로 처리하는 것이 적절한가?

**결론: 적절하다. 실시간 게임에서는 기본값으로 삼을 만하다.** 다만 소스 데이터는 Height로 두는 것이 좋다.

근거:
- **스케일:** 점토 표면의 지문 골은 0.1~0.5mm 수준이다 [추정]. 일반 게임 메시의 정점 간격(수 mm~cm)보다 한두 자릿수 작다.
  - 기존 정점을 옮기는 WPO로는 사실상 표현할 수 없다.
  - Nanite Tessellation은 디스플레이스먼트 맵이나 프로시저럴 머티리얼로 런타임에 Nanite 메시를 변형한다(공식 문서는 "dynamic programmable displacement"로 설명). 그래서 원리상 기하 변위로 표현하는 것도 불가능하지는 않다 [확인: https://dev.epicgames.com/documentation/unreal-engine/nanite-virtualized-geometry-in-unreal-engine]. 다만 서브mm 지문을 기하로 만드는 데 드는 삼각형 밀도와 비용, 스켈레탈 메시 지원 여부를 따지면 **실시간 게임에서는 Normal 처리가 우선**이라는 것이 본 문서의 설계 판단이다 [추정].
  - 큰 굴곡과 Tessellation 지원 상태는 Agent C(Geometry) 영역이다.
- **필터링:** Normal Map은 밉맵이 있어 거리에서 자연스럽게 평탄해진다. DDX/DDY로 Height에서 노멀을 만들면 화면 해상도와 2x2 쿼드 단위 미분 때문에 블록·지글거림 아티팩트가 생긴다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/bump-mapping-without-tangent-space-in-unreal-engine] (PerturbNormalLQ 설명). 포럼에도 "카메라 거리에 따라 격자 아티팩트가 변한다"는 보고가 있다 [확인: https://forums.unrealengine.com/t/trying-to-create-normal-from-ddx-and-ddy-but-i-get-point-and-line-like-artifacts/2450372].
- **비용:** 베이크된 Normal은 Texture Sample 1회다. 런타임 변환 비용은 없지만 텍스처 조회 비용은 남는다. Height→Normal은 최소 3회 샘플(오프셋 방식)이거나 미분이 필요하다.
- **압축:** Normal Map 압축 설정(TC_Normalmap → BC5, 2채널 + Z 재구성)을 쓰면 품질 대비 메모리 효율이 좋다 [추정: 일반적 UE 텍스처 파이프라인 지식. 본 조사에서 5.8 문서로 재확인하지 못함].

한계:
- Normal Map만으로는 **자기 그림자(self-shadow)나 시차(parallax)가 없다.** 아주 낮은 각도의 조명에서는 지문이 "그려진" 느낌이 날 수 있다. 미니어처 촬영 느낌을 내려면 그레이징 라이트 조건을 Agent E와 함께 검증해야 한다.
- 지문은 **방향성 있는 패턴(동심 곡선)**이다. Normal Map을 회전시키면 탄젠트 공간 벡터도 같이 회전해야 한다. UV를 회전해서 샘플하면 노멀 XY 성분을 역회전해야 맞다 [추정: 일반 셰이딩 원리]. Triplanar에서는 축별 swizzle이 필요하다 [확인: https://bgolus.medium.com/normal-mapping-for-a-triplanar-shader-10bf39dca05a].

### Q2. Height Map을 직접 사용하는 것의 장점

| 장점 | 설명 | 상태 |
|---|---|---|
| 음각/양각 반전이 쉬움 | `OneMinus` 또는 `× -1` 한 번이면 끝난다(기준 경로). Normal에서는 높이장 파생 노멀에 한해 디코딩된 R·G 동시 반전으로 동등하다(2.3) | [추정: 수학적으로 h→−h이면 기울기 부호가 반전됨] |
| 합성이 정확함 | 여러 지문·도구 자국·노이즈를 **더하거나 Max**로 합친 뒤 노멀을 한 번에 계산하면 된다. Normal끼리 합성하면 `BlendAngleCorrectedNormals` 같은 근사가 필요하다 | [추정] |
| 1채널이라 패킹이 쉬움 | RGBA 텍스처 한 장에 지문 4종을 넣을 수 있다 | [추정] |
| 다른 채널로 재사용 | 같은 Height로 Roughness 마스크(골은 더 거칠게/매끈하게), Cavity/AO 어둡게, 베이스컬러 미세 변화를 만들 수 있다 | [추정] |
| `BumpOffset`(시차) 입력 | `BumpOffset` 노드는 Height를 받아 UV를 시차 보정한다. 지문 골이 깊어 보이게 할 수 있다 | [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/utility-material-expressions-in-unreal-engine] (목록에 BumpOffset 존재 확인, 세부 핀은 미확인) |

단점: 노멀이 필요하면 런타임 변환 비용이 들고(아래 표), 품질도 Normal Map보다 낮다(LQ의 블록, 오프셋 방식의 밉 불일치).

**권장(하이브리드):**
- 아트 소스는 Height로 만들고 관리한다(사진 스캔, 스컬프트, Blender에서 베이크).
- 출시 빌드에서는 **Normal(BC5) + 마스크 텍스처(R=Height/Cavity, G=Roughness 변조, B=지문 존재 마스크 …)**로 미리 베이크한다.
- 반전 여부는 베이크 단계에서 정한다. 같은 텍스처를 양각/음각 둘 다로 쓰고 싶으면 머티리얼에서 Normal의 R·G를 `× (-1,-1,1)`하는 스태틱 스위치를 둔다.

### Q3. Texture Sample vs Procedural 비용 차이

공식 `ENoiseFunction` 문서의 비용표 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/ENoiseFunction] [버전차: 4.26/4.27 문서와 수치 대부분 동일, Simplex 설명은 버전마다 다름 — https://docs.unrealengine.com/4.27/API/Runtime/Engine/Materials/ENoiseFunction/index.html]:

| `Noise` Function 옵션 | 비용(문서 기준, 레벨=옥타브당) | 비고 |
|---|---|---|
| Simplex – Texture Based | ~77 instr + 텍스처 4회 | 직접 사용과 범프 모두 고품질, 타일링 불가 |
| Fast Gradient – 3D Texture | ~16 instr + 텍스처 1회 | 항상 16 주기로 타일링. 문서에 **"BAD for bumps"**, 모바일 미지원 |
| Gradient – ALU | 비타일 ~80 / 타일 ~143 instr | 텍스처 없음 |
| Value – ALU | 비타일 ~53 / 타일 ~118 instr | 저품질. 예전에 Gradient로 잘못 표기됐던 것 |
| Voronoi – ALU | Quality 1~4 = 셀 8/16/27/32개 탐색 × 셀당 ~20 instr | Q1 1옥타브 ≈ 160 instr. 6옥타브 Q4 ≈ 3800 instr(2016 블로그) |

- Epic 블로그는 Voronoi 고품질 옵션을 "expensive"라 하고 **룩을 잡은 뒤 텍스처로 베이크하라**고 권고한다 [확인: https://www.unrealengine.com/en-US/tech-blog/getting-the-most-out-of-noise-in-ue4] [버전차: 2016, UE 4.13 시기].
- 포럼에는 5.6에서 `Noise` 출력이 Output Max를 넘는다는 보고가 있다(사용자 보고) [확인: https://forums.unrealengine.com/t/material-noise-node-produces-values-out-of-range/312994].

**지문을 프로시저럴로 만들 때의 실제 비용:**
- 지문(동심 곡선) = `sin(distance(UV, center) × freq + warpNoise × k)` 같은 구조다. 왜곡용 Noise 2~3옥타브(160~240 instr) [추정]에 사인과 거리 계산이 더해진다.
- 노멀을 얻으려면 `PerturbNormalHQ` 방식은 이 그래프를 **3개 위치에서** 평가해야 한다. 그래서 Height 생성 연산이 약 3배로 늘어난다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/bump-mapping-without-tangent-space-in-unreal-engine] [추정: 정확한 배율은 컴파일러 최적화에 따라 다름]. DDX/DDY 방식은 1회 평가지만 품질이 낮다.
- Texture Sample 비용은 메모리 대역폭과 캐시에 달려 있어 ALU instruction 수와 직접 비교할 수 없다. **실측 없이 배율이나 정량 비교는 하지 않는다.** 테스트 T2에서 동일한 룩으로 A/B 측정할 것.
- 품질 면에서도 손으로 누른 지문의 불규칙성(끊김, 겹침, 압력 차이)은 스캔이나 스컬프트 텍스처가 훨씬 낫다 [추정].

**결론:** 지문은 텍스처로 하고, 프로시저럴 Noise는 **저주파 굴곡·Roughness 변화·마스크**에만 쓴다. 그것도 가능하면 베이크한다(4장 베이크 그래프).

### Q4. UV 없는 메시에도 지문 적용 가능?

**가능하다. 난이도는 낮음~중간.** 방법별로 정리한다.

| 방법 | 가능 여부 | 구현 난이도 | 문제점 |
|---|---|---|---|
| `WorldAlignedTexture` / `WorldAlignedNormal` (World 투영) | 가능 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/texturing-material-functions-in-unreal-engine] | 낮음(엔진 기본 함수) | 문서가 **움직이는 오브젝트는 텍스처가 떠다니는(floating) 것처럼 보인다**고 명시 [확인: 같은 URL, zh-CN 판 발췌]. 텍스처마다 샘플 3회 |
| Local 공간 Triplanar | 가능 | 중간: 기본 함수는 World 투영이라 함수를 복제·수정하거나 커뮤니티 "Modernized" 함수를 써야 함 | 포럼 답변: "local space로 투영 가능하지만 함수를 직접 수정해야 한다" [확인: https://forums.unrealengine.com/t/is-it-possible-to-lock-a-worldaligned-texture/392536]. 비균일 스케일 오브젝트는 늘어남 |
| 3D 위치 기반 Procedural Noise | 가능(`Noise`의 Position 입력에 위치를 넣음) | 낮음 | 비용(Q3). 지문 형태는 어려움 |
| 엔진 내 UV 생성 후 일반 UV 매핑 | 가능 [추정: Modeling Mode에 UV 관련 툴이 있음. 5.8 툴 이름은 미확인] | 낮음~중간 | 에셋 수정이 필요. 소규모 팀이면 DCC에서 Auto UV 하는 쪽이 현실적 |
| DBuffer Decal(정적 배경에 손자국 배치) | 가능 [추정] | 낮음 | 스켈레탈 메시에는 부적합(투영식이라 따라 움직이지 않음) |

- `WorldAlignedNormal`에는 고품질 변형(`WorldAlignedNormal_HighQuality`)이 있다. 축에서 벗어난 면의 노멀 왜곡이 적다 [확인: https://80.lv/articles/ue5-triplanar-deep-dive-from-worldalignedtexture-to-high-quality-normals-part-2] (커뮤니티 기사). 입력은 TextureSize(월드 유닛 XYZ), 투영 위쪽 축 등 [확인: https://dev.epicgames.com/documentation/unreal-engine/texturing-material-functions-in-unreal-engine?lang=zh-CN 발췌]. 정확한 핀 이름은 **5.8 에디터에서 확인 필요** [미확인].
- 출력이 탄젠트 공간인지 월드 공간인지 확정하지 못했다 [미확인]. 그래서 G5는 **두 경우를 분기**해서 제시한다(탄젠트 출력이면 `FlattenNormal` 경로, 월드 출력이면 월드 표면 노멀과 Lerp하는 경로). 머티리얼의 `Tangent Space Normal` 설정도 출력 공간에 맞춘다. 5.8 에디터에서 함수 내부를 열어 확정할 것(T7).
- 블렌딩이 흐릿해지는 문제: 포럼에서는 함수 내부 샘플러 소스를 바꾸라는 해결책을 제시한다 [확인: https://forums.unrealengine.com/t/worldalignedtexture-node-is-blurring-texture/411683/16] (커뮤니티).

### Q5. 애니메이션 캐릭터에서 텍스처 미끄러짐 방지

**원인:** World 위치를 쓰면 이동이나 회전 때 흐른다. `LocalPosition`도 스켈레탈 메시에서는 **스키닝 후 위치**라 포즈가 바뀔 때마다 흐른다 [확인: https://forums.unrealengine.com/t/how-do-i-sample-localposition-in-material-of-skeletalmesh-before-pose-deformation-is-applied/484439].

**해결책(우선순위순):**

1. **UV 기반(권장, 난이도 낮음):** UV는 정점에 붙어 있어 스키닝되어도 미끄러지지 않는다. 관절에서 늘어나기는 하는데, 점토가 늘어나는 것처럼 보여 오히려 자연스러울 수 있다 [추정]. 동물 캐릭터처럼 수가 적은 핵심 에셋은 UV를 펴는 비용이 가장 확실한 투자다.
2. **Pre-Skinned Local Position + Pre-Skinned Local Normal Triplanar (난이도 중간):**
   - 공식 문서: Pre-Skinned Local Position은 "스켈레탈 메시의 기본 포즈 위치를 per-vertex 출력용으로 제공"한다. Pre-Skinned Local Normal과 함께 쓰면 "로컬 정렬 tri-planar 머티리얼과 메시 정렬 효과"를 만들 수 있다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/vector-material-expressions-in-unreal-engine].
   - **per-vertex 전용**이므로 `VertexInterpolator` 노드(또는 Customized UVs)로 픽셀 단계에 넘겨야 한다. 정점 단위 보간이라 저폴리 메시에서는 투영 경계가 부정확할 수 있다 [추정].
   - 이름 대응(UI 표시명 → C++ 클래스):
     - Pre-Skinned Local Position → `UMaterialExpressionPreSkinnedPosition` [확인: https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionPreSkinnedPos-]
     - Pre-Skinned Local Normal → `UMaterialExpressionPreSkinnedNormal` (헤더 `Materials/MaterialExpressionPreSkinnedNormal.h`) [확인: https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionPreSkinnedNor-]
     - 초판의 `UMaterialExpressionPreSkinnedLocalNormal`이라는 클래스명은 오기였다(7장 02-01 참조).
     - **문서 간 통일(X-05):** 통합본에서는 위 두 C++ 이름(`UMaterialExpressionPreSkinnedPosition`, `UMaterialExpressionPreSkinnedNormal`)과 UI명(Pre-Skinned Local Position / Pre-Skinned Local Normal)을 기준 표기로 쓸 것을 제안한다. 03/04 문서의 표기가 다르면 이쪽으로 맞춘다. 5.8 API 페이지에 `application_version=5.8` 인덱스가 있다는 것은 리뷰 근거이고, 내 검색으로는 버전 파라미터 없는 페이지에서 클래스 존재만 확인했다.
   - **"고정"과 "변환"의 구분(X-05):** 미끄러짐 방지는 두 문제로 나눠서 정의한다.
     - **고정할 것 = 스칼라 패턴:** Noise, 마스크, Height, 컬러처럼 방향이 없는 값이다. Pre-skinned 좌표로 샘플하면 표면에 붙는다. 03 문서의 "참조 포즈 기준 스칼라 Noise로 WPO 크기를 정한다"도 이 범주다. 단, WPO **방향** 벡터는 다음 항목의 문제다.
     - **변환할 것 = 벡터 방향:** 기준 포즈에서 만든 Normal이나 WPO 방향은 현재 스키닝 회전을 따라 돌려야 한다. 내장 경로가 확인되지 않았다(G6-b).
     - 캐릭터 Normal의 기본안은 **검증된 UV 경로(G1)**다.
   - **한계(02-06):** 이 노드로 확실히 고정되는 것은 **패턴(스칼라·컬러)의 위치**까지다. 기준 포즈 공간에서 만든 노멀 벡터를 현재 스키닝된 방향으로 돌리는 내장 경로는 확인되지 않았다. 포럼의 Epic 측 답변도 "정점별 bone transform을 머티리얼에 넘기는 간단한 시스템은 없다"는 취지다. 대안으로 pre/post 스키닝 위치 차이와 현재 법선으로 행렬을 구성하는 우회법이 제시돼 있다 [확인: https://forums.unrealengine.com/t/is-there-a-way-to-add-local-position-offset-in-material/2652029] [버전차: 5.6 시기 스레드]. 또 참조 노멀과 현재 노멀 한 쌍만으로는 노멀 축 주위의 비틀림(twist)이 하나로 정해지지 않는다 [추정: 기하학적 사실].
   - 정적 메시에서는 일반 로컬 위치를 반환한다는 서술이 한국어 문서 발췌에 있었다 [확인: https://dev.epicgames.com/documentation/ko-kr/unreal-engine/vector-material-expressions-in-unreal-engine — 영문판 대조는 못 함].
   - **Morph Target** 변형은 pre-skinned 좌표에 포함되는지 불명확하다. 모프로 크게 변하는 부위(얼굴)는 흐를 수 있다 [미확인].
3. **Nanite Skinned Mesh 사용 시 주의:** 5.5~5.7에서 Nanite 스켈레탈 메시의 `LocalPosition`, Pre-Skinned Local Bounds, 버텍스 컬러 관련 버그 보고가 있다. `LocalPosition` 문제는 Epic이 "5.7에서 수정된 것으로 보임"이라고 답했다 [확인: https://forums.unrealengine.com/t/material-localposition-node-does-not-work-correctly-with-nanite-skinned-meshes/2689274], [확인: https://forums.unrealengine.com/t/ue5-5-4-skeltalmesh-nanite-pre-skinned-local-bounds/2531154]. Nanite Tessellation을 켜면 pre-skinned Triplanar가 깨졌다는 보고도 있다 [확인: https://forums.unrealengine.com/t/triplanar-mapping-for-skeletal-meshes-and-nanite-tesselation/2055956] (구버전). **5.8에서 `PreSkinnedLocalPosition`이 Nanite Skinned Mesh에서 정상 동작하는지는 미확인** → 테스트 T3 필수.
4. **Vertex Color/Mesh Paint로 지문 마스크:** 정점에 붙으므로 미끄러지지 않는다. 다만 해상도가 정점 밀도로 제한돼 마스크(어디에 지문이 많은지)용으로만 쓸 수 있다 [추정]. Nanite 스켈레탈에서 버텍스 컬러가 검게 나오는 보고가 있다(5.6.1/5.7 preview) [확인: https://forums.unrealengine.com/t/vertex-color-does-not-work-on-skeletal-mesh-with-nanite-enabled/2672630].

### Q6. 균일 반복(타일링) 해결

지문은 원래 **"불균일하게, 손이 닿은 곳에만"** 있어야 자연스럽다. 타일링 해결은 곧 배치 설계다.

| 기법 | 내용 | 상태/난이도 |
|---|---|---|
| ① 존재 마스크 | 저주파 Noise(베이크된 텍스처)나 Vertex Color로 지문 강도를 0~1 변조한다. 패치 단위로 나타나게 | [추정] 난이도 낮음 |
| ② 채널 패킹 + 다중 스케일·회전 | RGBA에 지문 Height 4종을 넣고 각기 다른 UV 스케일·회전·오프셋으로 샘플한 뒤 Max/가산 합성 | [추정] 난이도 낮음. 샘플 수 증가 |
| ③ 인스턴스 랜덤 | `PerInstanceRandom`(ISM/HISM), 오브젝트 위치 해시, Custom Primitive Data로 UV 오프셋·회전을 바꿈 | [추정] 난이도 낮음. Custom Primitive Data는 Agent D 참조 |
| ④ Texture Variation 노드 | 4.26에서 도입된 비반복 타일링용 노드라는 커뮤니티 서술 [확인: https://forums.unrealengine.com/t/material-randomize/154369], [확인: https://forums.unrealengine.com/t/community-tutorial-material-texture-variation-node/2531767]. **공식 레퍼런스 페이지는 찾지 못함** | [미확인: 5.8 공식 문서]. 노멀 맵에 쓸 때 회전 보정이 되는지 확인 필요 |
| ⑤ Hex-tiling / Stochastic tiling | "Practical Real-Time Hex-Tiling"의 UE5 머티리얼 구현(커뮤니티) [확인: https://engelmanna.artstation.com/projects/ArB0aX], "Tiling and Blending" 기반 함수(4.22 시기) [확인: https://forums.unrealengine.com/t/randomized-tiling-function-eliminate-repeating-patterns-in-your-textures/124519] | 커뮤니티 구현. 샘플 3회 이상. 노멀은 회전 보정 필요 |
| ⑥ 매크로 변화 | 저주파 BaseColor·Roughness 변화를 겹쳐 눈이 반복 패턴을 잡지 못하게 함 | [추정] Agent A와 연계 |
| ⑦ `DetailTexturing` 함수 | 기본 텍스처 위에 고배율 Detail Diffuse/Normal을 얹는 공식 함수 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/adding-detail-textures-to-unreal-engine-materials] | Detail Normal 스케일링이 수동 구성과 다르다는 버그 기록(UE-11877) [확인: https://issues.unrealengine.com/issue/UE-11877] [버전차: 4.x 시기] |

---

## 2. Blender 대응

### 2.1 Blender Bump 노드 → Unreal

Blender Bump 노드 정의 [확인: https://docs.blender.org/manual/en/4.5/render/shader_nodes/vector/bump.html]:
- **Strength:** 범프 없음 ↔ 완전 범프 사이를 보간
- **Distance:** Height 값의 배율
- **Invert(속성):** 표면 바깥이 아닌 **안쪽으로** 변위(음각)
- **Height:** 텍스처를 연결하는 입력
- 4.4/5.x 매뉴얼에는 **Filter Width**(기본 0.1, 미분 필터 폭) 입력이 추가됨 [확인: https://docs.blender.org/manual/en/5.2/render/shader_nodes/vector/bump.html]

| Blender | Unreal 대응 | 정확도 | 주의 |
|---|---|---|---|
| Height 입력 | 스칼라 Height(텍스처 R 채널 등) | 동일 | — |
| Distance | Height에 `Multiply`(Scalar Parameter `BumpDistance`) | 근사 | Blender는 월드 단위 거리, UE는 함수마다 스케일 정의가 다름 → 눈으로 매칭 |
| 미분 계산 | DDX/DDY 수식(G3-a, `PerturbNormalLQ`와 같은 원리) ≈ Eevee 방식, `PerturbNormalHQ`(3위치 평가) ≈ 고품질 | 근사 | 둘 다 **월드 공간 노멀**을 출력 → 머티리얼 `Tangent Space Normal` 끄기 필수. `PerturbNormalLQ`는 공식 문서상 "참고용, Material Function Library에 미노출" [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/bump-mapping-without-tangent-space-in-unreal-engine]. 5.8에서 노드 검색이나 에셋 경로로 접근할 수 있는지 [미확인] |
| Strength | `Lerp(A=VertexNormalWS(또는 기존 노멀), B=범프 노멀, Alpha=Strength)` → `Normalize`. 탄젠트 공간이면 `FlattenNormal` | 근사 | Lerp 후 정규화 필요 |
| Invert | Height `× -1`(또는 `OneMinus`. 노멀에는 상수 오프셋이 무관하므로 결과 동일) | 동일 | Normal Map 상태라면 R·G 둘 다 반전 |
| Filter Width | `NormalFromHeightmap`/`Texture Graph` 오프셋 값, 또는 Height 밉 바이어스 | 근사 | UE에 직접 대응되는 파라미터 없음 [추정] |
| Bump 체인(여러 Bump 직렬 연결) | Height를 먼저 합산한 뒤 1회 변환(권장), 또는 Normal끼리 `BlendAngleCorrectedNormals` | 근사 | — |

### 2.2 Height → Normal 생성 (Unreal 측 선택지)

| 방법 | 동작 | 품질 | 비용 | 상태 |
|---|---|---|---|---|
| DDX/DDY 수식 (= `PerturbNormalLQ` 원리) | DDX/DDY로 미분 → 월드 노멀 | 낮음(2x2 블록) | 낮음 | 원리 [확인: bump-mapping 문서]. `PerturbNormalLQ` 함수 자체는 "참고용, Library 미노출" → G3-a 수식을 직접 구성하는 것을 기본으로 안내 |
| `PreparePerturbNormalHQ` + `PerturbNormalHQ` | 3개 위치(center/right/down)에서 스칼라 함수를 평가 | 높음 | Height 그래프 × 3 [추정] | [확인: bump-mapping 문서]. 핀 구성 [미확인] |
| `NormalFromHeightmap` (머티리얼 함수, Procedurals) | Texture Object를 받아 내부에서 오프셋 샘플 | 중~높음 | 샘플 3~4회 [추정] | 공식 Procedurals 문서에 등재 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/procedurals-material-functions-in-unreal-engine]. **스칼라(float) Height는 받지 못한다**(오프셋 샘플을 위해 Texture Object 필요. 포럼 설명) [확인: https://forums.unrealengine.com/t/create-normal-map-from-generated-height-map/138800]. 리뷰가 제시한 입력(TextureObject/Coordinates/Height Bias/Height)은 공식 문서에 있다고 하지만, 내 검색 발췌로는 Coordinates만 확인했다 → 5.8 핀 [미확인] |
| Texture Graph `NormalFromHeightMap` 표현식(에디터 베이크) | 입력 이미지에서 오프셋 샘플로 노멀 생성 → 정적 텍스처로 출력 | 높음 | 런타임 생성·변환 연산 없음. 텍스처 조회 1회 + 텍스처 메모리·스트리밍은 남음 | API 존재 [확인: https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/TextureGraph/UTG_Expression_NormalFromHeightM-]. 5.8 플러그인 성숙도(Experimental/Beta) [미확인] |
| 외부 툴(Blender 베이크, Substance 등) | — | 높음 | 런타임 생성·변환 연산 없음. 텍스처 조회 1회 + 텍스처 메모리·스트리밍은 남음 | Blender는 OpenGL 규약 → UE 임포트 때 `Flip Green Channel` [확인: https://forums.unrealengine.com/t/normal-maps-baked-in-blender-are-incorrectly-rendered/291743] (커뮤니티) |
| 텍스처 임포트 시 자동 변환 | UE4에서 Height가 임포트 때 노멀로 변환됐다는 포럼 보고 | — | — | [미확인: 5.8 동작] |

**공통 도식 — 입력 타입별 Height→Normal 경로 (X-04, 03/F 문서와 공유용)**
```
 Height 소스가 무엇인가?
 │
 ├─(1) 텍스처 에셋 그 자체 (Texture Object)
 │       └─► [NormalFromHeightmap]  ← Texture Object 전용. 내부에서 오프셋 샘플
 │              (TextureSample 출력·스칼라·Noise 결과는 연결 불가)
 │
 ├─(2) 임의의 스칼라 값 (Noise 결과, 여러 텍스처 합성, 수식)
 │       ├─(2a) DDX/DDY 수식 (G3-a)   ← 1회 평가, 저품질(2x2 블록)
 │       └─(2b) 3위치 평가 (G3-b)     ← [PreparePerturbNormalHQ]: "좌표"를 받아 3개 위치 출력
 │                                       → 같은 스칼라 그래프를 각 위치에서 평가 → 3개 Height "값"
 │                                       → [PerturbNormalHQ]: 3개 값을 받아 월드 노멀 출력
 │                                       ※ 위치(좌표)와 Height(값)를 혼동하지 말 것. 실제 핀 이름 [미확인]
 │
 └─(3) 어떤 스칼라든 → 에디터에서 텍스처로 베이크 (G4 / Texture Graph / DCC)
         └─► 이후 Normal 텍스처 1회 샘플(G1). 또는 Height 텍스처로 구우면 (1) 사용 가능
```
- **삭제한 경로:** "스칼라 Noise나 합성 Height → `NormalFromHeightmap`"은 타입이 맞지 않아 이 문서에서 쓰지 않는다. 03/F 문서에 같은 제안이 있다면 위 (2a)/(2b)/(3) 중 하나로 바꿔야 한다(문서 간 정합 메모).

### 2.3 Fingerprint Height 반전(음각) 표현

- 실제 점토에 손가락으로 남긴 지문은 **피부 융선이 눌러 만든 홈**이다. 따라서 텍스처의 "융선=밝음(높음)"을 그대로 쓰면 양각이 된다. 음각을 원하면 반전한다. SouthernShotty 영상의 "Inverted Fingerprint Height"도 이 의도로 보인다 [추정: 영상 원문 확인은 Agent F 담당].
> **통일 설명(X-02, F 문서와의 정합):** 음각은 **원칙적으로 Height 단계에서 반전하는 것이 기준**이다(소스 관리·베이크 단계 권장). 이미 만든 Normal에서 반전하는 것은 **그 Normal이 높이장(height field)에서 파생된 경우에 한해** 수학적으로 같다. 높이장 h에서 파생한 탄젠트 노멀은 n ∝ (−∂h/∂u, −∂h/∂v, 1)이다. h → −h이면 (∂h/∂u, ∂h/∂v, 1)이 되므로, 디코딩된 XY를 동시에 반전하는 것과 정확히 같다(Z 불변, 정규화 길이 불변) [추정: 수식 유도. 높이 미분으로 노멀을 만든다는 원리는 https://dev.epicgames.com/documentation/en-us/unreal-engine/bump-mapping-without-tangent-space-in-unreal-engine]. 하이폴리 베이크 노멀처럼 높이장으로 환원되지 않는 노멀(언더컷, 메시 곡률 포함)에서는 XY 반전이 **근사**일 뿐이다. 이 문서의 지문 텍스처는 Height 소스에서 생성하므로 XY 반전 토글(G1의 `FP_Invert`)을 런타임 편의 기능으로 허용한다. F 문서의 "반드시 Height 단계에서 반전"은 일반적인 노멀 맵에 대한 보수적 규칙으로 보면 두 문서는 모순되지 않는다.

- **Height 경로:** `Height × -1` → 노멀 변환. 이게 가장 정확하다(기준).
- **Normal Map 경로(높이장 파생 노멀 한정):** **디코딩된**(TextureSample 출력, −1~1 범위) 탄젠트 노멀에 `× float3(-1, -1, 1)` = 기울기 반전 = 음각. 0~1로 인코딩된 텍스처 색 채널을 반전(1−x)하는 것과는 다른 연산이다. 노멀 압축 샘플러를 거친 출력에 곱하는 것이 맞다. **`Flip Green Channel`(G만 반전)은 OpenGL↔DirectX 규약 변환이지 음각이 아니다.** 둘을 혼동하면 "한 축만 반전된" 이상한 조명이 나온다 [추정: 수학적 사실. 포럼에서도 G 채널 혼동 사례 다수 — https://forums.unrealengine.com/t/how-to-inverted-normal-heights/2678313].
- 음각 지문이 더 설득력 있으려면 홈 바닥을 **약간 어둡게(Cavity)** 하고 Roughness를 살짝 다르게 준다. 같은 Height 텍스처에서 뽑는다 [추정].

---

## 3. Material Graph / 노드 구성 (텍스트 다이어그램)

> 노드 이름은 UE 머티리얼 에디터 표기 기준. `MF_`는 제안하는 커스텀 Material Function 이름(가칭)이다. 엔진 함수 핀 이름은 5.8에서 다를 수 있으므로 [미확인] 표시된 곳은 에디터에서 확인할 것.

### G1. 기본(권장): UV 기반 Detail Fingerprint Normal — 캐릭터·주요 소품

```
[TextureCoordinate (Index 0)]
        │
        ├─► [Multiply] ◄── [ScalarParameter "FP_Tiling" (예: 8~20)]
        │       │
        │       ├─► [CustomRotator] ◄── [ScalarParameter "FP_Rotation"]   (UV 회전, 선택)
        │       │        │
        │       │        ▼
        │       │   [TextureSample  T_Fingerprint_N (BC5, Normal)]  ─► RGB(탄젠트 노멀)
        │       │        │
        │       │        ▼
        │       │   [Multiply] ◄── [StaticSwitch "FP_Invert" : (1,1,1) / (-1,-1,1)]   ← 음각 토글
        │       │        │
        │       │        ▼
        │       │   [FlattenNormal] ◄── Flatness = 1 - (FP_Strength × FP_Mask)
        │       │        │
        │       ▼        ▼
        │   (마스크)  [BlendAngleCorrectedNormals]
        │                 BaseNormal ◄── [TextureSample T_Base_N] (기본 형태 노멀, 없으면 Constant3 (0,0,1))
        │                 AdditionalNormal ◄── 위 지문 노멀
        │                     │
        │                     ▼
        │              [Normalize] ──────────────────────────► Material Normal (Tangent Space Normal = ON)
        │
        └─► [TextureSample T_Clay_Masks (R=FP Height/Cavity, G=Roughness var, B=FP Presence, A=예비)]
                   R ─► [Lerp 1 → CavityDarken] ─► [Multiply] ─► BaseColor 미세 어둡게
                   G ─► [Lerp RoughMin/RoughMax] ─► Roughness (Agent A 그래프와 결합)
                   B ─► FP_Mask (위 FlattenNormal의 Flatness 계산에 사용)
```

- `CustomRotator`로 노멀 텍스처 UV를 회전하면 탄젠트 XY가 같이 돌지 않는다. 회전량이 크면 노멀 RG를 역회전하는 2x2 회전을 추가한다 [추정]. 지문처럼 방향이 뚜렷하지 않은 패턴은 작은 회전이면 눈에 잘 띄지 않을 수 있다 [추정].
- `BlendAngleCorrectedNormals`는 순수 탄젠트 공간 연산이다. 이 근거는 Epic 개발자 포럼의 **일반 사용자 논의**이며 Epic 직원의 공식 보증이 아니다 [확인: https://forums.unrealengine.com/t/is-blendanglecorrectednormals-the-correct-way-to-combine-two-normals/115323]. 원리는 Reoriented Normal Mapping(RNM)이다. flat 기준축 (0,0,1)을 base normal로 회전시키는 변환을 detail normal에 적용한다 [확인: https://blog.selfshadow.com/publications/blending-in-detail/]. 따라서 탄젠트 공간 두 노멀을 넣는 용도이고, 임의의 월드 노멀 두 개를 넣는 연산이 아니다. 경로: `/Engine/Functions/Engine_MaterialFunctions02/Utility/BlendAngleCorrectedNormals` [확인: https://forums.unrealengine.com/t/blendnormalsandroughness-blendanglecorrectednormals/315329] (포럼 표기). 평탄 노멀끼리 합성해도 정규화되지 않는다는 보고가 있어 뒤에 `Normalize`를 둔다 [확인: 같은 스레드 계열, 사용자 보고].

### G2. 다중 지문 패킹 + 타일링 분산 (G1의 지문 노멀 부분 대체)

```
T_FP_Height_RGBA (선형, sRGB OFF; R/G/B/A = 지문 4종 Height)

UV0 ─► [Multiply s1] ─► [CustomRotator r1] ─► [TextureSample] ─► .R ─┐
UV0 ─► [Multiply s2] ─► [Add offset2]       ─► [TextureSample] ─► .G ─┤
UV0 ─► [Multiply s3] ─► [CustomRotator r3] ─► [TextureSample] ─► .B ─┼─► [Max] 또는 [Add+Saturate] ─► H_fp
UV0 ─► [Multiply s4] ─► [Add offset4]       ─► [TextureSample] ─► .A ─┘
                                                                     │
[T_Clay_Masks.B (Presence) 또는 VertexColor.R] ──► [Multiply] ◄──────┘
                                                        │
                                                        ▼
                         [Multiply × -1 (FP_Invert)] × [ScalarParameter "BumpDistance"]
                                                        │
                                                        ▼
                                   H_final (스칼라)
                                                        │
              ┌─────────────────────────────────────────┼───────────────────────────────┐
              ▼                                         ▼                               ▼
   (A) G3-a DDX/DDY 수식                (B) G3-b 3위치 평가                (C) G4로 텍스처 베이크
       추가 샘플 없음, 저품질               위 합성식 전체(샘플 4회)를            → BC5 Normal 1장
                                           center/right/down 3곳에서 반복          → G1 경로로 사용
                                           = 샘플 4×3=12회 [추정]               (Height 텍스처로 구우면 G3-c 가능)
```

- **주의(02-02 반영):** G2의 결과는 **스칼라 H**다. G3-c `NormalFromHeightmap`은 Texture Object를 요구하므로 이 결과를 **직접 받을 수 없다.** 스칼라 H를 노멀로 바꾸는 방법은 (A) DDX/DDY 또는 (B) 3위치 평가뿐이다. (B)는 각 위치에서 합성식 전체(텍스처 4회 조회)를 다시 계산해야 한다. 아니면 (C) 먼저 텍스처로 베이크한다.
- **비용 분리:** (C)의 베이크 비용은 에디터에서 한 번만 든다. 런타임에는 생성·변환 연산이 없어지고, BC5 Normal 샘플 1회(+마스크)의 조회 비용과 텍스처 메모리·스트리밍 비용이 남는다(X-06). **출시 빌드에서는 (C)를 권장**한다 [추정].

### G3. Height → Normal 런타임 변환 3종 (Blender Bump 재현)

**G3-a. DDX/DDY (Blender Eevee Bump과 가장 유사, 저비용·저품질)**
```
H (스칼라, × BumpDistance)
   ├─► [DDX] ─► dHdx
   └─► [DDY] ─► dHdy
[AbsoluteWorldPosition] ─► [DDX] ─► dPdx ;  ─► [DDY] ─► dPdy
[VertexNormalWS] = N
   R1 = Cross(dPdy, N) ; R2 = Cross(N, dPdx) ; det = Dot(dPdx, R1)
   Grad = Sign(det) × (dHdx × R1 + dHdy × R2)
   N' = Normalize( Abs(det) × N − Grad )
   → [Lerp(N, N', Strength)] → [Normalize] → Normal (Tangent Space Normal = OFF)
```
- 위는 Mikkelsen 계열 "bump mapping without tangent space"의 일반 공식이다(PerturbNormalLQ와 같은 원리) [추정: 공식 문서는 함수 이름과 원리만 설명하고 내부 수식은 노출하지 않음. Epic 문서에 첨부된 원 논문 PDF(mm_sfgrad_bump.pdf)가 있음 — https://docs.unrealengine.com/4.27/Attachments/RenderingAndGraphics/Materials/BumpMappingWithoutTangentSpace/mm_sfgrad_bump.pdf, 내용 직접 미확인].
- **수정(02-04):** 공식 문서는 `PerturbNormalLQ`를 "참고용으로만 제공되며 Material Function Library에 노출되지 않는다. 대신 PerturbNormalHQ를 쓰라"고 설명한다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/bump-mapping-without-tangent-space-in-unreal-engine]. 따라서 **위 수식을 노드(`DDX`, `DDY`, `Cross`, `Dot`, `Sign`, `Normalize`)로 직접 구성하는 것을 기본안으로 한다.** 5.8 엔진 콘텐츠에 해당 에셋이 남아 있어 경로로 참조할 수 있는지는 [미확인]이다(함수가 없다고 판정하는 것이 아니라 공개 여부가 미확인이라는 뜻).

**G3-b. PerturbNormalHQ (고품질, Height를 3개 위치에서 평가)**
```
 ① 좌표 준비
[PreparePerturbNormalHQ]
   입력: H를 평가할 "좌표"(예: 월드 위치 또는 UV) — Height 값이 아님   ※ 실제 핀 이름·타입 [미확인]
   출력: 3개 평가 위치 (center / right / down) + 필터 폭
        │
 ② Height 평가 (같은 Height 그래프를 3번 복제하거나 MF로 묶어 3번 호출)
        ├─► H(center)
        ├─► H(right)
        └─► H(down)
        │
 ③ 노멀 계산
[PerturbNormalHQ]  ◄── H(center), H(right), H(down)  (+ ①의 필터 폭 등)   ※ 핀 이름 [미확인]
        │
        ▼
   WorldSpaceNormal ─► [Lerp(VertexNormalWS, ·, Strength)] ─► [Normalize] ─► Normal (Tangent Space Normal = OFF)
```
- 문서: "PerturbNormalHQ는 세 샘플 위치에서 스칼라 함수를 여러 번 계산해 ddx/ddy보다 정밀한 미분을 얻는다. PreparePerturbNormalHQ는 PerturbNormalHQ에 필요한 세 샘플 위치를 계산한다." [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/bump-mapping-without-tangent-space-in-unreal-engine]
- **수정(02-03):** 초판에는 "ComputeFilterWidth는 라이브러리에 노출되지 않는다"는 인용이 있었다. 재확인해 보니 "참고용, Library 미노출" 고지는 `PerturbNormalLQ`에 붙어 있었다. 잘못된 인용이라 삭제했다.
- Prepare 함수의 입력에 대해서는 공식 문서 안에서도 설명과 표가 불일치한다는 지적이 2015년 포럼에 있다 [확인: https://forums.unrealengine.com/t/prepareperturbnormalhq-usage/21980] [버전차: 2015 자료]. 위 ①~③의 역할 구분(좌표 → 3위치 Height → 노멀)은 문서 설명에 근거한 구조이고, **실제 5.8 핀 이름과 타입은 에디터 확인 전까지 [미확인]**이다.

**G3-c. NormalFromHeightmap (텍스처 Height 전용)**
```
[TextureObjectParameter "FP_Height"] ─► [NormalFromHeightmap]
[TextureCoordinate × FP_Tiling]      ─►   (UV 입력)
[ScalarParameter "BumpDistance"]     ─►   (강도/스케일 입력)      ※ 핀 이름 [미확인]
                                      └─► 탄젠트 공간 노멀 [추정] ─► G1의 FlattenNormal 이후 경로로
```
- 공식 문서: Procedurals Material Functions 페이지에 `NormalFromHeightmap`이 등재돼 있다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/procedurals-material-functions-in-unreal-engine]. 초판의 "공식 문서 없음"은 검색 실패를 일반화한 오류였다(02-05).
- Texture **Sample**이 아니라 Texture **Object**를 넣어야 한다. 오프셋 샘플로 기울기를 구하기 때문이다(포럼 설명) [확인: https://forums.unrealengine.com/t/create-normal-map-from-generated-height-map/138800]. 그래서 **텍스처 원본 Height 전용**이고, G2처럼 합성한 스칼라 H는 넣을 수 없다.
- 리뷰에 따르면 공식 문서의 입력은 TextureObject / Coordinates / Height Bias / Height다. 내 재검색 발췌에서는 Coordinates(사용자 UV로 타일링 지정)만 확인했다. 5.8 실제 핀 이름과 출력 공간은 [미확인]이다.

### G4. 에디터 베이크: Procedural/Height → 정적 텍스처

```
[M_Bake_FP]  (Material Domain = Surface, Shading Model = Unlit)
   Emissive = Normal을 0~1로 인코딩: (N × 0.5 + 0.5)   또는 Height/마스크 RGBA 패킹
   UV = TextureCoordinate (타일링 단위 1)
        │
[Editor Utility Blueprint / Actor Blueprint의 CallInEditor 이벤트 "Bake"]
   └─► [Draw Material to Render Target]  (Texture Render Target = RT_FP_2048, Material = M_Bake_FP)
           │
           ▼
   Content Browser에서 RT 우클릭 → Create Static Texture   ※ 5.8 메뉴명 [미확인]
           │
           ▼
   생성된 텍스처의 Compression Settings = Normalmap(BC5), sRGB OFF
```
- **실행 미검증 사항:** Render Target의 포맷과 감마(8bit sRGB면 노멀 인코딩 값이 왜곡될 수 있음 → RTF_RGBA16f 등 선형 포맷 권장 [추정]), Unlit Emissive 출력이 톤매핑 없이 그대로 기록되는지, BC5 재압축 품질은 T6에서 검증한다.
- `Draw Material to Render Target`: "지정한 렌더 타깃에 머티리얼을 적용한 쿼드를 렌더한다. 이미 설정돼 있어도 다시 설정하므로 비싸다." [확인: https://dev.epicgames.com/documentation/unreal-engine/BlueprintAPI/Rendering/DrawMaterialtoRenderTarget]
- 자기 자신을 샘플하는 렌더 타깃에는 그릴 수 없다. 두 RT를 번갈아 쓴다 [버전차: 4.26 문서 — https://docs.unrealengine.com/4.26/en-US/RenderingAndGraphics/RenderTargets/BlueprintRenderTargets/Overview].
- 베이크용 Blueprint 예제(Custom Event "Bake") [버전차: 4.27 문서 — https://docs.unrealengine.com/4.27/en-US/RenderingAndGraphics/RenderTargets/BlueprintRenderTargets/HowTo/CreatingTextures].
- 대안: Texture Graph의 `NormalFromHeightMap`으로 에디터에서 생성 [확인: API 존재]. 메시 기반 베이크는 Modeling Mode Bake 툴(`EBakeMapType`에 Height, Normal 등이 있음) [확인: https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/MeshModelingToolsExp/EBakeMapType]. 툴 UI는 [미확인].
- 이 방식은 UV 공간에서 2D로 베이크하므로 **2D 타일 텍스처 베이크용**이다. 3D 위치 기반 노이즈를 메시 표면에 베이크하려면 메시 UV 펼침 + Modeling Mode Bake가 필요하다 [추정].

### G5. UV 없는 정적 배경: World Triplanar

```
[WorldAlignedNormal (HighQuality 변형 권장)]
    TextureObject ◄── [TextureObjectParameter T_Fingerprint_N]
    TextureSize   ◄── [Constant3 / ScalarParameter "FP_WorldSize" (cm, 예: 3~6)]
    WorldPosition ◄── (기본값 AbsoluteWorldPosition; Large World Coordinates 정밀도 고려 시 오프셋 [추정])
         │
         ▼  출력 공간을 5.8 에디터에서 먼저 확정 (T7) — 아래 둘 중 하나만 사용
         │
   ┌─────┴───────────────────────────────────────────────────────────────┐
   ▼ (경우 T) 탄젠트 공간 출력                                            ▼ (경우 W) 월드 공간 출력
 [FlattenNormal]  Flatness = 1 − Strength                        [Lerp]
      │          (평탄 기준 = (0,0,1))                              A = [VertexNormalWS] (또는 기존 월드 표면 노멀)
      ▼                                                             B = WorldAlignedNormal 출력
 [BlendAngleCorrectedNormals] (기본 노멀과 합성, 선택)               Alpha = Strength
      │                                                               │
      ▼                                                             [Normalize]
 Normal  (Tangent Space Normal = ON)                                  ▼
                                                                    Normal  (Tangent Space Normal = OFF)
                                                                    ※ 다른 탄젠트 노멀과 합칠 땐 [TransformVector World→Tangent]로 공간을 맞춘 뒤 합성

[WorldAlignedTexture]  T_Clay_Masks 동일 투영 → Roughness/Cavity
```
- **수정(02-07):** 초판은 출력 공간을 모르는 채 `FlattenNormal`로 바로 연결했다. `FlattenNormal`의 평탄 기준 (0,0,1)은 탄젠트 공간에서만 "평탄"이다. 월드 공간 출력이면 기준을 월드 표면 노멀로 바꿔 Lerp해야 한다. 좌표계 변환은 `TransformVector`(Transform) 노드로 한다 [확인: https://dev.epicgames.com/documentation/en-us/unreal-engine/vector-operation-material-expressions-in-unreal-engine — 리뷰 제시 URL, 내 검색으로는 본문 발췌 미확인].
- 텍스처당 샘플 3회, 노멀+마스크면 6회. 바위나 지면처럼 크고 움직이지 않는 배경 전용.

### G6. 움직이는 스켈레탈/소품: Pre-skinned Local Triplanar

> **수정(02-06):** 초판은 "패턴 고정"과 "노멀 방향"을 한 그래프에 섞어 완성된 캐릭터 노멀 경로처럼 제시했다. 아래처럼 둘로 나눈다. **G6-a는 재현 가능하다. G6-b는 검증된 경로가 없는 실험안**이다. **출시 기본안은 G1(UV 기반 Normal)**이다.

**G6-a. 스칼라·컬러 패턴을 기준 포즈에 고정 (재현 가능)**
```
[Pre-Skinned Local Position] ──► [VertexInterpolator] ──► P_ref (픽셀 단계)
[Pre-Skinned Local Normal]   ──► [VertexInterpolator] ──► N_ref
                                                         │
   P_ref × (1 / FP_LocalSize)  →  UV_X = P_ref.yz , UV_Y = P_ref.xz , UV_Z = P_ref.xy
   W = Pow(Abs(N_ref), BlendSharpness) / Sum(...)        (축 가중치)
   각 축: [TextureSample T_FP_Height 또는 T_Clay_Masks] (스칼라/컬러만)
   S = Σ W_i × sample_i
       │
       ├─► Cavity 어둡게 → BaseColor
       ├─► Roughness 변조
       └─► 지문 존재 마스크(Presence) → G1의 UV 기반 Normal 강도 조절에 사용 (UV가 있을 때)
```
- 스칼라 값은 방향이 없으므로 기준 포즈 좌표로 샘플하기만 하면 스키닝과 상관없이 표면에 붙어 있다 [추정: 원리상. T3에서 확인].
- `VertexInterpolator`는 정점 단계에서 계산한 값을 보간해 **픽셀 단계에서만** 쓰게 한다. WPO 같은 정점 입력으로 되돌릴 수는 없다 [확인: https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FEmitter/VertexInterpolator].

**G6-b. 기준 포즈 Triplanar로 만든 Normal을 스키닝 방향에 맞추기 (실험안, 미검증)**
```
   G6-a의 투영 + 각 축 [TextureSample T_Fingerprint_N] → swizzle로 기준 포즈 공간 노멀 N_refspace 재구성
       │
       ▼
   ??? 기준 포즈 basis → 현재 스키닝 basis 회전 R  ← 머티리얼에서 정점별 bone transform을 직접 얻는 내장 경로 없음
       │
       ▼
   R × N_refspace → Normal
```
- 초판은 `TransformVector Local→Tangent`만 쓰면 되는 것처럼 썼다. 하지만 그 변환은 **현재 프레임의 컴포넌트 로컬 ↔ 탄젠트** 변환일 뿐이고, 뼈별 스키닝 회전은 들어가지 않는다 [추정: Transform 노드 정의상].
- R을 구하는 후보:
  - (1) pre/post 스키닝 위치 차이와 현재 법선으로 근사 행렬을 만드는 포럼 우회법 [확인: https://forums.unrealengine.com/t/is-there-a-way-to-add-local-position-offset-in-material/2652029]
  - (2) 주요 뼈 트랜스폼을 파라미터로 넘기는 방법 [확인: https://forums.unrealengine.com/t/is-there-a-way-to-get-the-transformation-used-to-by-skinned-vertex-in-materials/486654]
  - 다만 N_ref와 현재 노멀 한 쌍만으로는 노멀 축 주위 비틀림(twist)이 정해지지 않는다. 기준 포즈 탄젠트 basis와 현재 basis를 연결하는 **검증된 경로가 필요하다** [추정].
- 결론: G6-b는 T3에서 오차가 "미세 디테일이라 안 보이는 수준"인지 확인하기 전까지 채택하지 않는다. swizzle 원리는 Ben Golus 글 참조 [확인: https://bgolus.medium.com/normal-mapping-for-a-triplanar-shader-10bf39dca05a]. **난이도: G6-a 중간 / G6-b 높음(미해결).**

---

## 4. 성능 / 한계

| 구성 | 텍스처 샘플 | ALU | 평가 |
|---|---|---|---|
| G1 UV Detail Normal (+마스크 1장) | 2~3 | 낮음 | **기본 권장.** 비용 [추정: 가장 낮음] |
| G2 4종 합성 + (A) DDX/DDY | 4 | 중 | 저품질 노멀 |
| G2 4종 합성 + (B) 3위치 평가 | 4 × 3 = 12 [추정] | 중~높음 | 룩 개발용 |
| G2 → (C) 베이크 | 런타임 1(+마스크) / 베이크는 에디터 1회 | 낮음 | **출시 권장.** ※ 초판의 "4 + (3~4)" 합산은 G3-c가 스칼라 H를 받을 수 없으므로 성립하지 않아 삭제(02-02) |
| G3-a DDX/DDY | (H 소스) | 낮음 | 아티팩트, 거리에서 지글거림 |
| G3-b PerturbNormalHQ + 프로시저럴 H | (H 소스 × 3) | H 그래프 × 3 | Noise 기반이면 수백~천 instr 가능 [추정] |
| G5 World Triplanar | 텍스처당 3 | 중 | 정적 배경 전용 |
| G6-a Pre-skinned Triplanar(스칼라 패턴) | 텍스처당 3 + 보간기 | 중 | 캐릭터 마스크/컬러용 |
| G6-b Pre-skinned Triplanar Normal | — | — | 미검증 실험안, 비용 산정하지 않음 |

- 위 비용 판단은 모두 **[추정]**이다. 실제 instruction 수는 머티리얼 에디터 Stats / Platform Stats로, GPU 시간은 `ProfileGPU`, `stat gpu`, Unreal Insights로 측정해야 한다(Agent E 도구 목록 참조).
- **한계 요약:**
  - Normal Map 지문은 그레이징 각도에서 실루엣이나 자기 그림자가 없다 → 필요하면 `BumpOffset`(시차)을 검토. 비용 증가 [추정].
  - 지문 디테일이 화면에서 1픽셀보다 작아지면 TSR/TAA에서 반짝임(specular aliasing)이 생길 수 있다. 거리에 따라 Strength를 페이드(`PixelDepth` 기반)하거나 밉 바이어스를 조정한다 [추정].
  - Triplanar는 투영 경계 블렌딩에서 지문이 겹쳐 보인다(이중 지문). 점토라 어느 정도 허용되지만 클로즈업에선 눈에 띈다 [추정].
  - `BlendAngleCorrectedNormals`는 탄젠트 공간 전용이다. 월드 공간 노멀(PerturbNormal 출력)과 섞으려면 공간을 맞춰야 한다 [확인: Epic 포럼 답변].
  - Substrate 사용 시: Normal 입력 위치가 Slab BSDF로 바뀔 뿐 원리는 같다 [추정]. 5.8 Substrate Toon Shading은 Experimental이라 본 파이프라인의 전제로 삼지 않는다 [확인: 릴리스 노트 발췌].

---

## 5. 기술 검증 테스트 제안

| ID | 목적 | 방법 | 판정 기준 |
|---|---|---|---|
| T1 | Normal vs Height 파생 품질 비교 | 같은 지문 소스로 (a) BC5 Normal (b) NormalFromHeightmap (c) DDX/DDY 수식(G3-a. `PerturbNormalLQ`가 5.8에서 접근 가능하면 그것도) (d) PerturbNormalHQ를 구 4개에 적용. Rect Light 그레이징 조명 + 카메라 근/원거리 | 근거리 디테일, 원거리 지글거림, 밉 전환 경계 |
| T2 | 비용 측정 | 위 4종 + Noise 기반 프로시저럴 지문(G3-b)의 instruction 수(Stats/Platform Stats) 기록. 1080p 전체 화면 커버 상태에서 `ProfileGPU`로 BasePass 시간 비교 | ms 차이 기록. **측정값만 문서화** |
| T3 | 스켈레탈 미끄러짐 | 동물 캐릭터(UV O/X 버전)에 G1과 G6 적용, 걷기/점프 애님. Nanite Skinned ON/OFF 각각 | 지문이 표면에 고정되는지, 관절 늘어남 수용 가능 여부, Nanite에서 PreSkinned 정상 여부(5.8) |
| T4 | 음각/양각 & 채널 규약 | Blender 베이크 노멀을 (a) Flip Green만 (b) R·G 반전 (c) Height×-1 경로로 비교 | 음각이 (b)=(c)로 일치하고 (a)는 다른지 확인 |
| T5 | 타일링 체감 | 3m 바위·바닥에 G1 단일 / G2 4종 / Texture Variation / 존재 마스크 적용, 스크린샷 블라인드 비교 | 반복 패턴 인지 여부 |
| T6 | 베이크 파이프라인 | G4로 2048² 지문 Normal 베이크 → Static Texture 생성 → BC5 압축 후 원본과 비교 | 런타임 생성/변환 비용 없이(텍스처 조회만으로) 같은 룩을 재현할 수 있는지. RT 포맷·감마 영향 |
| T7 | Triplanar 공간 확인 | 5.8에서 `WorldAlignedNormal`/HQ 함수 내부를 열어 출력 공간, 입력 핀 기록 | 문서화(본 문서 [미확인] 해소) |

---

## 6. 검증 실패 / 미확인 항목

- **dev.epicgames.com 직접 접근 실패:** curl로 요청하면 Cloudflare 챌린지 페이지가 반환됐다(`document.json` API도 동일). Epic 문서 내용은 WebSearch 결과의 본문 발췌로만 확인했다. 발췌가 생략된 부분(특히 5.8 릴리스 노트 전체)은 읽지 못했다.
- **UE 소스코드 미확인:** GitHub의 EpicGames/UnrealEngine 저장소는 계정 연동이 필요한 비공개 저장소라 접근하지 않았다. `NormalFromHeightmap`, `WorldAlignedNormal`, `PerturbNormalHQ`의 내부 구현과 핀 이름은 소스로 검증하지 못했다.
- `NormalFromHeightmap` 머티리얼 함수: 공식 Procedurals 문서에 등재된 것을 확인했다(교차검증 후 정정). 5.8 실제 입력/출력 핀 이름과 출력 공간 [미확인].
- `PreparePerturbNormalHQ` → `PerturbNormalHQ` 정확한 핀 연결 방식 [미확인].
- `PerturbNormalLQ`: 공식 문서상 "참고용, Material Function Library 미노출". 5.8에서 노드 검색이나 에셋 경로로 접근할 수 있는지 [미확인].
- G6-b(기준 포즈 Triplanar Normal을 스키닝 방향으로 회전): 검증된 경로 없음 [미확인].
- `research/_refs/B.md` 미수정: 교차검증 지시가 "다른 파일 수정 금지"라서 refs 파일은 고치지 않았다. refs의 "UMaterialExpressionPreSkinnedLocalNormal API" 항목은 **오기**다. 올바른 클래스와 URL은 `UMaterialExpressionPreSkinnedNormal`, https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionPreSkinnedNor- 이다. 교차검증에서 새로 쓴 URL은 7장 표에 적었다.
- `WorldAlignedNormal` 정확한 입력 핀 이름, 출력이 탄젠트/월드 공간인지 [미확인]. `WorldAlignedNormal_HighQuality`가 기본으로 쓰인다는 서술은 커뮤니티 기사 근거.
- Texture Variation 노드: 커뮤니티 근거만 있음. 공식 레퍼런스와 5.8 존재 여부 [미확인].
- Texture Graph 플러그인의 5.8 상태(Experimental/Beta/Production) [미확인].
- Render Target → "Create Static Texture" 메뉴의 5.8 명칭 [미확인].
- `PreSkinnedLocalPosition`이 Morph Target 변형을 포함하는지, 5.8 Nanite Skinned Mesh에서 정상 동작하는지 [미확인].
- Modeling Mode의 UV 생성/Bake 툴 5.8 UI·명칭 [미확인] (`EBakeMapType` API만 확인).
- Normal Map 압축(BC5, TC_Normalmap) 관련 서술은 일반 지식이다. 5.8 문서로 재확인하지 못함 [추정].
- 본 문서의 모든 성능 비교는 실측하지 않은 [추정]이다. `Noise` instruction 수치만 Epic 문서 수치(구버전과 동일, 5.8 셰이더 컴파일러 기준 재측정 아님).

---

## 7. 교차검증 반영 기록

대상: `research/_brief/REVIEW_codex.md` §02_Fingerprint_Surface (2026-11-23). 재확인은 WebSearch 결과 발췌로 했다. dev.epicgames.com 직접 접근(curl)은 여전히 Cloudflare에 막혀 있다.

| ID | 판정 | 재확인 내용 | 반영 내용 |
|---|---|---|---|
| 02-01 | 반영 | API 레퍼런스에서 `UMaterialExpressionPreSkinnedNormal`(헤더 `Materials/MaterialExpressionPreSkinnedNormal.h`) 존재 확인 — https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UMaterialExpressionPreSkinnedNor- . 초판 클래스명 `...PreSkinnedLocalNormal`은 오기 | 요약 6, Q5에 UI명 ↔ C++ 클래스명 대응 표기. 위치 노드 `UMaterialExpressionPreSkinnedPosition`과 구분. refs 오기는 6장에 정정 메모(파일 수정 금지 지시로 refs 미수정) |
| 02-02 | 반영 | 포럼: NormalFromHeightmap은 오프셋 샘플 때문에 Texture Object만 받고 float는 받지 못함 — https://forums.unrealengine.com/t/create-normal-map-from-generated-height-map/138800 . G2 합성 스칼라 H는 G3-c로 보낼 수 없음이 맞음 | G2 출력부를 (A) DDX/DDY / (B) 3위치 평가(샘플 4×3) / (C) 베이크로 분기. 성능표의 "4 + (3~4)" 삭제, 베이크(에디터)와 런타임 샘플 수 분리 |
| 02-03 | 반영 | Bump mapping 문서 재검색: "참고용, Material Function Library 미노출" 고지는 **PerturbNormalLQ**에 붙어 있음 — https://dev.epicgames.com/documentation/en-us/unreal-engine/bump-mapping-without-tangent-space-in-unreal-engine . 초판 1차 검색 요약이 ComputeFilterWidth로 잘못 귀속했음 | ComputeFilterWidth 인용 삭제. G3-b를 좌표 → center/right/down 3위치 Height 평가 → PerturbNormalHQ 3단계로 재작성. Prepare 입력 문서 불일치(2015 포럼)는 [버전차]·핀은 [미확인] 유지 |
| 02-04 | 반영 | 같은 문서: "PerturbNormalLQ는 참고용이며 Library에 노출되지 않음, PerturbNormalHQ를 쓰라" 확인 | "엔진 함수 PerturbNormalLQ를 쓴다" 안내 삭제 → G3-a DDX/DDY 수식 노드 구성을 기본안으로. 5.8 접근 가능 여부 [미확인]. 요약 3, 2.1/2.2 표, T1 수정 |
| 02-05 | 부분 반영 | Procedurals Material Functions 공식 페이지 존재 확인 — https://dev.epicgames.com/documentation/en-us/unreal-engine/procedurals-material-functions-in-unreal-engine . 발췌에서는 Coordinates 입력만 확인, Height Bias 등 나머지 입력은 직접 확인 못함 | "공식 문서 없음" 단정 삭제, 공식 링크 추가. 리뷰가 제시한 입력 목록은 "리뷰 근거, 발췌 미확인"으로 표기, 5.8 핀·출력 공간 [미확인] 유지 |
| 02-06 | 반영 | 포럼(Epic 측 답변 포함): 머티리얼에서 정점별 bone transform을 얻는 간단한 경로가 없어 pre/post 위치 차이·현재 법선으로 행렬을 구성하는 우회법 제시 — https://forums.unrealengine.com/t/is-there-a-way-to-add-local-position-offset-in-material/2652029 ; 주요 뼈 트랜스폼을 파라미터로 넘기는 우회 — https://forums.unrealengine.com/t/is-there-a-way-to-get-the-transformation-used-to-by-skinned-vertex-in-materials/486654 | G6를 G6-a(스칼라/컬러 패턴 고정, 재현 가능)와 G6-b(Normal 방향 회전, 미검증 실험안)로 분리. twist 비결정성 명시. 출시 기본안은 G1(UV Normal)으로 명시(요약 6, Q5) |
| 02-07 | 반영 | WorldAlignedNormal 출력 공간은 여전히 미확정(문서 발췌에 명시 없음). FlattenNormal의 평탄 기준 (0,0,1)은 탄젠트 공간에서만 유효 [추정: 정의상] | G5를 경우 T(탄젠트 출력: FlattenNormal, Tangent Space Normal ON) / 경우 W(월드 출력: VertexNormalWS와 Lerp+Normalize, Tangent Space Normal OFF, 필요 시 TransformVector World→Tangent)로 분기. Q4 문구 수정 |
| 02-08 | 반영 | Nanite Tessellation은 디스플레이스먼트 맵/프로시저럴 머티리얼로 런타임 변형하는 "dynamic programmable displacement" — https://dev.epicgames.com/documentation/unreal-engine/nanite-virtualized-geometry-in-unreal-engine . 따라서 "Displacement로 표현 불가"는 과장 | Q1·요약 2를 "목표 해상도·카메라·밀도 전제에서 Normal 우선이라는 설계 제안"으로 한정. 요약 4·Q3의 "수 배~수십 배" 배율 삭제(T2 A/B 측정 전 미제시). "런타임 0" → "런타임 생성/변환 비용 없음, 텍스처 조회는 남음"(2.2 표, T6) |
| 기타-1 (VertexInterpolator) | 반영 | `FEmitter::VertexInterpolator`: 정점 단계에서 계산·보간한 값을 픽셀 단계에서만 사용 — https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FEmitter/VertexInterpolator ; 포럼: WPO 같은 정점 입력에 직접 연결하면 오류 | G6-a에 "픽셀 단계 전용, WPO로 되돌릴 수 없음" 명시 |
| 기타-2 (BlendAngleCorrectedNormals 근거) | 반영 | 인용 스레드는 일반 사용자 논의. RNM 원리(flat 축을 base normal로 회전하는 변환을 detail에 적용) — https://blog.selfshadow.com/publications/blending-in-detail/ | "Epic 포럼 답변" → "Epic 포럼의 일반 사용자 논의(공식 보증 아님)"으로 정정. RNM 출처 추가, 탄젠트 노멀 두 개를 넣는 용도이고 임의 월드 노멀용이 아님을 명시 |
| 기타-3 (음각 반전 vs 채널 반전) | 반영 | 리뷰도 수학적으로 타당하다고 판단. 혼동 위험 지적만 반영 | 2.3에 "디코딩된(−1~1) 노멀에 ×(−1,−1,1). 0~1로 인코딩된 채널 반전(1−x)과는 다름" 추가 |
| 기타-4 (Render Target 베이크 세부) | 부분 반영 | 공식 API 존재는 기존에 확인함. RT 포맷·감마·출력 공간·5.8 메뉴는 이번에도 실행 검증 못함 | G4에 "실행 미검증 사항(RT 포맷/감마, Emissive 기록, BC5 재압축)" 추가, T6 판정 기준에 반영 |
| 기타-5 (Texture Variation / WorldAlignedNormal_HighQuality 5.8 세부) | 기각(변경 없음) | 리뷰도 확정하지 않았음. 문서는 이미 [미확인]으로 표기함 | 변경 없음 |
| X-02 (음각 Normal 생성 단계, F 문서와의 모순) | 반영 | 높이장 h에서 파생한 탄젠트 노멀 n ∝ (−∂h/∂u, −∂h/∂v, 1). h→−h이면 XY만 부호가 바뀜 → 높이장 파생 노멀에서는 디코딩된 XY 동시 반전 = Height 반전(수식 유도). 높이 미분 → 노멀이라는 원리는 Epic Bump mapping 문서 | 2.3에 "통일 설명" 추가: Height 단계 반전이 기준이고, 높이장 파생 노멀에 한해 XY 동시 반전이 동등하며, 하이폴리 베이크 노멀 등에서는 근사. G만 반전하는 규약 변환과 구분. 요약 8, Q2 표 문구를 같은 기준으로 수정 |
| X-04 (Height→Normal 입력 타입·평가 구조) | 반영 | Procedurals 공식 문서에 NormalFromHeightmap 존재. Texture Object 전용(포럼 설명). Bump 문서: PreparePerturbNormalHQ는 3개 샘플 위치 계산, PerturbNormalHQ는 3위치 스칼라 평가 결과 사용 | 2.2 끝에 "공통 도식" 추가: (1) Texture Object → NormalFromHeightmap / (2a) 스칼라 → DDX/DDY / (2b) 스칼라 → 좌표→3위치→값 3개→PerturbNormalHQ / (3) 베이크. "스칼라 → NormalFromHeightmap" 경로는 삭제 대상으로 명시(03/F 정합 메모). 실제 핀은 [미확인] 유지 |
| X-05 (Pre-skinned Normal API 이름과 공간 보정) | 반영 | `UMaterialExpressionPreSkinnedNormal` 클래스 존재 확인(02-01과 동일). 포럼: 정점별 bone transform을 머티리얼에 넘기는 내장 경로가 없음 | Q5에 문서 간 기준 표기(UI명/C++명) 제안 추가. "고정할 스칼라 패턴"과 "변환할 벡터 방향(Normal·WPO 방향)"을 별도 정의하고 03의 WPO 스칼라 Noise 설계와의 경계 명시. 캐릭터 Normal 기본안 = UV(G1) 재확인. `application_version=5.8` 페이지는 직접 확인 못해 리뷰 근거로 표기 |
| X-06 ("런타임 0"의 의미) | 반영 | Epic Noise 블로그: 룩을 잡은 뒤 텍스처로 베이크하라고 권고(연산을 텍스처 조회로 대체하는 것). 베이크해도 텍스처 샘플·메모리 비용은 남음 | 요약 9에 "비용 표현 규칙" 추가(베이크 = 런타임 생성·변환·변위 평가 연산 제거, 텍스처 조회·메모리·스트리밍은 별도). 2.2 표, G2 비용 분리 문구를 이 표현으로 통일. 지오메트리 베이크(03 영역)도 렌더·스트리밍 비용이 남는다는 점은 03 문서에서 다룰 사항으로 남김 |
