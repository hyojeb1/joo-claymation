# F — 레퍼런스 영상 분석 & Blender → Unreal 5.8 매핑

> 작성: Agent F / 조사일 2026-11-23 / Research Only
> 상태 태그: `[확인: URL]` 직접 확인 · `[버전차: 5.x 문서]` · `[추정]` · `[미확인]`
> 보조 표기: `[확인(검색 인덱스): URL]` = Epic 문서 페이지가 Cloudflare 때문에 직접 내려받기가 막혀서, 검색엔진에 색인된 공식 페이지 본문 발췌로 확인한 경우.

---

## 0. 요약

1. 레퍼런스 영상은 **Blender 2.8**용 튜토리얼(2019-10-24 공개, 약 12분 15초)이다. 그래서 브리프 개요에 있는 "Improved Perlin Noise = Blender 4.x Noise Texture 변경"이라는 설명은 **영상과 시기가 맞지 않는다**. 영상 속 "Improved Perlin"은 Displace Modifier가 쓰는 **레거시 Clouds 텍스처의 Noise Basis 옵션**일 가능성이 높다 `[추정]`.
2. 제목·설명란·챕터 9개는 직접 확인했다. 자막(자동 생성 영어)은 트랙이 있는 것까지만 확인했고, 본문은 받지 못했다. 그래서 각 챕터 **안에서 쓰인 노드와 파라미터 값은 미확인**이다.
3. 핵심 매핑의 정확도: Principled BSDF→Default Lit/Substrate Slab은 **근사**, Image Texture→Texture Sample은 **동일**, Noise Texture→`Noise` expression은 **근사**(알고리즘·파라미터 체계가 다름), ColorRamp는 **전용 노드가 없어 근사**, Bump Node→`PerturbNormalHQ`/`NormalFromHeightmap`은 **근사**, Displace Modifier→World Position Offset은 **근사**(정점 밀도, 그림자·충돌 차이), Constant 보간→Sequencer `Constant` 키 / AnimSequence `Interpolation = Step`은 **동일에 가까움**, Stepped F-Modifier는 **근사**다. 비파괴 모디파이어는 없지만 Curve Editor의 Bake 필터로 N프레임 간격 키를 굽고 Constant를 적용하면 샘플·홀드 결과를 얻는다. 단, 이 방식은 원본 커브를 바꾸는 파괴적 작업이다 (교차검증 F-01 반영).
4. Aardman 프레임레이트: **24fps로 촬영하고 캐릭터는 on twos(초당 12동작)로 움직이며, 카메라 무브는 on ones(24)** 라는 것이 Vengeance Most Fowl의 감독급 애니메이터 인터뷰로 확인됐다. 카메라 무브와 겹치는 샷은 "one-and-a-half"라는 보정 기법을 쓴다.
5. 지문은 "실수로 눌린 흔적"이라는 해석(KCL)과 "의도적으로 남기거나 실리콘 몰드에 재현한다"는 보도가 섞여 있다. 게임에서는 **의도적인 아트 디렉션 요소**로 다루는 것이 맞다.
6. UE 5.8이 정식 출시된 사실은 확인했다(t2 공지와 같음). 이 과제와 관련된 5.8 항목은 MegaLights Production Ready와 Substrate Toon Shading(Experimental)이다. Nanite Tessellation이 Production Ready라는 근거는 찾지 못했다.

---

## 1. 레퍼런스 영상 확인 결과

### 1.1 직접 확인한 메타데이터 `[확인: https://www.youtube.com/watch?v=wTu3Xssw67Q]`
(YouTube 시청 페이지 HTML의 `shortDescription`, `chapterRenderer`, `publishDate`, `lengthSeconds`를 직접 파싱함)

| 항목 | 값 |
|---|---|
| 제목 | Blender Clay Stop Motion Shader Tutorial |
| 공개일 | 2019-10-24 |
| 길이 | 735~736초 (약 12분 15초) |
| 조회수 | 552,406 (접근일 기준) |
| 설명란 첫 줄 | "Follow along with me as we make a claymation style clay shader for stop motion style in **Blender 2.8**" |
| 설명란 링크 | Patreon(프로젝트 파일), Skillshare, **DoubleGum의 Clay Doh 셰이더**(blendermarket, 할인코드), **Free Fingerprint Texture: cgbookcase "Fingerprints 01"** |

### 1.2 챕터 (설명란/챕터 데이터에서 직접 확인)

| 시작 | 챕터 | 내용 (검증 수준) |
|---|---|---|
| 0:00 | Introduction | — |
| 0:15 | Modeling the sphere | 테스트용 구체 모델링 `[추정]` |
| 0:52 | Setting up the scene | 조명·카메라 세팅 `[추정]` |
| 3:09 | Texturing the clay | Principled BSDF + 베이스 컬러/러프니스 변화 `[추정]` |
| 5:57 | Adding bump details | Fingerprint Texture → Bump 노드 `[추정]` (설명란의 지문 텍스처 링크가 근거) |
| 6:57 | Applying displacement | **Displace Modifier** + 노이즈 텍스처 `[추정]` |
| 7:49 | Eevee render settings | Eevee의 AO/Soft Shadows 등 `[추정]` |
| 8:42 | Animating the shader | 텍스처 좌표·노이즈 오프셋에 키를 걸고 **Constant 보간**을 쓴 것으로 보임 `[추정]` |
| 10:30 | Stop-motion finishing | 오브젝트 애니메이션 stepped 처리 `[추정]` |

- **자막**: 자동 생성 자막(ASR) 트랙이 있다는 것은 확인했지만 본문 다운로드는 실패했다(PO 토큰 요구 때문에 빈 응답이 옴. 추가로 시도한 다른 방법은 권한 정책에 막힘). 그래서 브리프에 적힌 "Inverted Fingerprint Height", "Roughness Variation", "Improved Perlin Noise" 같은 세부 용어가 영상에 실제로 나오는지는 **[미확인]** 이다. 이 문서는 해당 용어를 **브리프 개요 기반 추정**으로 다룬다.
- **Patreon 프로젝트 파일**: 유료라서 확인하지 않음 `[미확인]`.
- **관련 자료**
  - cgbookcase "Fingerprints 01": 1K/2K/3K 해상도를 고를 수 있는 타일링 텍스처 페이지인 것까지 확인 `[확인: https://www.cgbookcase.com/textures/fingerprints-01]`. 라이선스 문구는 받은 페이지 본문에 없었다 → 라이선스(일반적으로 CC0로 알려짐)는 `[미확인]`. 상업 프로젝트에 쓰기 전에 사이트 라이선스 페이지를 확인해야 한다.
  - Clay Doh (DoubleGum, Superhive/구 Blender Market): "Principled BSDF 기반, UV 언랩 불필요, sticky textures, stop-motion 기능, customizable fingerprints, cracks, stones"를 내세우는 상용 Blender 셰이더 `[확인: https://blendermarket.com/products/claydoh]`. Unreal로 옮길 때 참고할 기능 목록으로 쓸 만하다(특히 "UV 불필요" = triplanar/object-space 투영).
  - 80.lv 기사에 이 영상이 2019년 레퍼런스로 언급된다는 것까지만 검색으로 확인 `[미확인 – 본문 미열람]`.

