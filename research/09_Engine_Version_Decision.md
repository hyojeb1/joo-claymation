# 09. 엔진 버전 결정 — 설치 현황, 5.7 vs 5.8, 5.9를 기다릴지

> 2026-11-23 / Research Only. 로컬 확인은 읽기만 했고, 아무것도 설치하거나 수정하지 않았다.
> 태그: `[확인: URL]` / `[로컬 확인]` / `[추정]` / `[미확인]`

## 1. 이 PC의 현재 설치 상태 `[로컬 확인]`

| 항목 | 값 | 확인 경로 |
|---|---|---|
| Unreal Engine | **UE 5.7.4** (Launcher 설치, `C:\Program Files\Epic Games\UE_5.7`) | `C:\ProgramData\Epic\UnrealEngineLauncher\LauncherInstalled.dat` |
| 엔진 플러그인 | Quixel Bridge 5.7, Fab Plugin 5.7 | 같은 파일 |
| UE 5.8 / 5.9 | **설치되어 있지 않음** | 같은 파일, `C:\Program Files\Epic Games\` 목록 |
| 소스 빌드 등록 | 없음 (`HKCU\Software\Epic Games\Unreal Engine\Builds` 비어 있음) | 레지스트리 |
| 기존 프로젝트 | `C:\Dev\StepUp_Unreal` — `EngineAssociation: "5.7"` | `.uproject` |
| GPU | NVIDIA GeForce RTX 3070 Ti (드라이버 32.0.16.1088). 그 밖에 Parsec 가상 디스플레이 | `Win32_VideoController` |
| CPU / RAM | AMD Ryzen 7 5800 (8코어) / 64 GB | WMI |
| 디스크 여유 | **C: 51 GB**, Z: 1,087 GB | `Get-PSDrive` |

시사점:
- **C: 여유 공간 51 GB는 UE 5.8을 하나 더 설치하기에 빠듯하다.** 엔진 본체에 DDC(셰이더 캐시)와 프로젝트까지 더하면 부족할 수 있다 `[추정: 정확한 5.8 설치 용량은 확인하지 못함]`.
  - Launcher에서 설치 경로를 Z:로 지정하는 것을 권장한다.
  - Z:가 로컬 SSD인지 HDD인지는 확인하지 않았다 `[미확인]`. HDD라면 셰이더 컴파일과 에셋 로딩이 느리다.
- RTX 3070 Ti는 HW Ray Tracing과 SM6를 지원하는 세대이므로 Lumen, MegaLights, Nanite 대상 하드웨어다 `[추정]`.
  - VRAM이 8 GB이므로 Lumen Medium(Lite)과 텍스처 예산 관리의 이득이 상대적으로 크다 `[추정]`.

## 2. 버전 현황 (2026-11-23 기준)

| 버전 | 상태 | 근거 |
|---|---|---|
| 5.7 | 이전 정식 버전. 이 PC에는 5.7.4가 설치됨 | 로컬 |
| **5.8** | 정식 출시(2026-06-17). 핫픽스는 **5.8.4까지 확인**(2026-10-20 게시). 최종 핫픽스인지는 명시되지 않음 | `[확인: forums 2729274]`, `[확인: forums 2842775 (5.8.4)]`, `[확인: forums 2833315 (5.8.3)]`, `[확인: forums 2746335 (5.8.2)]` |
| **5.9** | **Preview**(2026-11-09, "MegaJam Preview", 현재 Preview 2). 정식 출시는 "next year"(2027)라고만 언급되고 날짜는 없음 | `[확인: forums 2852840]` |
| UE6 | Early Access는 2027년 말 목표, 정식은 그 후 12~18개월. UE5→UE6 전환은 UE4→UE5보다 클 수 있다는 보도 | `[확인(보도): gamespark, pocketgamer, overclock3d]` |

참고:
- 5.8 출시 당시 Epic은 5.8을 "UE6 전에 계획된 마지막 UE5 메이저 릴리스"라고 소개했다 `[확인(보도): gamefromscratch, wccftech]`.
- 이후 5.9 Preview 공지에서는 "agentic 워크플로로 더 많은 UE5 릴리스를 내겠다"고 방향을 바꿨다 `[확인: forums 2852840]`.

## 3. 5.7 → 5.8 차이 (이 프로젝트와 관련된 것 위주)

| 분야 | 5.8 변화 | 클레이 파이프라인 영향 | 근거 |
|---|---|---|---|
| 조명 | **MegaLights Production Ready** | 유적 횃불 등 연출용 다수 광원을 비교적 안심하고 쓸 수 있음 | `[확인: 5.8 RN 발췌, tomlooman]` |
| GI | **Lumen Medium 품질(보도명 Lumen Lite), Beta** — Irradiance Field 기반. Epic은 High 대비 2배 빠르다고 주장 | 8 GB GPU에서 성능 여유 확보 후보. 실측 필요(→07 Phase 4) | `[확인: tomlooman, lumen-performance-guide 발췌]` |
| GI | SSGI Deprecated | 5.7에서 SSGI를 쓰던 경우 영향 | `[확인: tomlooman]` |
| 스킨드 메시 | Skinned Mesh에 `World Position Offset Disable Distance`, `Evaluate World Position Offset`, `Disallow Nanite` 추가 | **클레이 캐릭터의 WPO boiling을 거리별로 끌 수 있음** — 03·06 설계에 직접 쓰임 | `[확인: tomlooman]` |
| 그림자 | VSM: `r.Shadow.Virtual.Nanite.AllowTessellationDirectional/Local`, `r.Shadow.Virtual.DeferredInvalidationBudget` 추가 | WPO/Tessellation과 VSM 비용 제어 수단 증가 | `[확인: tomlooman]` |
| 머티리얼 | Substrate Toon Shading(Experimental), AxF 측정 재질 임포트. 사용하지 않는 기본 텍스처 미로드(`r.Material.StripUnusedDefaultTextures`) | Toon은 PBR 클레이의 주 경로가 아님. 텍스처 메모리에는 이득 | `[확인: 5.8 RN 발췌, tomlooman]` |
| Substrate 기본값 | 5.7에서 Production Ready + 신규 프로젝트 기본 활성. 5.8에서 바뀌었다는 근거 없음 | 5.7과 5.8의 차이는 아님 | `[버전차: 5.7 RN]` |
| 애니메이션 | Skeletal Editor 확장(Face Rigging, **Morph Target 편집**), Direct Mesh Controls(Experimental), Control Rig Physics + Dynamics solver, Sequencer animation mixer(Experimental), Curve Editor·Sequencer 통합 선택/필터 | **Morph Target 편집 강화가 "눌림/찌그러짐" 표현에 도움**. 12fps 스텝 전용 신기능은 확인된 자료에서 찾지 못함 | `[확인: forums 2729274]` |
| 월드 | Mesh Terrains(Experimental), Procedural Vegetation Editor | 자연환경 제작 보조. Experimental이므로 주 경로로는 비권장 | `[확인(보도): cgchannel, pcgamer]` |
| 프로파일링 | Insights 트레이스 Annotation, Hitch snapshot | 07 측정에 도움 | `[확인: tomlooman]` |
| Nanite Tessellation | Production Ready로 바뀌었다는 근거 없음. Landscape displacement 회귀 보고 있음 | 5.8에서도 Experimental로 간주 | `[확인: forums 2739815]` |

**업그레이드 위험 (5.7 프로젝트 → 5.8)** — 사용자 보고이며 공식 Known Issues 목록은 아님:
- 업그레이드 직후 크래시(RHI device removed, 서드파티 플러그인 원인 사례)
- Lumen 장면이 멈추는 현상, "5.7이 더 빠르다"는 보고
- GASP mantle이 업그레이드 프로젝트에서만 오동작
- Replication / Mass Replication 회귀(5.8.1)
- Lumen surface cache atlas oversubscribed

출처: `[확인: forums 2734697, 2732973, 2735602, 2730404, 2743854, 2733810]`. 이 중 상당수가 이후 핫픽스(5.8.2~5.8.4)에서 고쳐졌는지는 `[미확인]`이다.

## 4. 5.9 Preview의 성격

- **Preview는 프로덕션용이 아니다.** 공지 원문: "should be considered as unstable until the final release", "make a copy of your projects for testing these builds, rather than converting your projects" `[확인: forums 2852840]`.
- 약 1주일 개발과 짧은 QA를 거친 특수 Preview다. AI MegaJam(11/12~15)에 맞춰 급하게 만들었다.
- 주요 기능은 **AI·툴링 중심**이다. 렌더링 기능이 아니다.
  - Unreal MCP, Unreal Assistant(Claude Code·Codex 같은 외부 에이전트를 에디터 패널로 연결)
  - Python API 확장(머티리얼, PCG, Niagara 등)
  - Unreal Canvas
  - Web(WebAssembly/WebGPU) 타깃
  - 모두 Experimental이다.
- 렌더링·애니메이션 변경은 "next year의 5.9 정식 출시"를 위해 쌓아 두는 중이라고 한다. 클레이 파이프라인에 의미 있는 렌더링 변화(Substrate·Lumen·Nanite·스텝 애니메이션)는 Preview 공지에서 확인되지 않는다 `[미확인: 5.9 RN 전문 미열람]`.
- Unreal Animation Framework가 크게 확장되었다는 보도가 있다 `[확인(보도): instant-gaming]`. 12Hz 포즈 홀드 설계(→04)에 영향을 줄 수 있지만 세부 내용은 `[미확인]`이다.

## 5. 결론 — 5.9를 기다릴 것인가?

**기다리지 않는 것을 권장한다. 클레이 프로토타입은 UE 5.8.4로 바로 시작하는 것이 합리적이다.**

| 판단 근거 | 내용 |
|---|---|
| 5.9 정식은 일정이 불확실 | "next year"만 언급되고 날짜가 없다. Epic의 통상 주기를 생각하면 2027년 상반기 이후일 가능성이 있다 `[추정]` |
| 5.9의 신기능이 이 과제와 거의 무관 | Preview 기능은 AI·Web 툴링이다. 이번 조사에서 필요로 하는 기능(Step 애니메이션, URO, WPO, Substrate, Lumen, VSM)은 모두 5.8에 있다 |
| 연구 결과는 버전에 덜 의존 | M_Clay_Master는 표준 노드(Material Function, Normal, WPO, MPC/CPD)로 구성되어 있어 5.8→5.9 업그레이드 부담이 작다 `[추정]` |
| 5.8의 실익 | Skinned Mesh WPO Disable Distance, MegaLights PR, Lumen Medium, Morph Target 편집. 5.8은 핫픽스 4회로 안정화가 진행됐다 |
| 위험 | UE6 Early Access(2027년 말)가 다가온다. 5.x 마이너 업그레이드보다 **UE6 전환 정책**이 더 큰 결정 사항이다 |

### 권장 운영안

1. **UE 5.8.4를 Z:(또는 여유 공간이 충분한 SSD)에 Launcher로 설치**해서 5.7과 병행한다. C: 51 GB로는 부족할 수 있다.
2. **기존 `StepUp_Unreal`(5.7)은 그대로 둔다.** 업그레이드 위험 보고가 있으니 필요하면 복사본으로만 테스트한다.
3. 클레이 프로토타입(→07 Phase 0~1)은 **5.8.4 신규 프로젝트**로 시작한다. Phase 0에서 Substrate 기본값과 노드 핀을 확인한다.
4. 5.9 Preview는 **선택 사항**이다. Unreal Assistant/MCP로 Claude Code·Codex와 에디터를 연결하는 실험에만 별도로 설치한다. 프로젝트는 복사본으로만 쓴다.
5. 5.9 정식이 나오면 릴리스 노트에서 Substrate, Lumen Medium, Animation Framework, Nanite Skinned 변경을 확인한 뒤 업그레이드 여부를 결정한다.

### 5.7로 계속 가는 선택지

- 이미 설치되어 있고 Substrate 기본값도 5.7과 같으므로, **룩 개발만 놓고 보면 5.7.4로도 대부분 가능하다** `[추정]`.
- 다만 5.8 전용 이점을 쓸 수 없다. Skinned Mesh WPO Disable Distance, MegaLights PR, Lumen Medium이 여기에 해당한다.
- 또 연구 문서(01~07)가 5.8 기준이므로 일부 항목을 다시 확인해야 한다.
- 디스크 문제로 당장 5.8을 설치할 수 없다면 Phase 1(Clay Sphere Lab)을 5.7로 먼저 시작해도 된다. 이 경우 Phase 2 측정은 5.8에서 하는 것을 권한다.

## 6. 출처

- [UE 5.8 Released (Epic 포럼)](https://forums.unrealengine.com/t/unreal-engine-5-8-released/2729274)
- [5.8.2 Hotfix](https://forums.unrealengine.com/t/5-8-2-hotfix-released/2746335) · [5.8.3 Hotfix](https://forums.unrealengine.com/t/5-8-3-hotfix-released/2833315) · [5.8.4 Hotfix](https://forums.unrealengine.com/t/5-8-4-hotfix-released/2842775)
- [UE 5.8 Release Notes](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes)
- [UE 5.9 MegaJam Preview (Epic 포럼)](https://forums.unrealengine.com/t/unreal-engine-5-9-megajam-preview/2852840) · [UE 5.9 Release Notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)
- [80.lv: UE 5.9 Preview](https://80.lv/articles/unreal-engine-5-9-preview-is-out-it-was-built-with-ai/) · [Instant Gaming: UE 5.9 preview](https://news.instant-gaming.com/en/articles/22952-the-unreal-engine-5-9-preview-is-here)
- [Tom Looman: UE 5.8 Performance Highlights](https://tomlooman.com/unreal-engine-5-8-performance-highlights/)
- [CG Channel: UE 5.8](https://www.cgchannel.com/?p=176531) · [GameFromScratch: UE 5.8 Released](https://gamefromscratch.com/unreal-engine-5-8-released/) · [PC Gamer: UE 5.8](https://pcgamer.com/software/unreal-engine-5-8-launches-with-improved-terrain-and-vegetation-tools-a-lumen-lite-option-for-faster-global-illumination-and-for-the-times-we-now-live-in-an-open-standard-plugin-for-llm-systems/) · [Wccftech: UE 5.8 Lumen Lite](https://wccftech.com/unreal-engine-5-8-lumen-lite-60-fps-switch-2/)
- 업그레이드 이슈: [5.8 full of bugs](https://forums.unrealengine.com/t/unreal-engine-5-8-full-of-bugs/2734697) · [Project upgrade to 5.8](https://forums.unrealengine.com/t/project-upgrade-to-5-8/2732973) · [GASP mantle 5.7→5.8](https://forums.unrealengine.com/t/gasp-mantle-problem-when-upgrading-a-project-from-5-7-to-5-8/2735602) · [5.8 replication changes](https://forums.unrealengine.com/t/5-8-replication-changes-from-5-7-proceed-with-caution/2730404) · [Mass Replication regressions 5.8.1](https://forums.unrealengine.com/t/three-mass-replication-regressions-in-ue-5-8-1/2743854) · [Lumen surface cache atlas 5.8](https://forums.unrealengine.com/t/lumen-surface-cache-atlas-oversubscribed-in-ue-5-8/2733810) · [Nanite displacement 5.8 regression](https://forums.unrealengine.com/t/nanite-displacement-bugged-in-exact-same-landscape-in-ue-5-8-but-not-in-ue-5-7/2739815)
- UE6 일정: [Game*Spark](https://www.gamespark.jp/article/2026/06/18/168136.html) · [PocketGamer.biz](https://www.pocketgamer.biz/epic-games-outlines-its-vision-for-unreal-engine-6/) · [OC3D](https://overclock3d.net/?p=311188)
