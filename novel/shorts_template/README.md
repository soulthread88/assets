# EPIC FURY 쇼츠 영상 템플릿

EP01 최종 쇼츠(`videos/novel/ep01/platform_*/epic_fury_ep01_shorts_*.mp4`)와 같은 모양으로, 다른 회차의 쇼츠를 명령 한 줄로 만든다.
한 영상을 YouTube Shorts·Instagram Reels·TikTok에 함께 쓴다.

## 회차마다 준비할 것 (EP01과 같은 이름·구조)

| 무엇 | 위치 |
|---|---|
| 쇼츠 원고 HTML (언어별) | `htmls/novels/novel_{kr,en,jp}_shorts_epNN.html` — `novel_*_shorts_ep01.html`처럼 장면마다 `<main class="sh-stage">`(소설 장면은 `sh-stage sh-novel`), 장소 `.sh-scene-tag`, 소제목 `.sh-heading`, 본문 `.sh-text p`, 배경 `<video><source src="…mp4">` |
| 장면 배경 영상 | HTML의 `<source src>`가 가리키는 세로 영상 (`videos` 저장소 어디에 있어도 파일명으로 찾아옴) |
| 썸네일 (언어별) | `imgs/novel/epNN/platform_{ko,en,jp}/epic_fury_epNN_shorts_{ko,en,jp}.png` |
| 구독·좋아요 버튼 | `imgs/novel/ep01/shorts_v3/subscribe_n_like.png` (모든 회차 공용) |

## 실행

```bash
export TYPECAST_API_KEY=...            # 한국어 나레이션(인화)
python3 make_shorts.py --ep 02 --preview   # 2분 안팎: 썸네일·장면·끝 화면을 한 장짜리 미리보기로 확인
python3 make_shorts.py --ep 02             # 3개 언어 본 렌더 (언어당 약 8분)
python3 make_shorts.py --ep 02 --lang ko   # 한 언어만
python3 make_shorts.py --ep 02 --upload /home/claude   # 렌더 후 클론해 둔 저장소에 커밋·푸시
```

결과: `work/epNN/out/epic_fury_epNN_shorts_{ko,en,jp}.mp4` + `.srt` (+ `preview_*.jpg`)
`--upload` 시: 영상 → `videos/novel/epNN/platform_{L}/`, 자막 → `assets/novel/epNN/platform_{L}/`, 나레이션 → `audio/novel/epNN/shorts/{kr,en,jp}_NN.mp3`

## 영상 구성 (EP01 최종본과 동일)

1. 썸네일 1초 (첫 프레임 = 플랫폼 썸네일)
2. 장면별: 헤더(브랜드·날짜·n/N) → `FICTION · 실전 상황/소설` 표시, 장소, 소제목 → 본문을 한두 문장씩 나레이션에 맞춰 표시
3. 끝 화면 3초: 구독·좋아요 버튼 + "N+1화에서 계속됩니다"

- 2160×3840, 30fps, 100MB 미만, 3분 이내 (넘으면 나레이션 속도를 자동으로 조금 올림)
- 글자: 본문 77px(1080 기준, 원고 HTML보다 +10pt), 긴 영어 문장만 최소 58px까지 자동 축소
- 플랫폼 버튼 회피 영역(1080 기준): 위 250 · 아래 460 · 오른쪽 184 · 왼쪽 64px 안쪽에만 글자
- 나레이션: 한국어 Typecast 인화, 영어 Edge Brian, 일본어 Edge Keita(무료)
- 자막 타이밍: 음성인식(faster-whisper small)으로 각 자막의 실제 발화 시작을 재고, 그보다 0.5초 먼저 표시 (원문의 마침표·줄표 그대로 유지)
- 배경: 세로 4K 영상을 1.5배 느리게 반복, 약한 색보정·비네트, 나레이션 −14 LUFS

필요 패키지: `pip install faster-whisper playwright edge-tts` (처음 실행 때 Whisper 모델을 내려받음)

## 바꾸고 싶을 때 (`config.json`)

- 글자 크기: `font_px` · 회피 영역: `safe_zone_1080`
- 목소리·속도: `langs.*.voice`, `rate`
- 자막 한 화면 글자 수: `langs.*.chunk` · 문단 앞뒤 여백: `gap`
- 라벨·끝 화면 문구: `tag`, `end_title`(`{next}` = 다음 회차), `end_sub`
- 영상 최대 길이: `target_max_sec`

같은 회차를 다시 돌리면 이미 만든 나레이션·배경·장면 파일은 재사용한다. 문구를 고친 뒤에는 `work/epNN/` 안의 해당 파일(`tts/`, `layers/`, `seg/`)을 지우고 다시 실행한다.