### 1.3 "Improved Perlin Noise"에 대한 정정
- Blender 4.0 Noise Texture 변경 내용은 **Normalize 옵션과 Lacunarity 입력 추가**다. 노드 설명은 "generates fractal Perlin noise"이고, "Improved Perlin"이라는 명칭은 없다 `[확인: https://wiki.blender.org/release_notes/4.0/shading/]`.
- Blender 4.1에서는 **Musgrave Texture가 확장된 Noise Texture로 통합**되었다(fBM, Multifractal, Hybrid/Ridged Multifractal, Hetero Terrain 타입) `[확인: https://developer.blender.org/docs/release_notes/4.1/nodes_physics/]`, `[확인: https://docs.blender.org/manual/en/latest/render/shader_nodes/textures/noise.html]`.
- "Improved Perlin"은 레거시 텍스처(Clouds 등)의 **Noise Basis** 선택지 중 하나다("Blender Original"과 비슷한 Improved Perlin / Original Perlin) `[확인: https://docs.blender.org/manual/en/4.2/render/materials/legacy_textures/introduction.html]`. Displace Modifier는 이 레거시 텍스처를 입력으로 받는다 `[확인: https://docs.blender.org/manual/en/latest/modeling/modifiers/deform/displace.html]`.
- 결론: 영상(2.8)의 Displacement 챕터에서는 **Displace Modifier + Clouds 텍스처(Noise Basis = Improved Perlin)** 를 썼을 가능성이 높다 `[추정]`. "Blender 4.x Noise Texture 변경"과는 별개의 이야기다. Unreal에는 어느 쪽과도 비트 단위로 같은 노이즈가 없다.

---

## 2. Blender → Unreal 5.8 매핑 표

정확도: **동일**(같은 개념·같은 결과) / **근사**(같은 목적, 다른 수식·파라미터) / **불가**(직접 대응 없음, 우회만 가능)

