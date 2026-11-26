# 00. Executive Summary — UE 5.8 실시간 클레이메이션 렌더링 파이프라인 타당성

> 2026-11-23 / Research Only (코드·프로젝트 생성·설치 없음)
> **조사 방식:** Herdr(`hc`)로 Claude Code 에이전트 6개(A~F)를 병렬로 돌렸다. Codex 에이전트 1개는 독립 교차검증을 맡았다. 각 에이전트는 Codex 지적을 재확인해 자기 문서에 반영하고 "교차검증 반영 기록"을 남겼다. 통합(t2)은 모순을 정리하고 06·07·08을 작성했다.
> **신뢰도 한계:**
> - dev.epicgames.com 본문은 Cloudflare 차단으로 직접 열람하지 못했다. 공식 문서는 **검색 엔진 발췌**로 확인했다.
> - UE 소스코드는 열람하지 못했다.
> - **성능 수치는 하나도 측정하지 않았다.** 모든 비용 서열은 `[추정]`이다.
> - 레퍼런스 영상은 자막 본문을 받지 못했다. 영상 내부의 노드 구성과 값은 `[추정]`이다.

| 문서 | 내용 | 작성 |
|---|---|---|
| 01_Clay_PBR | 점토 광학 특성, SSS 필요성, Substrate/레거시 셰이딩, 마스터 그래프 | Agent A |
| 02_Fingerprint_Surface | 지문 Normal/Height, Bump 재현, Triplanar, 미끄러짐, 타일링 | Agent B |
| 03_Geometry_Deformation | WPO·Morph·굽기·Nanite Tessellation, VSM/Lumen/Collision | Agent C |
| 04_StopMotion_Animation | 12Hz 포즈 홀드, boiling, 60FPS 공존, 모션블러 | Agent D |
| 05_Lighting_Performance | 미니어처 라이팅, LOD, 프로파일링, 텍스처 예산 | Agent E |
| 06_Architecture_Comparison | M_Clay_Master 설계, A/B/C 비교, 모순 정리, Blender 대응 요약 | 통합 |
| 07_UE58_Implementation_Plan | 단계별 검증 계획, 테스트 매트릭스 | 통합 |
| 08_References | 전체 출처 | 통합 |
| `_brief/F_Blender_Mapping.md` | 레퍼런스 영상 분석, Blender→UE 22항목 매핑, Aardman 근거 | Agent F |
| `_brief/REVIEW_codex.md` | 독립 교차검증(문서별 지적 + 문서 간 모순 X-01~07) | Codex |

---

## 1. UE 5.8로 클레이메이션을 구현할 수 있는가?

**가능하다. 엔진 기본 기능만으로도 핵심 룩(지문·광택 변화·손으로 빚은 형태·12Hz 스텝 동작)은 구현할 수 있다.** 다만 이 판단은 문서 조사에 근거한 것이며 실측으로 확인하지 않았다.

- UE 5.8은 정식 출시되었고 5.8.1 핫픽스도 있다 `[확인: forums 2729274, 2738864]`. 5.8.2는 `[미확인]`이다.
- 레퍼런스(SouthernShotty)의 구성 요소는 모두 UE에 대응 기능이 있다(→F §2, →06 §5).
  - Principled 계열 재질, 지문 텍스처, Bump(+Invert)
  - Displace
  - Constant 보간
- 대응 정확도는 기능마다 다르다.
  - 대부분 "근사"다. 수식과 단위가 다르므로 값을 그대로 복사할 수 없다.
  - Constant 보간과 Step은 "동일에 가까움"이다.
- Aardman 방식은 "캐릭터는 on twos(초당 12동작), 카메라는 매 프레임(24)"이다 `[확인: Post Magazine 2024 인터뷰]`. 이 구조는 "렌더 60fps + 캐릭터 포즈 12Hz" 게임 설계와 그대로 맞아떨어진다.
- **PBR을 버릴 필요는 없다.** 점토 인상의 핵심은 세 가지 단서다.
  - Base Color 변동
  - Roughness 변동(손때 광택 / 홈 무광)
  - 미세 노멀
- SSS는 캐릭터에만 선택적으로 쓴다(→01, Codex 01-06·07 반영으로 "작업 가설"로 표기).

## 2. 기존 Unreal 기능만으로 구현 가능한 범위

