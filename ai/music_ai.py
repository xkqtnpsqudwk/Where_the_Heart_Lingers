"""배경음 생성.

Suno 키가 있으면 Suno API(EvoLink), 없으면 로컬 MusicGen(transformers).
- Suno(EvoLink): 보컬 없는(instrumental) 풀 곡(약 3~4분) 생성.
- 로컬 MusicGen: 네이티브 길이가 ~30초 한계라 짧은 클립을 만들고, 플레이어에서
  무한 루프(st.audio loop=True)로 배경음처럼 연속 재생한다.
"""
import os
import uuid
import wave

# 감정 → 영어 음악 스타일 (MusicGen/Suno 프롬프트)
EMOTION_MUSIC_EN = {
    "평온": "calm peaceful ambient music, soft piano, slow and gentle",
    "기쁨": "bright cheerful acoustic music, warm and uplifting, light",
    "설렘": "dreamy romantic music, soft synth pads, gentle excitement",
    "그리움": "nostalgic melancholic piano with soft strings, longing mood",
    "슬픔": "sad slow piano, melancholic strings, emotional and quiet",
    "불안": "tense ambient music, uneasy low drone, suspenseful",
    "분노": "intense dramatic music, dark and heavy, powerful percussion",
    "공허": "empty minimal ambient, sparse and lonely atmosphere",
}


def build_music_prompt(emotion):
    """감정 → 음악 생성용 영어 프롬프트."""
    return EMOTION_MUSIC_EN.get(emotion, "calm ambient background music")


# ───────────────────── Suno 경로 (EvoLink) ─────────────────────
SUNO_DEFAULT_BASE = "https://api.evolink.ai/v1"
# 모델로 품질/길이 결정. 대안: suno-v5-beta(고품질), suno-v4-beta(최대 4분), suno-v4.5plus-beta
SUNO_MODEL = "suno-v4.5-beta"


def generate_music_suno(prompt, save_dir="data/music"):
    """EvoLink Suno API로 instrumental 배경음(약 3~4분) 생성 → mp3 경로 반환."""
    import time

    import requests

    from ai import config

    base = (config.SUNO_API_BASE or SUNO_DEFAULT_BASE).rstrip("/")
    headers = {
        "Authorization": f"Bearer {config.SUNO_API_KEY}",
        "Content-Type": "application/json",
    }
    os.makedirs(save_dir, exist_ok=True)

    # 1) 생성 요청 (instrumental=보컬 없는 배경음)
    r = requests.post(
        f"{base}/audios/generations",
        json={"model": SUNO_MODEL, "prompt": prompt, "instrumental": True},
        headers=headers, timeout=60,
    )
    r.raise_for_status()
    body = r.json()
    task_id = body.get("id") or body.get("task_id")

    # 2) 완료까지 폴링 (Suno 생성 보통 20~45초)
    audio_url = None
    for _ in range(60):  # 최대 ~5분
        time.sleep(5)
        g = requests.get(f"{base}/tasks/{task_id}", headers=headers, timeout=30)
        data = g.json()
        status = data.get("status")
        if status == "completed":
            audio_url = data["result_data"][0]["audio_url"]
            break
        if status == "failed":
            raise RuntimeError(f"Suno 생성 실패: {data.get('error')}")

    if not audio_url:
        raise RuntimeError("Suno 음악 생성 시간 초과")

    # 3) 다운로드 (audio_url은 72시간 후 만료 → 즉시 저장)
    audio = requests.get(audio_url, timeout=120).content
    path = os.path.join(save_dir, f"{uuid.uuid4().hex}.mp3")
    with open(path, "wb") as f:
        f.write(audio)
    return path


# ───────────────────── 로컬 경로 (MusicGen) ─────────────────────
LOCAL_MUSIC_MODEL = "facebook/musicgen-small"
MUSIC_TOKENS = 1024  # 약 20초 (약 50토큰 = 1초). MusicGen 네이티브 한계 ~30초 → 플레이어 루프로 연속 재생


def load_musicgen(model_id=LOCAL_MUSIC_MODEL):
    """MusicGen 모델/프로세서 로드 (app.py에서 캐싱). 최초 1회 모델 다운로드."""
    import torch
    from transformers import AutoProcessor, MusicgenForConditionalGeneration

    processor = AutoProcessor.from_pretrained(model_id)
    model = MusicgenForConditionalGeneration.from_pretrained(model_id)
    if torch.cuda.is_available():
        model = model.to("cuda")
    return processor, model


def generate_music_local(musicgen, prompt, save_dir="data/music"):
    """MusicGen으로 짧은 배경음 클립 생성 → wav 경로 반환 (루프 재생용)."""
    import torch

    processor, model = musicgen
    os.makedirs(save_dir, exist_ok=True)

    inputs = processor(text=[prompt], padding=True, return_tensors="pt")
    inputs = {k: v.to(model.device) for k, v in inputs.items()}
    with torch.no_grad():
        audio = model.generate(**inputs, max_new_tokens=MUSIC_TOKENS)

    sr = model.config.audio_encoder.sampling_rate
    samples = audio[0, 0].cpu().numpy()
    path = os.path.join(save_dir, f"{uuid.uuid4().hex}.wav")
    _save_wav(samples, int(sr), path)
    return path


def _save_wav(samples, sample_rate, path):
    """float 파형(-1~1) → 16bit mono WAV (numpy + 표준 wave 모듈)."""
    import numpy as np

    audio = np.clip(samples, -1.0, 1.0)
    pcm = (audio * 32767.0).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sample_rate)
        w.writeframes(pcm.tobytes())
