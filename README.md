# 🌌 마음이 머무는 풍경

오늘의 감정을 입력하면 AI가 **설명문 · 시적 한 줄 · 풍경 이미지 · 색상 · 배경음**으로 바꿔
"감정 풍경"을 만들고, 날짜별 갤러리에 보관합니다.

## 🔀 제공자 자동 선택 (API 우선 → 없으면 로컬 폴백)
`.env` 의 키 유무로 자동 결정됩니다. 키가 없으면 전부 로컬에서 돌아갑니다. (사이드바에 현재 엔진 표시)

| 기능 | 키 있으면 (기본) | 키 없으면 (폴백) |
|------|------------------|------------------|
| 감정 분석·문장 | OpenAI `gpt-4o-mini` | 로컬 Ollama `exaone3.5:2.4b` |
| 이미지 생성 | OpenAI `dall-e-3` | 로컬 `sdxl-turbo` (diffusers) |
| 배경음 | Suno (EvoLink) · 3~4분 | 로컬 `ACE-Step 1.5` · 3~4분 (별도 API 서버) |

## 🚀 빠른 시작 (Windows)
**사전 준비물**: [Python](https://www.python.org/), [git](https://git-scm.com/), [uv](https://docs.astral.sh/uv/), [Ollama](https://ollama.com/) 설치 + **NVIDIA GPU (CUDA)**.

1. **`setup.bat`** — 1회 셋업: venv 생성, 패키지(torch CUDA + requirements), Ollama 모델, ACE-Step 자동 설치 (재실행해도 안전, 이미 된 건 건너뜀)
2. **`run.bat`** — 실행: ACE-Step 음악 서버 + Streamlit 앱을 함께 띄우고 브라우저 자동 오픈
3. **`stop.bat`** — 종료 + GPU 메모리 정리

> API(OpenAI/Suno)를 쓰려면 `.env`에 키만 넣으세요. 없으면 전부 로컬로 동작합니다.
> 최초 실행 시 모델들이 자동 다운로드됩니다(인터넷 + 수 GB + 시간 필요).

<details><summary>수동 설치 (bat 없이)</summary>

```powershell
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
venv\Scripts\Activate.ps1
pip install torch --index-url https://download.pytorch.org/whl/cu124
pip install -r requirements.txt
ollama pull exaone3.5:2.4b
# 로컬 음악(ACE-Step)을 쓸 경우 — 프로젝트 옆 폴더에 설치
git clone --depth 1 https://github.com/ace-step/ACE-Step-1.5.git ..\ACE-Step-1.5
uv --directory ..\ACE-Step-1.5 sync
# 실행
streamlit run app.py
# (로컬 음악용) 별도 터미널에서 ACE-Step 서버
uv --directory ..\ACE-Step-1.5 run acestep-api --port 8001
```
</details>

## 폴더 구조
```
setup.bat / run.bat / stop.bat   셋업 / 실행 / 종료
app.py            메인 (UI + 제공자 선택 + 전체 흐름)
ai/config.py      .env 로드 + 제공자 판단(has_openai / has_suno)
ai/text_ai.py     감정 분석 (OpenAI ↔ 로컬 EXAONE)
ai/image_ai.py    이미지 생성 (OpenAI DALL·E ↔ 로컬 SDXL-Turbo)
ai/music_ai.py    배경음 (Suno EvoLink ↔ 로컬 ACE-Step 1.5 API)
core/storage.py   갤러리 저장/불러오기
data/             생성 결과 저장 (자동)
```

## 🎵 배경음
- **기본(Suno 키 있으면):** EvoLink Suno API로 보컬 없는 instrumental 풀 곡(약 3~4분).
  - `.env`에 `SUNO_API_KEY`만 넣으면 됨(base URL은 EvoLink 기본). 키 발급: https://evolink.ai/suno
  - 모델 `SUNO_MODEL`(기본 `suno-v4.5-beta`) — 대안 `suno-v5-beta`, `suno-v4-beta`.
- **폴백(키 없으면):** 로컬 **ACE-Step 1.5**. 의존성 격리를 위해 **별도 폴더 `..\ACE-Step-1.5`**에서 자체 API 서버로 돌고, 앱은 HTTP로만 호출.
  - `setup.bat`이 자동 설치하고 `run.bat`이 서버를 함께 켭니다. 수동: `uv --directory ..\ACE-Step-1.5 run acestep-api --port 8001`
  - 주소는 `.env`의 `ACESTEP_API_BASE`(기본 `http://localhost:8001`). 8GB에선 LM 자동 비활성(DiT 단독).
- 결과 화면은 자동재생+루프, 갤러리는 루프 재생. 서버가 꺼져 있으면 음악만 건너뛰고 앱은 정상 동작.

## ⚙️ 하드웨어 메모 (RTX 4060 Ti 8GB 기준)
- 키가 있으면 클라우드(OpenAI/Suno)라 GPU 부담 거의 없음.
- 전부 로컬일 땐 8GB를 EXAONE·SDXL·ACE-Step가 나눠 씀. SDXL은 `model_cpu_offload`, ACE-Step는 DiT 단독 모드, EXAONE는 텍스트 후 `keep_alive=0`으로 내려 동시 점유(OOM)를 피함.
- OOM 시: `ai/music_ai.py`의 `ACESTEP_DURATION`/`ACESTEP_STEPS`를 줄이거나, 텍스트/이미지 모델을 더 작은 것으로 교체.

## 단독 검증 스크립트
```powershell
python test_text.py    # 텍스트(OpenAI 또는 로컬 EXAONE)
python test_image.py   # 로컬 이미지(SDXL-Turbo)  ※ 최초 ~7GB 다운로드
python test_music.py   # 로컬 음악(ACE-Step API)  ※ ACE-Step 서버 실행 중이어야 함
```

## 비용 참고 (API 사용 시)
- gpt-4o-mini: 1회 원 단위 / dall-e-3: 1장 ≈ $0.04 / EvoLink Suno: 1곡 ≈ $0.118

## 주의
- `.env`(API 키)는 공유/업로드 금지(`.gitignore` 포함).
- 반드시 프로젝트 루트에서 실행(`run.bat` 또는 `streamlit run app.py`).
