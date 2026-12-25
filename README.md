# PageCraft (페이지공방)

문서·발표 편집기. 결과물은 HTML 한 파일(`PageCraft_v<버전>_Lite.html`, 약 4MB, 오프라인 동작).

**최신: v12.74.0** (발표 숫자 이어 누르면 두 자리 쪽으로 바로 · v12.72.0에서 두 갈래 v12.71.0 합침) — `releases/v12.74.0/`

최신 인계서: `docs/인계서_2026-12-25.md`(두 개였던 v12.71.0은 v12.72.0에서 합침) · 다른 도구에서 쓰는 법: `docs/인계서_v12.69.0.md` 2·3장 · Claude Code 밖 에이전트는 `AGENTS.md`부터

## 폴더
| 경로 | 내용 |
|---|---|
| `releases/v*/` | 배포본 zip. Lite = 완성본 HTML, Source = 이 저장소의 패치·시험 |
| `patch/patch_vXXXXX.py` | 버전마다 하나. 직전 판 HTML → 문자열 교체 → 다음 판 |
| `tests/` | 시험. `run.sh` = 회귀 전부, `t_vXX.js/py` = 버전별, `keytest·keyseq·cssdump` = 옛/새 판 비교, `overlap.js` = 단추 겹침 측정 |
| `tools/` | `unpack.sh`(기준본 풀기) · `new_patch.py`(새 패치·시험 뼈대) · `pack.sh`(릴리스 zip) |
| `docs/CHANGELOG.md` | v12.22 이후 판마다 바뀐 내용 |
| `docs/사용설명서.md` | 쓰는 사람용 설명서(판마다 개정) |
| `docs/다음_할일.md` | 다음 판으로 미룬 일 |
| `examples/v*/` | 써 보기 묶음 zip(완성본 + 빠른 시작 + 설명서 + 엑셀·문서·PPT 예제, 자료는 가상) |

## 빠른 사용
```bash
pip install playwright                      # 브라우저 설치는 불필요 (tests/pcenv.py가 크롬을 찾음)
bash tools/unpack.sh                         # → build/PageCraft_v12.74.0_Lite.html
python3 -I tools/new_patch.py build/PageCraft_v12.74.0_Lite.html 12.75.0 "요약"
python3 -I patch/patch_v12750.py build/PageCraft_v12.74.0_Lite.html build/PageCraft_v12.75.0_Lite.html
bash tests/run.sh build/PageCraft_v12.74.0_Lite.html     # 회귀 전부 (약 10분)
node tests/overlap.js build/PageCraft_v12.74.0_Lite.html # 단추 겹침 측정 (9크기×15상태, 마지막 줄 '문제 합계 0')
bash tools/pack.sh 12.74.0                   # releases/v12.74.0/ zip 2개 (시험 그림·PPT는 자동 제외)
```

## 판 계보 (브랜치)
v12.45.0 `main` → v12.46.0 `claude/keen-shannon-uczmhn` → v12.47.0 `ccr-d0973cf5-o0uei2` → v12.48.0 `ccr-989f8055-6s2ujq`(소스 풀림 `claude/sleepy-gates-8juflm`) → v12.49.0(사용자 업로드본) → v12.50.0 `ccr-033fa78f-2aq5ny` → v12.51.0 `ccr-133d9a21-brujmd` → v12.52.0 `claude/elegant-volta-52swvy` → v12.53.0 `claude/sleepy-knuth-ekas2f` → v12.54.0 `ccr-91c1a0e2-pky81u`(v12.52 위 곁가지 → v12.53 기준으로 다시, 묶음 없음) → v12.55.0 `ccr-0f82da0d-sffa6g` → v12.56.0 `claude/festive-gauss-iokvkf` → v12.57.0 `claude/compassionate-hypatia-ktavht`(보류본 `claude/upbeat-faraday-gca5lg`의 연습 페이지는 버림) → v12.58.0 같은 브랜치 → v12.59.0~v12.62.0 `ccr-6e3027d7-iyrf8w`(사용자 업로드본 v12.62.0 Lite·Source 합침. v12.59~61 `releases/`는 Lite만 — v12.58에서 패치로 다시 만듦, 이어 만든 v12.62가 업로드본과 바이트 동일) → v12.63.0 `claude/nifty-brown-1yfpyb` → v12.64.0 `claude/clever-darwin-xo6x6h` → v12.65.0 `claude/youthful-volta-3a3u25` → v12.66.0 `claude/youthful-volta-3a3u25` → v12.67.0 `claude/brave-turing-4fp5hn` → v12.68.0·v12.69.0 `claude/clever-knuth-z1c5xh` → v12.70.0 `claude/v12700-onboarding` → v12.71.0 `claude/kind-hopper-5ocskw` → v12.72.0(`work/v12.71` 합침)·v12.73.0 `claude/vibrant-edison-d1ik1y` → v12.74.0 `claude/pensive-tesla-ya3jz3`

- 다른 갈래: `claude/zealous-mendel-3moh1n`의 v12.46.0(서명·1024 잘림). 서명 수정은 본류에도 있고,
  상세 설정 잘림 수정은 v12.49.0에서 본류에 반영함(머리줄 단추 여백만 빼냄)
- 본류 밖 같은 번호 판(main에 안 합침, 가져오려면 v12.57 이후 번호로 다시 패치. 아래 v12.53.0은 본류 v12.53.0과 다른 판):
  v12.51.0 `ccr-44790727-4lx6dd`(CSS 우선순위 정리 2) · v12.51.0 `claude/v12-50-lite-editing-features-4gpgy4`(서식 복사·찾아 바꾸기·최근 쓴 색)
  → v12.52.0 `ccr-22b666d2-quqg45`(눈금자·안내선·자동 쪽 번호·개체 이름) → v12.53.0 `ccr-8746e865-3beily`(발표에서 숨기기·레이저 포인터·등장 효과)
