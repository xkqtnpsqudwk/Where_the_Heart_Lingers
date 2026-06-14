# 🌌 마음이 머무는 풍경

오늘의 감정을 입력하면 AI가 **설명문 · 시적 한 줄 · 풍경 이미지 · 색상 · 배경음**으로 바꿔
"감정 풍경"을 만들고, 날짜별 갤러리에 보관합니다.

## 🔀 제공자 자동 선택 (API 우선 → 없으면 로컬 폴백)
`.env` 의 키 유무로 자동 결정됩니다. 키가 없으면 전부 로컬에서 돌아갑니다.

| 기능 | 키 있으면 (기본) | 키 없으면 (폴백) |
|------|------------------|------------------|
| 감정 분석·문장 | OpenAI `gpt-4o-mini` | 로컬 Ollama `exaone3.5:2.4b` |
| 이미지 생성 | OpenAI `dall-e-3` | 로컬 `sdxl-turbo` (diffusers) |
| 배경음 | Suno (EvoLink) · instrumental 3~4분 | 로컬 `MusicGen` · ~20초 루프 |

> 사이드바에 현재 어떤 엔진이 쓰이는지 표시됩니다.

## 폴더 구조
```
app.py            메인 (UI + 제공자 선택 + 전체 흐름)
ai/config.py      .env 로드 + 제공자 판단(has_openai / has_suno)
ai/text_ai.py     감정 분석 (OpenAI ↔ 로컬 EXAONE)
ai/image_ai.py    이미지 생성 (OpenAI DALL·E ↔ 로컬 SDXL-Turbo)
ai/music_ai.py    배경음 (Suno ↔ 로컬 MusicGen)
core/storage.py   갤러리 저장/불러오기
data/             생성 결과 저장 (자동)
```

## ⚙️ 설치 & 실행 (Windows PowerShell)
```powershell
# 1) 가상환경
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
venv\Scripts\Activate.ps1

# 2) PyTorch (GPU/CUDA용) — ★ 반드시 먼저 따로 설치
pip install torch --index-url https://download.pytorch.org/whl/cu124

# 3) 나머지 패키지
pip install -r requirements.txt

# 4) (선택) 키 입력 — .env 파일
#    OPENAI_API_KEY=...  (없으면 로컬 EXAONE+SDXL 사용)
#    SUNO_API_KEY=... / SUNO_API_BASE=...  (없으면 로컬 MusicGen 사용)

# 5) 실행
streamlit run app.py
```

### 단독 검증 스크립트
```powershell
python test_text.py    # 텍스트(OpenAI 또는 로컬 EXAONE)
python test_image.py   # 로컬 이미지(SDXL-Turbo)   ※ 최초 ~7GB 다운로드
python test_music.py   # 로컬 음악(MusicGen)        ※ 최초 ~2GB 다운로드
```

## 🎵 배경음 (Suno via EvoLink)
- **기본(키 있으면):** EvoLink의 Suno API로 **보컬 없는 instrumental 풀 곡(약 3~4분)** 생성.
  - 엔드포인트: `POST {SUNO_API_BASE}/audios/generations` → `GET /tasks/{id}` 폴링 (구현: [ai/music_ai.py](ai/music_ai.py))
  - `.env` 에 `SUNO_API_KEY` 만 넣으면 됨 (base URL은 EvoLink로 기본 설정). 키 발급: https://evolink.ai/suno
  - 모델은 `SUNO_MODEL`(기본 `suno-v4.5-beta`)에서 변경 — 대안: `suno-v5-beta`(고품질), `suno-v4-beta`(최대 4분).
  - 생성된 `audio_url` 은 72시간 후 만료되므로 즉시 mp3로 내려받아 저장합니다.
- **폴백(키 없으면):** 로컬 MusicGen. 네이티브 길이가 ~30초 한계라 **~20초 클립을 만들어
  플레이어에서 무한 루프**(`st.audio(loop=True)`)로 배경음처럼 재생합니다.
- 결과 화면은 자동재생+루프, 갤러리는 루프 재생됩니다.

## ⚙️ 하드웨어 메모 (RTX 4060 Ti 8GB 기준)
- 키가 있으면 클라우드(OpenAI/Suno)를 쓰므로 GPU 부담이 거의 없습니다.
- 전부 로컬일 땐 8GB VRAM을 LLM·SD·MusicGen이 나눠 씁니다.
  SDXL-Turbo는 `enable_model_cpu_offload()` 로 절약하며, 텍스트→이미지→음악이
  순차 실행되어 동시 점유를 피합니다. OOM이 나면 텍스트/이미지 모델을 더 작은 것으로
  바꾸거나 `ai/music_ai.py` 의 `MUSIC_TOKENS` 를 줄이세요.

## 비용 참고 (OpenAI 사용 시)
- gpt-4o-mini: 1회 호출 원 단위 / dall-e-3: 1장 약 $0.04 (≈55원)
- EvoLink-suno-ai-api: 생성 1곡당 $0.118 (≈180원)

## 주의
- `.env`(API 키)는 공유/업로드 금지. (`.gitignore`에 포함)
- 반드시 프로젝트 루트에서 `streamlit run app.py` 실행.