| 영역 | 기본 기능으로 가능 | 주요 기능 |
|---|---|---|
| 점토 재질 | ✅ | Default Lit(→Substrate 자동 변환), Material Function/Instance, Roughness·Color 변동 |
| 지문·음각 | ✅ | BC5 Detail Normal, `BlendAngleCorrectedNormals`, `PerturbNormalHQ`, `NormalFromHeightmap`, Height×−1 |
| UV 없는 메시 | ✅ | `WorldAlignedTexture`/`WorldAlignedNormal`(정적), 3D 위치 Noise |
| 캐릭터 미끄러짐 방지 | ✅(UV) / △(PreSkinned) | UV 기본. 대안은 PreSkinned 좌표 + `VertexInterpolator`(Morph 포함 여부 `[미확인]`) |
| 손으로 빚은 형태 | ✅ | DCC 스컬프트, Modeling Mode **Displace**(Perlin 레이어), Geometry Script, Nanite 정적 메시 |
| 동적 굴곡·boiling | ✅(제약 있음) | WPO(+`Max World Position Offset Displacement`, `WPO Disable Distance`), MPC, Custom Primitive Data |
| 12Hz 포즈 | ✅(60fps 고정 룩) / △(가변 FPS 동기) | AnimSequence `Interpolation=Step`, URO(`a.URO.ForceAnimRate`, `bInterpolateSkippedFrames`), `SetComponentTickInterval` |
| 컷신 | ✅ | Sequencer Constant 키, Frame Locked, Curve Editor Bake Filter |
| 미니어처 라이팅 | ✅ | Rect Light, `Source Radius`, Contact Shadows, Lumen(Medium=Lite, Beta), MegaLights(5.8 Production Ready), Cinematic DoF, Color Grading |
| 프로파일링 | ✅ | `stat gpu`, `ProfileGPU`, Unreal Insights, RenderDoc, PIX, Shader Complexity |

## 3. 커스텀 HLSL이나 엔진 수정이 필요한 부분

**엔진 수정이 필요한 부분은 찾지 못했다.** 소량의 C++과 선택적 HLSL이 필요한 지점은 다음과 같다.

| 항목 | 필요 수준 | 이유 |
|---|---|---|
| 메시별 12Hz 포즈 홀드(URO 파라미터 오버라이드) | **C++ 소량** (`OnAnimUpdateRateParamsCreated` 바인딩) | CVar는 전역에만 적용된다. 메시별 제어는 C++로 해야 한다 `[확인: Epic 직원 예시 2543609]`. Blueprint 대안(`SetComponentTickInterval`)은 부작용이 검증되지 않았다 |
| 가변 FPS에서도 전역 12Hz와 동기화되는 스케줄러 | C++ 설계·검증 과제 | URO는 프레임 단위로 동작하고, MPC 갱신은 AnimGraph 평가 시점을 제어하지 못한다(Codex 04-01) |
| 전역 StopMotion 시계 → MPC 갱신 | Blueprint로 가능 | — |
| 틸트시프트 블러 | Post Process Material(선택적으로 Custom HLSL) | 전용 내장 기능을 찾지 못했다 `[미확인]` |
| 프로시저럴 지문(동심 곡선) | Custom 노드(선택) | 텍스처 방식을 권장하므로 필수는 아니다 |
| Multifractal 등 Blender 4.1+ 노이즈 타입 | Custom HLSL(선택) | 기본 `Noise` 노드에 대응하는 타입이 없다 |
| Deformer Graph 커스텀 변형 | HLSL 커널(비권장) | 5.8 상태 `[미확인]`, 유지비가 크다 |

## 4. 최소 프로토타입은 무엇부터 만들어야 하는가

→07 Phase 0~1. **비용이 낮고 효과가 큰 순서로 진행한다.**

