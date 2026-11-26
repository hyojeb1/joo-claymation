# 공통 브리프 — UE 5.8 Claymation Rendering 기술 조사 (Research Only)

## 배경
- 개발 대상: 스타일라이즈드 3D 퍼즐 어드벤처 게임 (동물 캐릭터, 자연환경, 유적, 소품)
- 엔진: Unreal Engine 5.8 / 그래픽 방향: 클레이메이션·수공예 미니어처 (참고: Wallace & Gromit)
- 아트 리소스 부족, 소규모 인력. PBR 기반 스타일라이즈드 렌더링 (PBR을 버린다고 가정하지 말 것)
- 핵심 참고 영상: SouthernShotty — Blender Clay Stop Motion Shader Tutorial https://youtu.be/wTu3Xssw67Q
  (알려진 내용: Principled BSDF 점토 재질, Fingerprint Texture, Roughness Variation, Bump, Inverted Fingerprint Height,
  Procedural Noise, Displacement Modifier, Improved Perlin Noise, Eevee, Constant Keyframe Interpolation, Stop-motion)

## 공통 작업 규칙 (모든 에이전트)
- Research Only. 코드 작성/프로젝트 파일 수정/Unreal 프로젝트 생성/패키지 설치 금지. 하위 에이전트 생성 금지.
- 쓰기 허용 위치: 지정된 자기 출력 파일과 `research/_refs/<자기 문자>.md` 뿐.
- 모든 결과는 한국어. Unreal 노드·API·클래스·함수·CVar 이름은 영어 원문 표기.
- 출처 우선순위: Epic 공식 문서 > UE 5.8 Release Notes > UE 소스코드 > Epic Developer Community > 공식 강연 > 검증 가능한 튜토리얼/커뮤니티.
- 다른 엔진 버전(5.3~5.7 등) 문서를 사용했다면 버전 차이를 명시. UE 5.8 릴리스 노트/문서가 실제로 존재하는지 먼저 확인하라.
- 확인되지 않은 API·노드·기능을 실재하는 것처럼 쓰지 말 것. 각 주장에 상태 태그를 붙여라:
  `[확인: URL]` 직접 확인 / `[버전차: 5.x 문서]` / `[추정]` / `[미확인]`.
- 측정하지 않은 성능 수치는 반드시 `[추정]`으로 표시. 근거 없는 성능 주장 금지.
- "가능 여부"와 "실제 구현 난이도"를 구분해 서술.
- 웹 접근이 실패한 항목은 문서 끝 "검증 실패/미확인 항목" 섹션에 기록.
- 중요한 기술적 주장마다 근거 URL 포함. 사용한 모든 URL을 `research/_refs/<문자>.md`에 `- [제목](URL) — 무엇을 확인했는지 / 접근일 2026-11-23` 형식으로 정리.
- 문서 구성: 요약(5~10줄) → 본문(질문별 답) → Material Graph/노드 구성(텍스트 다이어그램, 노드명 영어) → 성능/한계 → 기술 검증 테스트 제안 → 검증 실패/미확인 항목.
- 완료되면 `hc send t2 "<문자> done: <출력 파일 경로> — 한 줄 요약"` 로 보고. 막히면 같은 방식으로 보고.

## 에이전트별 과제

### A — Clay PBR Material → `research/01_Clay_PBR.md`
연구: Default Lit, Subsurface / Subsurface Profile (및 Substrate 사용 시 대응), Base Color Variation, Roughness Variation, Specular, Micro Surface Detail, Material Functions, Material Instances, Material Layers.
답할 것: 1) 실제 점토의 광학적 특성 2) Plasticine vs 일반 점토 차이 3) 클레이메이션 재질에 SSS가 실제로 필요한가 4) PBR만으로 표현 가능한 수준 5) 실시간 게임에서 가장 효율적인 구성. 구체적 Material Graph 제안 포함.
UE5.8에서 Substrate가 기본인지/레거시 Shading Model과의 관계도 확인.

### B — Fingerprint & Surface Detail → `research/02_Fingerprint_Surface.md`
연구: Fingerprint Normal Map, Height-to-Normal (NormalFromHeightmap, PerturbNormalHQ/LQ, DDX/DDY 기반), Bump Mapping, Detail Normal, BlendAngleCorrectedNormals, TextureCoordinate, Triplanar (WorldAlignedTexture/WorldAlignedNormal 등), Procedural Noise (Noise 노드 함수들), Roughness Mask, Texture Baking (Draw Material to Render Target 등).
답할 것: 1) 지문을 Normal Map으로 처리하는 것이 적절한가 2) Height Map 직접 사용 장점 3) Texture Sample vs Procedural 비용 차이 4) UV 없는 메시에도 지문 적용 가능? 5) 애니메이션 캐릭터에서 텍스처 미끄러짐 방지 (Local/Reference-pose 좌표, PreSkinnedLocalPosition 등) 6) 균일 반복(타일링) 해결.
추가로 Blender 대응: Blender Bump Node를 Unreal에서 재현, Height→Normal 생성, Fingerprint Height 반전(음각) 표현.
실제 Unreal 노드 그래프를 재현할 수 있을 정도로 상세하게.