| # | Blender 기능 | Unreal 5.8 대응 | 정확도 | 주의사항 / 근거 |
|---|---|---|---|---|
| 1 | **Principled BSDF** (Base Color, Roughness, Specular, Subsurface) | Default Lit 머티리얼 출력 핀(BaseColor/Roughness/Specular/Normal) 또는 Substrate `Substrate Slab BSDF` | 근사 | 둘 다 GGX 계열 PBR이지만 Specular/IOR 정의와 SSS 모델이 다르다. Blender 4.0에서 Principled BSDF가 개편(Coat/Sheen 레이어 순서 등)되어 2.8 영상 값을 4.x에 그대로 넣어도 결과가 다르다 `[확인: https://wiki.blender.org/release_notes/4.0/shading/]`. Substrate의 5.8 기본 활성 여부는 Agent A 문서 참조 `[미확인]` |
| 2 | **Image Texture** (지문 텍스처) | `TextureSample` + `TextureCoordinate`(UTiling/VTiling) | 동일 | sRGB/Linear 설정을 맞춰야 한다. 지문을 Height로 쓸 때는 텍스처 Compression을 `Grayscale`/`Masks` 계열로 하고 sRGB를 끈다 `[추정]` |
| 3 | Image Texture를 Box/Object 좌표로 투영 | `WorldAlignedTexture`, `WorldAlignedNormal` (Triplanar) 또는 `LocalPosition`/`PreSkinnedLocalPosition` 기반 직접 투영 | 근사 | Blender Object 좌표 ↔ UE Local Position. 스켈레탈 메시는 `PreSkinnedLocalPosition`을 써야 미끄러지지 않는다(상세는 Agent B/C) `[추정]` |
| 4 | **Noise Texture** (Scale, Detail, Roughness, Lacunarity, Distortion, Normalize, W) | `Noise` material expression (Scale, Quality, Function, Levels, LevelScale, OutputMin/Max, Turbulence, Tiling) | 근사 | Detail≈Levels, Lacunarity≈LevelScale, Normalize≈OutputMin/Max 매핑. Roughness(옥타브 감쇠)·Distortion·4D W 입력은 직접 대응이 없다. W 애니메이션은 Position에 오프셋을 더해서 대체 `[추정]`. 함수별 비용: Gradient-ALU 약 80 instr/level(타일링 약 143), Simplex-Texture 약 77 instr/level + 4 lookup, Fast Gradient 3D Texture 약 16 instr/level + 1 lookup(범프용으로는 부적합, 모바일 불가) `[버전차: 4.26/Python API 문서 – https://docs.unrealengine.com/4.26/en-US/PythonAPI/class/NoiseFunction.html]`. Levels가 여러 개면 OutputMax를 넘는 값이 나온다는 포럼 보고가 있음(5.6) `[미확인 – https://forums.unrealengine.com/t/material-noise-node-produces-values-out-of-range/312994]` |
| 5 | Noise Texture 4.1+ Fractal 타입 (fBM / Ridged Multifractal 등) | `Noise`의 Turbulence 옵션, 또는 Custom HLSL·Material Function으로 직접 구현 | 근사~불가 | Multifractal/Hetero Terrain은 기본 노드로 대응 안 됨 `[추정]` |
| 6 | **Improved Perlin** (레거시 Noise Basis) | `Noise` → Function = Gradient 계열(`Gradient - ALU`, `Gradient - Texture Based`, `Fast Gradient - 3D Texture`) 중 시각 비교로 선택 | 근사 | UE 문서의 "Formerly labeled as Perlin noise" 설명은 **`Gradient - Texture Based`** 항목에 붙은 것으로 보인다(Useful Repeat Size ≤128 설명과 같은 항목). `Gradient - ALU`의 옛 이름이 아니다 `[추정 – Python API NoiseFunction 검색 스니펫, https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/NoiseFunction]`. 어느 쪽이든 이름의 이력이 알고리즘 일치를 보장하지 않으며, Blender Improved Perlin과 구현이 같은지는 `[미확인]` (교차검증 F-05 반영) |
| 7 | **ColorRamp** | `Lerp` + `SmoothStep`/`Saturate` 조합, 또는 `CurveLinearColor` + `CurveAtlasRowParameter` | 근사 | 정지점이 2~3개면 Lerp/SmoothStep 조합이 싸다. 여러 정지점이나 아티스트 편집이 필요하면 Curve Atlas가 낫다(텍스처 샘플 1회) `[추정]`. Constant/Ease 보간 모드는 각각 `Step`/`SmoothStep`으로 흉내 낸다 |
| 8 | **Bump Node – Height 입력** | 텍스처 Height: `NormalFromHeightmap`(MF, Texture2D 오브젝트 입력) / 임의 스칼라 Height: `PreparePerturbNormalHQ` → `PerturbNormalHQ` 또는 `PerturbNormalLQ`(DDX/DDY) | 근사 | `PerturbNormalHQ`는 3개 샘플 위치로 높이를 3번 평가해 ddx/ddy보다 정밀하다. 출력이 **World-space Normal**이므로 머티리얼의 `Tangent Space Normal`을 **꺼야** 한다 `[확인(검색 인덱스): https://dev.epicgames.com/documentation/en-us/unreal-engine/bump-mapping-without-tangent-space-in-unreal-engine]`. `NormalFromHeightmap`은 Texture2D 에셋만 받아서 프로시저럴 높이에는 쓸 수 없다 `[미확인 – 커뮤니티: https://devtalk.blender.org/t/rewriting-node-bump-in-unreal-material-graph/25680]`. `NormalFromHeightmap` 자체는 공식 Procedurals Material Functions 문서에 TextureObject 입력과 함께 수록되어 있다는 리뷰 지적이 있음 `[미확인 – 리뷰 제시 URL, 직접 재확인 못 함: https://dev.epicgames.com/documentation/en-us/unreal-engine/procedurals-material-functions-in-unreal-engine]`. 5.8의 실제 핀 이름은 에디터에서 확인 필요 |
| 9 | Bump **Strength** (0=범프 없음 ~ 1=전체 범프 보간) | 기본 노멀과 범프 노멀 사이 `Lerp`(Alpha=Strength) 후 `Normalize`. Tangent-space 경로라면 `FlattenNormal`(MF) | 근사 | Blender 정의: "no bump ↔ full bump 보간" `[확인: https://docs.blender.org/manual/en/4.2/render/shader_nodes/vector/bump.html]` |
| 10 | Bump **Distance** (Height 배율) | Height에 `Multiply`(스칼라 파라미터)한 뒤 PerturbNormal에 입력. `NormalFromHeightmap`은 자체 `Normal Map Intensity` 입력 사용 | 근사 | Blender Distance는 월드 단위 거리 의미가 있지만 UE 쪽은 단위가 자유로운 배율 → **값을 복사하면 안 되고 눈으로 재조정해야 한다** `[추정]` |
| 11 | Bump **Invert** ("displace into the surface instead of out") | Height에 `Multiply -1`(또는 `OneMinus`) → 음각 지문 | 동일(결과 기준) | `[확인: https://docs.blender.org/manual/en/4.2/render/shader_nodes/vector/bump.html]`. **권장**: Height 단계에서 반전(원본 워크플로). **제한적 대안**: Height에서 만든 tangent-space 노멀이라면, 디코딩한 노멀의 **X·Y를 동시에** 부호 반전하고 Z는 유지하면 높이 기울기가 반전되어 음각과 같은 결과가 된다. 노멀은 높이의 두 방향 미분으로 만들어지므로 수학적으로 성립한다 `[추정 – 원리 도출]`. G 채널만 반전하는 것은 Y축 해석만 바뀌므로 음각이 아니다. 하이폴리 베이크 노멀맵은 높이장과 정확히 대응하지 않을 수 있어서 XY 반전이 "완전한 음각"을 보장하지 않는다 (교차검증 F-06 반영) |
| 12 | Bump **Filter Width** (Blender 4.4+) | `PreparePerturbNormalHQ` 샘플 오프셋 / 텍스처 밉 바이어스 | 근사 | Blender 4.4 이후에 추가된 입력이라 2.8 영상에는 없음 `[확인: https://docs.blender.org/manual/en/4.5/render/shader_nodes/vector/bump.html]` |
| 13 | Bump 노드 체인(지문 + 노이즈 범프 직렬 연결) | ① 스칼라 Height를 합산한 뒤 **경로 S(DDX/DDY, `PerturbNormalLQ`)** 또는 **경로 H(3위치 평가, `PerturbNormalHQ`)** 로 1회 변환 ② 각 레이어를 노멀로 만든 뒤 `BlendAngleCorrectedNormals`로 합성(지문만 경로 T 사용 가능) | 근사 | 합성된(프로시저럴 포함) Height는 **`NormalFromHeightmap`(경로 T)에 넣을 수 없다**: TextureObject 입력 타입이라서(X-04). Height 합산 후 1회 변환이 Blender 직렬 체인과 결과가 비슷하다 `[추정]`. 세 경로 구분은 §4 공통 도식 참조 |
| 14 | **Displace Modifier** (Texture, Direction=Normal, Midlevel, Strength, Vertex Group) | **World Position Offset**: `(Noise − Midlevel) × Strength × VertexNormalWS × VertexColor.R` | 근사 | Blender 정의: Midlevel="no displacement" 기준값, 오프셋 후 Strength를 곱함 `[확인: https://docs.blender.org/manual/en/latest/modeling/modifiers/deform/displace.html]`. 차이점(교차검증 F-02로 정정): ① WPO는 **셰이딩 노멀을 다시 계산하지 않는다**. ② **래스터/VSM 그림자에는 반영된다.** 대신 VSM 캐시 무효화 비용이 생기며, 컴포넌트의 `Shadow Cache Invalidation Behavior`(Auto/Rigid/Static)로 억제할 수 있다 `[확인(검색 인덱스): https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EShadowCacheInvalidationBehavior]`. ③ **Collision과 Mesh Distance Field**에는 자동으로 반영되지 않는다 `[추정 – DF는 공식 근거 미확인]`. ④ **Hardware Ray Tracing**은 기본적으로 WPO를 무시하고, 컴포넌트의 `Evaluate World Position Offset`(Ray Tracing)을 켜야 반영된다(BLAS 재빌드 비용 발생). Lumen HWRT에는 WPO 미지원이라는 제한 항목이 있다 `[확인(검색 인덱스): https://dev.epicgames.com/documentation/en-us/unreal-engine/ray-tracing-performance-guide-in-unreal-engine]`. ⑤ 바운즈는 `Max World Position Offset Displacement`나 Bounds Scale로 직접 맞춰야 한다(Agent C). Vertex Group ↔ Vertex Color 마스크 |
| 15 | Displace Modifier를 **Apply**(정적 굽기) | Modeling Mode의 Displace 계열 툴 또는 Geometry Script로 메시에 굽기 | 근사 | 정적 소품·환경에는 런타임 WPO보다 굽기가 낫다(그림자·콜리전 일치) `[추정]`. 5.8 Modeling Tools의 정확한 툴명·옵션은 `[미확인]` |
| 16 | Displacement (Subdivision과 함께) | Nanite Tessellation / Displacement | 근사 | 5.8 Release Notes에서 Production Ready로 표기된 근거를 찾지 못함. 5.8 Landscape displacement 버그를 보고한 포럼 글이 있음 `[미확인 – https://forums.unrealengine.com/t/nanite-displacement-bugged-in-exact-same-landscape-in-ue-5-8-but-not-in-ue-5-7/2739815]`. 캐릭터(스켈레탈) 적용 여부는 Agent C 참조 |
| 17 | **Eevee** 렌더 설정 (AO, Soft Shadows, Bloom 등) | Deferred 렌더러 + Lumen GI/Reflections(또는 5.8 Lumen Lite) + Light `Source Radius`/`Soft Source Radius` + PostProcessVolume (AO, Bloom, Color Grading) | 근사 | Eevee 2.8은 래스터라이저 + 스크린 스페이스 효과 중심이고, UE는 Lumen 기반이라 같은 빛 세팅에서도 간접광 양이 다르다 `[추정]`. 5.8 신규: MegaLights Production Ready, Lumen Lite `[확인(검색 인덱스): https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes]` |
| 18 | **Constant Keyframe Interpolation** | Sequencer/Curve Editor 키 `Constant` (단축키 5) | 동일 | "다음 키까지 값 유지" `[확인(검색 인덱스): https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-animation-keyframes-in-unreal-engine]`. Toolbar Keyframe Options에서 새 키의 기본 보간을 바꿀 수 있다 |
| 19 | Constant 보간된 **골격 애니메이션** (FBX로 내보낸 경우) | AnimSequence `Interpolation = Step` (`EAnimInterpolationType::Step`) | 동일에 가까움 | `[확인(검색 인덱스): https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EAnimInterpolationType]`. FBX 임포트 시 리샘플링되면 stepped 키가 보간 프레임으로 바뀔 수 있음 `[추정]`. **Update Rate Optimizations가 켜져 있으면 Step이 깨진다**는 포럼 보고 있음 `[미확인 – https://forums.unrealengine.com/t/set-animation-interpolation-type-for-a-stepped-animation-look/156453]` |
| 20 | **Stepped Interpolation F-Modifier** (Step Size, Offset, Start/End Frame) | **Curve Editor → Filter → Bake** (`UCurveEditorBakeFilter`: Bake Interval(프레임, 예: 24fps 기준 2프레임), 범위 지정, Snap Rate 옵션) → 생성된 키를 **Constant**로 변경. 그 밖의 대안: ② AnimSequence Step + 12fps 리샘플 ③ AnimBP에서 시간 양자화 ④ 머티리얼 `floor(Time×12)/12` | 근사 | Blender 정의: "N프레임마다 샘플해 값을 유지, 커브 프레임레이트를 낮추는 효과" `[확인: https://docs.blender.org/manual/en/latest/editors/graph_editor/fcurves/modifiers.html]`. UE Bake 필터: Python API `CurveEditorBakeFilter.bake_interval`(FrameNumber), `bake_interval_in_seconds`는 Display Rate가 없을 때의 대체값 `[확인(검색 인덱스): https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/CurveEditorBakeFilter]`, Curve Editor 가이드의 Filter Tool `[확인(검색 인덱스): https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-curve-editor-in-unreal-engine]`. **차이점**: Blender는 원본 커브 위에 얹는 **비파괴** 모디파이어이고, UE Bake는 키를 다시 쓰는 **파괴적** 작업이다 → 원본 섹션을 복제해 두고, Offset(위상)은 Bake 범위의 시작 프레임으로 맞춘다. 생성 키는 기본 보간이 Constant가 아닐 수 있으니 Bake 후 일괄로 Constant 지정 `[추정]`. Interval 2를 주면 키 사이에 간격이 삽입되어 길이가 늘었다는 포럼 보고가 있음 `[미확인 – https://forums.unrealengine.com/t/curve-editor-filters-bake/2627713]`. 비파괴 Stepped 모디파이어 스택에 해당하는 기능은 `[미확인]`(유사 기능 없음과는 구분). `FMovieSceneTimeWarpVariant` 등 FrameRate 변환 API만으로 시간 양자화가 되는지는 별도 검증 대상 `[미확인]` (교차검증 F-01 반영). 런타임 방식 비교는 Agent D 문서 참조 |
| 21 | Shader 애니메이션 (노이즈/매핑 오프셋에 Constant 키) | `Time` → `Multiply(12)` → `Floor` → `Divide(12)` → 노이즈 Position 오프셋, 또는 MPC(Material Parameter Collection)·Custom Primitive Data로 단계값 주입 | 근사 | Time 양자화는 모든 인스턴스가 같은 박자로 "boiling"한다. 인스턴스별 위상 차이는 `PerInstanceRandom`/CPD로 준다 `[추정]` |
| 22a | Frame Rate 설정 — **시네마틱/오프라인 출력** (씬 12 또는 24fps) | Sequencer `Display Rate`(FPS) 설정, Movie Render Queue `Use Custom Frame Rate`/`Output Frame Rate`, (필요 시) `Lock to Display Rate at Runtime` | 동일에 가까움 | Display Rate는 오프라인 렌더 출력에도 쓰이고, MRQ는 시퀀스와 다른 출력 fps를 지정할 수 있다 `[확인(검색 인덱스): https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-your-display-rate]`, `[확인(검색 인덱스): https://dev.epicgames.com/documentation/en-us/unreal-engine/cinematic-rendering-image-quality-settings-in-unreal-engine]`. 5.7~5.8에서 Sequencer FPS를 30이 아닌 값으로 바꾸면 MRQ가 첫 샷 이후 프레임을 쓰지 않는다는 포럼 보고가 있음(Movie Render Graph로 우회) `[미확인 – https://forums.unrealengine.com/t/movie-render-queue-stops-writing-frames-after-first-shot-when-changing-sequencer-fps-ue-5-7/2677837]` (교차검증 F-07 반영) |
| 22b | Frame Rate 설정 — **실시간 플레이** | 렌더는 60fps를 유지하고, 캐릭터 포즈·표면만 12Hz로 갱신하도록 분리 | 설계 권장 (기능 제약 아님) | UE에서도 렌더 fps 제한(`t.MaxFPS` 등)은 기술적으로 가능하다. 다만 입력 반응성 때문에 이 게임에서는 **권장하지 않는다**. 카메라는 Aardman처럼 매 프레임 움직이게 둔다(§3.1 근거) |