0. **에디터 사실 확인(반나절~1일):** Substrate 기본값, GBuffer 포맷, 노드 핀 이름, 5.8 신규 속성. 검색 발췌로만 확인한 항목을 이 단계에서 직접 확인한다.
1. **Clay Sphere Lab:** 구 3종 + 고정 미니어처 라이팅 리그(그레이징 키 Rect Light).
2. **M_Clay_Master v0:** Color + Roughness 변동 + 공용 지문(BC5 1장 + 마스크 1장). SSS와 WPO는 넣지 않는다.
3. **Bump 재현 비교:** BC5 / NormalFromHeightmap / PerturbNormalHQ / DDX·DDY, 그리고 음각(Height×−1)을 비교한다.
4. **동물 캐릭터 1종:** 비-Nanite Skeletal, UV 기반 지문. 미끄러지는지 확인한다.
5. **12Hz 룩 확인:** `a.URO.ForceAnimRate 5` + `a.URO.DisableInterpolation 1` + Step 자산(60fps 고정 전용).
6. **boiling v0:** 전역 시계 → MPC → 지문 UV 지터. TSR `Has Pixel Animation` 비교를 포함한다.

## 5. 가장 큰 기술적 위험 5개

| # | 위험 | 내용 | 완화 |
|---|---|---|---|
| R1 | **12Hz 포즈 홀드의 엔진 통합** | 문제 지점이 여러 곳이다. URO가 Step을 재보간하고, 블렌드·IK는 연속값을 낸다. URO는 프레임 기반이라 가변 FPS에서 레이트가 흔들린다. 루트모션·Notify·물리 본 타이밍도 맞춰야 한다. MRQ 렌더에서는 URO가 강제로 off된다는 보고가 있다 | 인플레이스 애님 + 캡슐 연속 이동, 물리 본 최소화. Phase 3에서 스케줄러를 검증하고, 컷신은 별도 경로로 처리한다 (→04, T-STEP) |
| R2 | **WPO 부작용** | WPO는 법선을 갱신하지 않는다. Collision과 Mesh Distance Field(Lumen SW RT)에도 반영되지 않는다. VSM 캐시가 무효화되고, Bounds 컬링 깜빡임이 생길 수 있다. Static 캐시 설정이 WPO에서 효과가 없다는 이슈(UE-219540)도 있다 | 정적 형태는 메시에 굽는다. WPO는 캐릭터의 작은 진폭에만 쓰고, Max WPO Displacement와 Disable Distance를 설정한다 (→03, T-WPO) |
| R3 | **TSR과 스텝/boiling의 상호작용** | 스텝 프레임에 큰 속도 벡터가 생긴다. Pixel boiling도 ghosting/flicker를 낼 수 있다(Codex 04-03). 모션블러를 오브젝트별로 끌 수 있는지는 확보하지 못했다 | Motion Blur 0, `Has Pixel Animation` 테스트, boiling 진폭과 주기 조절 (T-BOIL) |
| R4 | **표면 디테일의 거리 안정성과 스케일 일관성** | 원거리에서 지문 노멀의 specular aliasing이 생긴다. 큰 배경과 캐릭터의 지문 텍셀 밀도가 어긋나고, 타일링 반복이 보인다 | 거리 페이드, 월드 텍셀 밀도 규칙, 존재 마스크와 다중 스케일 (T-DIST) |
| R5 | **5.8 사실관계 불확실성** | 공식 문서를 발췌로만 확인했다. Substrate 기본값/Blendable GBuffer의 SSS 경로, PreSkinned 노드의 Morph 포함·Nanite Skinned 동작, Nanite Tessellation(Experimental로 간주), Lumen Medium 실이득이 미확정이다 | Phase 0 에디터 확인, 의존 기능은 Production Ready 기능으로 한정 |

부차 위험: 지문 텍스처의 상업 라이선스 `[미확인]`, 셰이더 퍼뮤테이션 증가, 베이크 파이프라인 갱신 누락.

## 6. 소규모 개발팀에 가장 적합한 접근법

**C — Hybrid를 기본으로 권장한다. B(Procedural)는 룩 개발과 베이크 소스로, A(Texture)는 배경 경량 마스터로 쓴다.** →06 §3

- **출시 파이프라인으로 B를 단독 채택할 근거는 없었다.**
  - 프로시저럴 Noise는 레벨당 수십~백여 instruction이 든다 `[확인: ENoiseFunction 문서]`.
  - `PerturbNormalHQ`는 Height를 3회 평가한다.
  - WPO는 여러 렌더 패스에서 재평가되고 그림자·GI 불일치를 만든다.
  - Epic도 고비용 Noise는 룩을 잡은 뒤 텍스처로 베이크하라고 권고한다 `[버전차: UE4 블로그]`.
