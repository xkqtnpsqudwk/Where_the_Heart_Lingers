# 🌌 마음이 머무는 풍경 (로컬 AI 버전)

오늘의 감정을 입력하면 AI가 **설명문 · 시적 한 줄 · 풍경 이미지 · 색상 · 배경음**으로 바꿔
"감정 풍경"을 만들고, 날짜별 갤러리에 보관합니다. **모든 AI를 로컬에서 실행**합니다 (API 키 불필요).

## 기술 스택 (전부 로컬)
| 기능 | 도구 | 모델 |
|------|------|------|
| 감정 분석·문장 (한국어) | Ollama | `exaone3.5:2.4b` (LG, 한국어 특화) |
| 이미지 생성 | diffusers (Stable Diffusion) | `stabilityai/sdxl-turbo` |
| 배경음 | 로컬 파일 | 감정별 무료 mp3 (assets/music) |

> 텍스트는 **2단계**로 처리합니다: ① EXAONE가 한국어 감정 분석 → ② 그 묘사를 영어 이미지
> 프롬프트로 번역. 작은 모델에서 한국어와 영어를 분리하면 품질이 안정적입니다.

## ⚙️ 하드웨어 메모 (이 PC 기준: RTX 4060 Ti 8GB)
VRAM 8GB라 **LLM과 이미지 모델이 VRAM을 나눠 써야** 합니다. 그래서:
- 텍스트 모델은 가벼운 2.4B (EXAONE) 사용 → ~2.5GB
- 이미지 모델은 `enable_model_cpu_offload()`로 평소엔 RAM에 두고 생성할 때만 GPU 사용
- 둘이 합쳐 피크 약 6GB로 8GB 안에서 공존

## 폴더 구조
```
app.py            메인 (UI + 전체 흐름)
ai/text_ai.py     감정 분석(한국어) + 영어 프롬프트 번역 — Ollama
ai/image_ai.py    이미지 생성 — Stable Diffusion (diffusers)
ai/music_ai.py    감정 → 배경음
core/storage.py   갤러리 저장/불러오기
assets/music/     배경음 mp3 (직접 추가)
data/             생성 결과 저장 (자동 생성)
```

## 설치 & 실행 (Windows PowerShell)
프로젝트 폴더에서:

```powershell
# 0) Ollama 모델 (이미 받아져 있으면 생략)
ollama pull exaone3.5:2.4b

# 1) 가상환경 (이미 venv 폴더 있으면 생략)
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
venv\Scripts\Activate.ps1

# 2) PyTorch (GPU/CUDA용) — ★ 반드시 먼저, 따로 설치 (그냥 두면 CPU판이 깔려 느림)
pip install torch --index-url https://download.pytorch.org/whl/cu124

# 3) 나머지 패키지
pip install -r requirements.txt

# 4) (선택) 텍스트만 먼저 확인 — 이미지 모델 없이 빠르게
python test_text.py

# 5) 실행 (브라우저 자동 오픈)
streamlit run app.py
```

> **첫 이미지 생성 시** `sdxl-turbo` 모델(약 7GB)을 Hugging Face에서 자동 다운로드합니다.
> 최초 1회만이며, 이후에는 캐시에서 즉시 로드됩니다.

## 속도 참고 (RTX 4060 Ti 기준)
- 텍스트: 모델 로딩 후 1회 ~2~4초
- 이미지: SDXL-Turbo 4스텝 + 오프로딩으로 1장 약 5~15초

## VRAM 부족(OOM)이 나면
`ai/image_ai.py` 에서 다음 중 하나:
- `MODEL_ID = "stabilityai/sd-turbo"` 로 교체 (더 가벼움, 512px)
- 또는 텍스트 모델을 더 작게 (`ai/text_ai.py` 의 `MODEL`)

## 진짜 AI 음악 생성으로 업그레이드 (선택)
지금은 감정별 무료 mp3를 재생합니다. 로컬에서 음악까지 생성하려면 Meta **MusicGen**
(`audiocraft`)을 붙이면 됩니다. `ai/music_ai.py` 만 교체하면 됩니다.
```

## 참고
- 받아둔 `qwen2.5:3b` 도 대안 모델입니다. 안 쓰면 `ollama rm qwen2.5:3b` 로 공간 정리 가능.
- 데이터(`data/`)와 가상환경(`venv/`)은 `.gitignore`에 포함되어 있습니다.