---

## 3. Wallace & Gromit / Aardman 시각적 특징 (출처 기반)

### 3.1 프레임레이트 — "on twos"는 사실이다. 단, 카메라는 on ones
- *Vengeance Most Fowl*(2024)의 Supervising Animator **Will Becher**의 인터뷰 `[확인: https://www.postmagazine.com/Publications/Post-Magazine/2024/November-December-2024/Animation-I-Wallace-Gromit-Vengeance-Most-Fowl-I.aspx]`:
  - "The way Aardman animates on two frames … we're not animating the characters every single frame. We're doing every other frame. That's part of the style of Aardman."
  - "Many of Aardman's projects are effectively 12 different frames per second … but the camera moves are always on 24."
  - 카메라 무브가 있는 샷은 "one-and-a-half"라고 부르는 방식으로 캐릭터 동작을 보정한다. 캐릭터가 카메라 뒤로 매 프레임 처지면서 생기는 stuttering을 막기 위해서다.
  - 같은 기사: 애니메이터 1인당 평균 주 4.2초 분량을 만든다.
- 1998년 CSM 기사도 클레이 인형을 "초당 12번(2프레임마다 1번)" 움직인다고 설명한다 `[미확인 – 검색 스니펫, https://csmonitor.com/1998/0512/051298.home.home.2.html]`.
- **일반화 주의**: 이 인터뷰는 "Aardman의 기본 스타일이 twos"라는 근거이지, "모든 샷의 모든 캐릭터가 예외 없이 초당 12동작"이라는 근거는 아니다. 같은 인터뷰에서도 카메라 무브 샷은 ones/one-and-a-half를 섞는다.
- **게임 적용 시사점**: 캐릭터 포즈는 12Hz로 갱신하고 **카메라와 배경 연출은 매 프레임(60fps) 부드럽게** 두는 것이 Aardman 방식과 같은 구조다. 카메라가 캐릭터를 따라갈 때 생기는 떨림 문제는 Aardman도 겪고 따로 보정하는 문제이고, 게임에서는 카메라가 따라가는 기준점을 stepped 포즈가 아니라 **보간된 캡슐/루트 위치**에 두면 같은 효과를 얻는다 `[추정]`.