- **A 단독**은 손으로 빚은 실루엣(저주파)이 비어 있다. 이 공백은 메시 굽기로 채울 수 있다.
- **아트 리소스 측면:**
  - 공용 지문 세트(몇 장) + 공용 Material Function + MI 프리셋 + Modeling Mode/Geometry Script 굽기면 기존 블록아웃 메시를 "클레이화"할 수 있다.
  - 캐릭터 UV 작업만큼은 투자할 가치가 가장 확실하다.
- **대상별 기본값:**
  - 캐릭터: 비-Nanite Skeletal + Morph + UV 지문 + 선택적 Wrap SSS
  - 배경: Nanite 굽기 메시 + World Triplanar 베이크 지문 + **WPO 금지**
- 이 권고는 사전 가정이 아니다. 07 Phase 2의 A/B/C 정량 비교에서 확정한다.

## 7. 실제 구현 전에 추가 검증이 필요한 항목

1. 5.8 신규 프로젝트의 Substrate 활성·`Substrate GBuffer Format` 기본값. Blendable에서 Wrap/Profile/per-pixel MFP SSS가 각각 어떻게 동작하는지 (P0-1, T-SSS)
2. 핵심 노드의 실재와 핀/출력 공간: `PerturbNormalHQ` 3위치 평가 구조, `PerturbNormalLQ` 공개 여부, `WorldAlignedNormal` 출력 공간, Texture Variation 노드 (P0-2)
3. `PreSkinnedLocalPosition`의 Morph Target 포함 여부, 5.8 Nanite Skinned 동작 (T-SKEL)
4. URO 강제 방식의 실제 평가 프레임: 가변 FPS, 거리 LOD 상호작용, MRQ, Tick Interval 부작용 (T-STEP)
5. WPO + VSM 캐시 동작(5.8 변경 보고 스레드 미확인), Bounds 깜빡임 (T-WPO)
6. 프로시저럴 vs 베이크, A/B/C의 **실측** GPU 시간·텍스처 메모리 (T-GPU, T-MEM)
7. Pixel/WPO boiling과 TSR (T-BOIL)
8. Lumen High vs Medium의 Lumen 패스 실이득 (Phase 4)
9. 지문 텍스처 소스(cgbookcase 등)의 상업 라이선스
10. 레퍼런스 영상의 실제 노드·값: 자막을 받지 못했으므로 사람이 직접 시청해 기록

---

### 부록: 브리프 3절 질문에 대한 짧은 답 (상세 →06 §5, →F §2)

- **Blender Bump Node → Unreal:**
  - Height × Distance를 HQ(3위치 평가) 또는 DDX/DDY로 Normal로 바꾼다.
  - Strength는 기본 노멀과 `Lerp` 후 `Normalize`로 재현한다.
  - Distance는 단위가 달라 값을 그대로 옮길 수 없고, 시각적으로 다시 맞춘다.
- **Height → Normal:**
  - 텍스처: `NormalFromHeightmap`(TextureObject 입력)
  - 스칼라: `PerturbNormalHQ` / DDX·DDY
  - 출시물: 미리 베이크한 BC5
- **Fingerprint Height 반전(음각):**
  - 원칙은 Height × −1이다.
  - 높이장에서 파생된 Normal이라면 R·G를 동시에 반전해도 같다.
  - G만 반전하는 것은 DirectX/OpenGL 규약 변환이며 음각이 아니다.
- **Displacement Modifier vs WPO:**
  - Modifier는 CPU에서 실제 형상을 바꾼다. 법선이 재계산되고 그림자·충돌·GI에 모두 반영된다.
  - WPO는 GPU 정점 오프셋이다. 법선·Collision·Distance Field에 반영되지 않는다. 래스터 그림자에는 반영되지만 VSM 캐시를 무효화한다.
  - 정적 대응은 Modeling Mode Displace / Geometry Script 굽기다.
- **Constant Interpolation ↔ Unreal:**
  - Sequencer 키 `Constant`, AnimSequence `Interpolation = Step`
  - Blender Stepped F-Modifier ≈ Curve Editor Bake Filter + Constant
  - 런타임에는 URO/Tick 스로틀
  - URO 보간이 켜져 있으면 Step이 무너지므로 주의한다.