### C — Geometry Deformation → `research/03_Geometry_Deformation.md`
비교: World Position Offset, Vertex Color Mask, Procedural Noise, Morph Target, Skeletal Mesh Deformation, Modeling Tools, Geometry Script, Virtual Heightfield Mesh, (Nanite Tessellation/Displacement 지원 상태 포함).
답할 것: 1) WPO로 점토 굴곡 만들기 2) 저/중/고주파 Noise의 역할 3) 정점 밀도와 변위 품질 4) Skeletal Mesh에서 변형 좌표계 안정화 5) WPO의 Bounds, Shadow (VSM 캐시 무효화 포함), Collision 문제 6) Nanite·Lumen 호환성 7) 실시간 변형 점토 캐릭터 비용.
추가로 Blender Displacement Modifier vs WPO 차이. UE5.8 실제 지원 여부 확인, 불분명하면 명시.

### D — Stop-motion Rendering & Animation → `research/04_StopMotion_Animation.md`
연구: 12fps 스타일, Stepped/Constant Key Interpolation, Animation Blueprint, Control Rig, Sequencer, Quantized Time, Material Parameter Collection, Per-instance Material Parameters (Custom Primitive Data 등), Morph Target Animation, Frame-by-frame Surface Variation, Motion Blur 제어.
구분해서: 1) 포즈를 일정 프레임 유지 2) 표면이 프레임별로 미세하게 바뀜 ("boiling") 3) 카메라/배경 애니메이션 4) 실제 렌더 FPS.
60FPS 게임에서 12fps 스타일 캐릭터 애니메이션 표현 방안 제안. 단순 Time 노드 양자화의 한계와 실제 적용 가능한 대안 비교 (Skeletal Mesh Update Rate Optimizations, 애님 업데이트 스로틀, AnimBP에서 시간 양자화, Pose Snapshot, Animation Budget Allocator 등 실제 존재 여부 확인). 게임플레이 입력 반응성·물리·루트모션과의 충돌도 다룰 것.
추가로 Blender Constant Interpolation ↔ Unreal 애니메이션 시스템 대응.

### E — Lighting, Art Direction & Performance → `research/05_Lighting_Performance.md`
연구: Rect Light, Soft Shadows (Source Radius/Soft Source Radius), Contact Shadows, Lumen, Ambient Occlusion, Color Grading, Depth of Field (틸트시프트/미니어처 느낌), Miniature Photography, Material Shader Complexity, GPU Profiling, Texture Memory, Procedural Noise Baking.
답할 것: 1) 미니어처 촬영장 조명 재현 2) 지문·요철이 가장 잘 드러나는 라이팅 조건 3) 전체 배경을 클레이로 만들 때 문제 4) 프로시저럴 노이즈 vs 베이크 텍스처 성능 차이 5) 동물 캐릭터 vs 자연환경 LOD 전략 차이 6) GPU 비용 검증용 프로파일링 도구 (stat gpu, ProfileGPU, Unreal Insights, RenderDoc, PIX, Shader Complexity / Quad Overdraw 뷰모드, Nanite 시각화 등).
MegaLights 등 5.5+ 조명 기능의 5.8 상태도 확인.

### F — 레퍼런스 영상 & Blender→Unreal 매핑 → `research/_brief/F_Blender_Mapping.md`
SouthernShotty 영상(https://youtu.be/wTu3Xssw67Q)의 제목·설명란·챕터·자막(가능하면)·관련 자료(Patreon/블로그/Gumroad/커뮤니티 정리글)를 확인하라. 직접 확인한 내용과 제공된 개요로 추정한 내용을 명확히 구분.
영상의 각 Blender 기능(Principled BSDF, Image/Noise Texture, ColorRamp, Bump Node(Strength/Distance/Invert), Displacement Modifier, Improved Perlin Noise(Blender 4.x Noise Texture 변경), Eevee, Constant Interpolation, Stepped 모디파이어 등)을 Unreal 5.8 대응 기능으로 매핑한 표를 작성. 각 대응의 정확도(동일/근사/불가)와 주의사항 기재.
Wallace & Gromit / Aardman 스타일의 시각적 특징(재질, 지문, 조명, 프레임레이트 — 실제로 "on twos" 촬영인지 등)에 대한 신뢰할 만한 출처도 조사.