### 3.2 재질 — Plasticine (Newplast)
- Aardman 캐릭터는 역사적으로 **Lewis Newplast** 점토로 만들었다는 내용과, 지문을 손작업 느낌을 위해 남긴다는 서술이 있다 `[미확인 – 검색 스니펫만 확인, 본문 접근 실패: https://blog.scienceandmediamuseum.org.uk/surprising-stories-about-aardman-animations/]`.
- Newplast 제조사(Newclay Products)가 2023년 3월에 폐업했고, Aardman은 재료가 바닥나고 있다는 소문을 부인했다 `[확인: https://www.kcl.ac.uk/news/comment-in-the-age-of-ai-wallace-and-gromits-claymation-style-remains-a-festive-favourite]`.
- 비건조성, 유연성과 단단함의 균형, 균열 저항, 뜨거운 조명 아래에서 텍스처 유지 같은 특성 서술은 2차 출처 검색 결과에 기반한다 `[미확인]`.
- *Vengeance Most Fowl*에서는 와이드샷 속도를 높이려고 Gromit 일부를 **실리콘**으로 만들었고, 실리콘 몰드에 지문을 넣어 수제 느낌을 유지했다는 보도가 있다 `[미확인 – 검색 스니펫: https://britishcinematographer.co.uk/?p=118873, inkl 기사 본문 접근 실패]`. 이것은 **"진짜 점토가 아니어도 지문과 표면 결이 점토다움을 만든다"** 는 근거가 되며, 게임에서 PBR + 지문 디테일로 접근하는 방향과 맞는다.

### 3.3 지문 — 우연인가 의도인가
- KCL(Christopher Holliday) 칼럼: "fingerprints **accidentally** pressed into the modelling clay"와 "jerky movements"가 Aardman 방식이 현대 기술과 거리가 멀다는 점을 강조하고, 손작업 미학은 사업 전략이기도 하다고 서술 `[확인: https://www.kcl.ac.uk/news/comment-in-the-age-of-ai-wallace-and-gromits-claymation-style-remains-a-festive-favourite]`.
- 반대로 박물관 블로그는 "의도적으로 남긴다", inkl 기사는 "실리콘 몰드에 지문을 추가한다"고 쓴다 `[미확인 – 스니펫]`.
- **해석**: 촬영 현장에서는 지문이 우연히 생기는 동시에 일부는 용인·재현된다. 게임에서는 **밀도와 위치를 통제하는 아트 디렉션 파라미터**로 다루는 것이 맞다(전체에 균일하게 뿌리면 오히려 인공적으로 보인다) `[추정]`.

### 3.4 조명
- 이번 조사에서 Aardman 조명에 대한 1차 출처 본문(ASC, British Cinematographer, fxguide)은 받지 못했다 → `[미확인]`. 미니어처 세트 조명은 Agent E 문서 참조.

---

## 4. Material Graph / 노드 구성 (영상 구조를 UE로 옮긴 텍스트 다이어그램)

영상의 챕터 순서(Texturing → Bump → Displacement → Animating → Stop-motion)를 UE 5.8 Default Lit 머티리얼로 옮긴 **개념 그래프**다. 노드명은 UE 원문. 실제 값과 비용은 검증 테스트가 필요하다.

```
[Texturing the clay]  (Principled BSDF 대응)
  VectorParameter "ClayColor" ─┐
  Noise(Position=LocalPosition*S1, Function=Gradient-ALU, Levels=2) ─► Lerp(ClayColor, ClayColor*0.85) ─► BaseColor
  ScalarParameter "RoughBase"(≈0.6~0.8 [추정]) ─► Add( Noise*RoughVar ) ─► Saturate ─► Roughness
  ScalarParameter "Specular"(0.5 기본) ─► Specular

[Adding bump details]  (Bump Node 대응, Tangent Space Normal = false)
  ── Height 함수 HeightFn(P) 정의 (지문 샘플 경로 두 가지 중 택1) ──
    경로 A (UV):        TextureCoordinate*Tiling ─► TextureSample(T_Fingerprint) .R
    경로 B (Triplanar): TextureObject(T_Fingerprint) ─► WorldAlignedTexture(TextureSize, WorldPosition=P) .XYZ Texture ─► ComponentMask(R)
                        (WorldAlignedTexture는 UV 생성 노드가 아니라 투영·샘플·블렌드된 색을 출력하는 함수)
      ─► Multiply(-1)                       ← Bump "Invert" (음각 지문)
      ─► Multiply(ScalarParameter "BumpDistance")   ← Bump "Distance"
    + Noise(P*S2, Levels=3) ─► Multiply("NoiseBumpAmt")
      = HeightFn(P)

  ── HQ 경로: 같은 Height 함수를 3개 위치에서 평가 ──
    PreparePerturbNormalHQ ─► 샘플 위치 3개 (center / right / down)
    HeightFn(center) ─┐
    HeightFn(right)  ─┼─► PerturbNormalHQ (center/right/down 대응 입력) ─► WorldNormal_bumped
    HeightFn(down)   ─┘
    ※ 지문 샘플 + Noise 그래프를 위치별로 3번 복제(또는 MF로 묶어 3회 호출)해야 한다.
      함수가 상위 그래프를 자동으로 복제한다는 근거는 없음. 경로 B는 각 위치가 WorldAlignedTexture의 WorldPosition에도
      반영되는지 확인 필요. 5.8 함수 자산의 실제 핀 이름은 [미확인] → 에디터에서 검증.
  ── LQ 대안: 단일 HeightFn(P) ─► PerturbNormalLQ (DDX/DDY 기반, 1회 평가) ──

  Lerp(VertexNormalWS, WorldNormal_bumped, ScalarParameter "BumpStrength") ─► Normalize ─► Normal
      ← Bump "Strength"
  (대안: 텍스처 Height만 쓴다면 NormalFromHeightmap(T_Fingerprint) → Tangent-space 경로)

── Height→Normal 공통 도식 (교차검증 X-04: 02/03/F 문서 통일용) ──
  경로 T (TextureObject 기반)
    입력: TextureObject(높이 텍스처) + UV + 강도      ※ 스칼라/Noise/합성 Height는 입력 불가(타입 불일치)
    NormalFromHeightmap ─► Tangent-space Normal ─► (Tangent Space Normal = true)
    비용: 함수 내부 텍스처 샘플 여러 회 [추정]. 핀 이름(Height Bias/Intensity 등)은 5.8에서 [미확인]
  경로 S (스칼라 DDX/DDY 기반)
    입력: 임의 스칼라 HeightFn(P) 1회 평가 결과
    PerturbNormalLQ ─► World-space Normal ─► (Tangent Space Normal = false)
    특성: 1회 평가, 2x2 픽셀 쿼드 단위 미분이라 품질 낮음·블록 아티팩트 가능 [추정]
  경로 H (세 위치 Height 평가 기반)
    PreparePerturbNormalHQ ─► 샘플 "위치" 3개 (center/right/down)
    각 위치에서 HeightFn을 평가한 "스칼라 값" 3개 ─► PerturbNormalHQ ─► World-space Normal ─► (Tangent Space Normal = false)
    ※ Prepare의 출력 = 위치, PerturbNormalHQ의 입력 = 높이 값. 둘을 섞지 말 것.
      공식 문서 설명도 이 둘이 모호하게 적혀 있고, 5.8 실제 핀 이름은 [미확인] → 에디터에서 검증
  삭제한 경로: "합성/Noise Height → NormalFromHeightmap", "단일 Height H → PreparePerturbNormalHQ(H)"

[Applying displacement]  (Displace Modifier 대응)
  Noise(LocalPosition or PreSkinnedLocalPosition * S3, Levels=1~2)
      ─► Subtract(ScalarParameter "Midlevel"=0.5)
      ─► Multiply(ScalarParameter "DispStrength")
      ─► Multiply(VertexNormalWS) ─► Multiply(VertexColor.R  ← Vertex Group 대응)
      ─► World Position Offset

[Animating the shader / Stop-motion]  (Constant 보간 대응)
  Time ─► Multiply(12) ─► Floor ─► Divide(12) = SteppedTime
  SteppedTime ─► Multiply(큰 상수) ─► Frac/Noise 시드 ─► 위 S1/S2/S3 Position에 Add  (프레임별 boiling)
  (인스턴스 위상차: PerInstanceRandom 또는 CustomPrimitiveData를 SteppedTime에 Add)
  캐릭터 포즈: AnimSequence Interpolation=Step 또는 AnimBP 시간 양자화 (Agent D)
```

---

## 5. 성능 / 한계

### 5.0 WPO 반영 여부 통합표 (교차검증 X-01: 03/05 문서와 통일용)

| 대상 | WPO 반영 | 비용·주의 | 근거 상태 |
|---|---|---|---|
| 셰이딩 노멀 | 자동 재계산 안 됨 | 변위 형태에 맞는 노멀은 머티리얼에서 따로 만들어야 함 | `[추정]` (일반적 동작) |
| 래스터 그림자 / VSM | **반영됨** | VSM 캐시 무효화(페이지 재렌더) 비용. 컴포넌트 `Shadow Cache Invalidation Behavior`(Auto 기본 / Rigid / Static)로 억제 가능하지만 억제하면 그림자가 틀릴 수 있음. 5.7~5.8에서 억제 설정이 효과 없거나 캐시 시각화가 맞지 않는다는 포럼 보고 있음 | `[확인(검색 인덱스): https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/EShadowCacheInvalidationBehavior]`, 포럼 보고는 `[미확인]` |
| Mesh Distance Field (Lumen SW, DF 그림자/AO) | 자동 반영 안 됨으로 판단 | DF는 빌드 시점의 정적 메시 기준 | `[추정 – 공식 근거 미확인]` |
| Hardware Ray Tracing | 기본 미반영 | `Evaluate World Position Offset`(Ray Tracing)로 opt-in, BLAS 재빌드 비용 발생. Lumen HWRT에는 WPO 미지원 제한 있음 | `[확인(검색 인덱스): https://dev.epicgames.com/documentation/en-us/unreal-engine/ray-tracing-performance-guide-in-unreal-engine]` |
| Collision | 반영 안 됨 | 게임플레이 충돌은 원본 메시 기준 | `[추정]` (WPO는 GPU 정점 단계 연산이라는 일반 원리) |
| Bounds / Culling | 자동 확장 안 됨 | `Max World Position Offset Displacement`, Bounds Scale로 수동 확보 | `[추정]`, 상세는 Agent C |

- **Noise 비용**: 위 그래프는 Noise를 3회(Base/Bump/WPO) 호출한다. Gradient-ALU 기준 레벨당 약 80 instruction(문서 수치, 4.26 기준)이므로 Levels 합계가 6이면 노이즈만 약 480 instr 수준이 된다 `[추정 – 문서 수치를 단순 합산, 5.8 실측 아님]`. 정적 오브젝트는 베이크 텍스처로 바꾸는 것이 기본 전략이다(Agent E).
- **PerturbNormalHQ**: 위 그래프처럼 Height 함수를 3개 위치에서 실제로 평가하도록 구성하면, **그 Height 부분(지문 샘플 + Noise)의 비용만** 약 3배가 된다. BaseColor/Roughness/WPO 쪽 비용은 늘지 않는다 `[추정 – 문서의 "3 sample positions" 설명에서 유도]`. 단일 Height를 쓰는 LQ(DDX/DDY) 경로는 1회 평가다.
- **WPO**: Displace Modifier와 달리 노멀이 다시 계산되지 않아 변위된 형태의 음영이 틀린다. 래스터/VSM 그림자에는 반영되지만 VSM 캐시 무효화 비용이 생긴다. Collision/Distance Field에는 자동 반영되지 않고, HW Ray Tracing은 별도 옵션이 필요하다(§2 #14, Agent C).
- **수치 재현 불가**: Blender 노이즈와 UE 노이즈는 알고리즘이 달라서 패턴을 1:1로 맞출 수 없다. 2.8 영상의 파라미터 값(Scale 등)도 단위계가 달라 복사할 수 없다. **룩 매칭은 시각 비교로 해야 한다.**
- **Principled BSDF 버전 차**: 영상(2.8)의 Principled 값은 Blender 4.x에서도 결과가 달라진다. 레퍼런스 렌더를 다시 뽑을 때는 Blender 버전을 고정해야 한다.

## 6. 기술 검증 테스트 제안

1. **룩 매칭 A/B**: Blender 2.8(또는 4.x, 버전 고정)에서 영상 구성을 재현한 구체 렌더와 UE 5.8 구체를 같은 카메라·같은 3점 조명으로 나란히 비교. 판정 기준: 지문 가시성, 하이라이트 폭, 노이즈 스케일.
2. **Bump 방식 비교**: 같은 지문 텍스처로 ① Normal Map 베이크 ② `NormalFromHeightmap` ③ `PerturbNormalHQ` ④ `PerturbNormalLQ`를 만들고, 근거리/원거리 품질과 `ProfileGPU` BasePass 비용 비교.
3. **Invert 검증**: Height×(-1) vs 노멀맵 G 반전을 사광(grazing light, 측면 조명) 아래에서 비교해 음각이 올바르게 보이는지 확인.
4. **Step 보간 회귀 테스트**: 12fps stepped FBX를 임포트하고 AnimSequence `Interpolation=Step` 적용 → Update Rate Optimizations On/Off, 거리별 LOD에서 보간 프레임이 다시 생기는지 확인(포럼 보고 검증).
5. **Aardman식 카메라 테스트**: 캐릭터 12Hz stepped + 카메라 60fps follow. 카메라가 따라가는 기준을 ① 메시 루트 ② 캡슐 컴포넌트로 바꿔가며 떨림 비교.
6. **Noise 함수 비교**: Gradient-ALU / Simplex / Fast Gradient 3D Texture를 Levels 1~4로 바꿔가며 범프 품질과 Shader Complexity 비교(Fast Gradient의 "bad for bumps" 확인).

## 7. 검증 실패 / 미확인 항목

- **YouTube 자막 본문**: ASR 트랙은 있지만 다운로드 실패(빈 응답, PO 토큰 요구). 대체 경로는 권한 정책에 막힘 → 챕터 내부 노드 구성과 값은 전부 `[추정]`. 사람이 영상을 직접 보고 챕터별 노드·값을 기록해 보완해야 한다.
- **SouthernShotty Patreon 프로젝트 파일**: 유료라서 미확인.
- **cgbookcase Fingerprints 01 라이선스**: 페이지 본문에서 라이선스 문구를 확인하지 못함.
- **Epic 공식 문서(dev.epicgames.com)**: curl로 직접 받으면 Cloudflare 챌린지 페이지가 반환됨. UE 5.8 Release Notes, Bump Mapping without Tangent Space, Keyframe 문서, EAnimInterpolationType은 **검색엔진에 색인된 공식 페이지 본문 발췌로만** 확인함.
- **UMaterialExpressionNoise 5.8 속성 목록**(Turbulence 등): 5.8 API 페이지를 직접 열람하지 못함 → `[추정]`.
- **Substrate 5.8 기본 활성 여부**: 미확인(Agent A 담당).
- **Nanite Tessellation 5.8 성숙도**: 공식 표기를 찾지 못함, 포럼 버그 보고만 있음.
- **Sequencer Curve Editor**: Bake 필터의 존재는 확인했다(F-01). 비파괴 Stepped 모디파이어에 해당하는 기능의 존재 여부와, Bake Interval 동작(간격 삽입 보고)은 미확인.
- **PerturbNormalHQ / PreparePerturbNormalHQ의 5.8 핀 이름**, `NormalFromHeightmap` 공식 문서 직접 열람: 미확인(F-03, 리뷰 부가 지적).
- **WPO와 Mesh Distance Field의 관계**: 공식 근거 미확인(F-02).
- **5.8 Modeling Mode Displace 툴 이름·옵션**: 미확인.
- **Aardman 조명 관련 1차 출처**(ASC, British Cinematographer, fxguide 본문): 접근 실패(빈 페이지 또는 스니펫만 확인).
- **Science and Media Museum 블로그, inkl 기사 본문**: 접근 실패, 검색 스니펫만 확인.

---

## 8. 교차검증 반영 기록

Codex 독립 리뷰(`research/_brief/REVIEW_codex.md`의 `## F_Blender_Mapping`)를 2026-11-23에 웹으로 다시 확인한 결과. Epic 문서는 직접 다운로드가 Cloudflare에 막혀 검색 인덱스 발췌로 재확인했다.

| ID | 판정 | 재확인 내용 | 반영 내용 |
|---|---|---|---|
| F-01 | 반영 | `CurveEditorBakeFilter`에 `bake_interval`(FrameNumber), 초 단위 대체값, Snap Rate 옵션이 있음. Curve Editor 가이드에 Filter Tool(Bake/Simplify) 있음. Interval 동작 이상을 보고한 포럼 글도 있음 | 요약 3번과 표 #20의 정확도를 "불가→근사"로 변경. Bake→Constant 절차, 파괴적/비파괴 차이, 위상(Offset)·범위 처리, TimeWarp API 미검증을 명시. §7 갱신 |
| F-02 | 반영 | `EShadowCacheInvalidationBehavior` 공식 API: Auto 모드가 WPO 기반으로 VSM 캐시를 무효화함(Rigid/Static으로 억제 가능) → WPO는 래스터/VSM 그림자에 반영됨. Ray Tracing Performance Guide: HWRT는 기본적으로 WPO를 무시하고 `Evaluate World Position Offset`으로 opt-in, Lumen HWRT는 WPO 미지원 | 표 #14를 그림자(반영+캐시 비용) / Collision·DF(자동 미반영, DF는 추정) / HWRT(별도 옵션) / 바운즈로 분리. §5 갱신 |
| F-03 | 반영 | 공식 문서: PreparePerturbNormalHQ가 3개 샘플 위치를 계산하고, PerturbNormalHQ는 위치별 스칼라 높이(예: "bump one pixel right")를 받음(ko/ja 문서 스니펫). 상위 그래프를 자동 복제한다는 근거 없음. 5.8 핀 이름은 미확인 | §4 그래프를 "HeightFn을 center/right/down 3위치에서 평가 → PerturbNormalHQ"로 재작성. LQ(DDX/DDY) 단일 경로는 별도 대안으로 분리. §5의 3배 비용을 Height 부분에 한정 |
| F-04 | 반영 | 공식 Texturing Material Functions: WorldAlignedTexture는 TextureObject 입력(TextureSize, WorldPosition, ProjectionTransitionContrast)을 받아 XY/Z/XYZ Texture **색**을 출력 | §4에서 UV 경로(TextureSample)와 Triplanar 경로(TextureObject→WorldAlignedTexture→ComponentMask)를 분리. HQ에서 위치 반영 확인 필요를 명시 |
| F-05 | 반영 | Python API NoiseFunction 스니펫: "Formerly labeled as Perlin noise"는 Repeat Size ≤128 설명과 같은 항목, 즉 Texture Based Gradient에 붙은 것으로 보임. ALU 쪽에는 "formerly mis-labeled as Gradient noise" 문구가 있음(Value ALU로 추정). 항목 경계가 스니펫으로만 보여서 일부는 추정 | 표 #6을 수정해 옛 라벨을 `Gradient - Texture Based`에 귀속([추정] 태그). 구현 일치는 미확인으로 두고 Gradient 계열 시각 비교를 권장 |
| F-06 | 부분 | 높이의 두 방향 미분으로 노멀을 만드는 원리(공식 Bump 문서)상 tangent 노멀의 XY 동시 반전 = 기울기 반전이 성립. 다만 하이폴리 베이크 노멀맵에는 높이장과 맞지 않는 성분이 있어 완전한 음각은 보장되지 않음 | 표 #11: Height 반전을 권장 경로로 유지하고, 디코딩한 노멀의 XY 동시 반전을 제한적 대안으로 추가. G 단독 반전은 음각이 아니라는 설명 유지 |
| F-07 | 반영 | Sequencer Display Rate는 오프라인 렌더 출력에도 쓰이고, MRQ `Use Custom Frame Rate`/`Output Frame Rate`가 있음. 5.7~5.8 MRQ 비30fps 버그 포럼 보고(미확인) | 표 #22를 22a(시네마틱 출력: 동일에 가까움)와 22b(실시간: 설계 권장)로 분리 |
| 부가: Aardman 일반화 | 반영 | Post Magazine 인터뷰 재확인: twos가 기본 스타일이지만 카메라 무브 샷은 ones/one-and-a-half 사용 | §3.1에 "모든 샷의 모든 캐릭터가 12동작이라는 근거는 아님" 주의 추가. 캡슐 추적 카메라 제안은 기존대로 [추정] 유지 |
| 부가: NormalFromHeightmap | 부분 | 리뷰가 공식 Procedurals 문서 수록을 제시했으나 이번에 직접 재확인하지 못함 | 표 #8에 공식 문서 URL을 [미확인 – 리뷰 제시]로 추가하고 "공식 근거 없음" 뉘앙스를 해소. 5.8 핀 이름은 에디터 검증 대상 |
| 부가: Improved Perlin 시대 구분 | 기각(수정 불요) | 리뷰도 F의 시대 구분(2.8 레거시 Noise Basis vs 4.0/4.1 변경)이 타당하다고 판정 | 변경 없음. 영상에서 실제 Clouds/Improved Perlin을 선택했는지는 계속 [추정] |
| X-01 | 반영 | F-02 재확인 결과와 같음: `EShadowCacheInvalidationBehavior`(Auto=WPO 기반 무효화)로 WPO가 VSM에 반영됨을 확인. 공식 VSM 페이지 본문 자체는 직접 열람하지 못함. HWRT opt-in은 Ray Tracing Performance Guide로 확인. DF는 공식 근거 없음 | §5.0에 셰이딩 노멀 / 래스터·VSM / DF / HWRT / Collision / Bounds 별 WPO 반영 통합표 추가(03·05 문서와 통일할 기준표). 표 #14는 F-02 반영분 유지 |
| X-02 | 반영 | F-06과 같은 원리 재확인(높이의 두 방향 미분 → 노멀). 02 문서의 "tangent 노멀 XY 반전 가능"과 같은 결론 | 표 #11은 F-06 반영으로 이미 "Height 반전 권장 + 높이장 유래 노멀의 디코딩 XY 동시 반전은 제한적 대안 + G 단독 반전은 규약 변환일 뿐 음각 아님"으로 통일됨. "반드시 Height 단계" 단정 제거 확인 |
| X-04 | 반영 | 포럼·devtalk 재확인: `NormalFromHeightmap`은 Texture2D/TextureObject를 받아 내부에서 직접 샘플하며 임의 스칼라는 받지 않음. 공식 Procedurals 문서 본문은 직접 열람 못 함. PreparePerturbNormalHQ=위치 3개, PerturbNormalHQ=위치별 스칼라 높이(공식 ko/ja 문서 스니펫 "bump one pixel right") | §4에 경로 T(TextureObject) / S(스칼라 DDX/DDY) / H(세 위치 평가) 공통 도식 추가. 타입이 맞지 않는 경로(합성 Height→NormalFromHeightmap, 단일 H→Prepare)를 삭제 목록으로 명시. 표 #13을 경로 S/H 기준으로 재작성. 핀 이름은 [미확인] 유지 |
| X-07 | 반영 | F-01과 같음(Bake 필터 API 재확인) | 표 #20을 "근사: Curve Editor Bake + Constant"로 변경 완료. 비파괴 Stepped 모디파이어 스택의 직접 동등성은 [미확인]으로 분리. 04 문서도 같은 Bake+Constant 항목을 추가해야 함(04 담당 인계 사항, F는 수정하지 않음) |
