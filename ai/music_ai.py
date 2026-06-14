"""배경음 생성.

Suno 키가 있으면 Suno API, 없으면 로컬 MusicGen(transformers).
⚠️ Suno 공식 공개 API가 정해지지 않아, _suno_generate 는 '일반적인 서드파티 패턴'
   템플릿입니다. 실제 사용하는 Suno 서비스 문서에 맞춰 엔드포인트/필드를 수정하세요.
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


# ───────────────────── Suno 경로 (템플릿) ─────────────────────
def generate_music_suno(prompt, save_dir="data/music"):
    """Suno API로 배경음 생성 → mp3 경로 반환.
    ⚠️ 아래 엔드포인트/필드는 사용하는 Suno 서비스에 맞게 수정하세요."""
    import time

    import requests

    from ai import config

    base = config.SUNO_API_BASE.rstrip("/")
    headers = {
        "Authorization": f"Bearer {config.SUNO_API_KEY}",
        "Content-Type": "application/json",
    }
    os.makedirs(save_dir, exist_ok=True)

    # 1) 생성 요청 → 작업 id (일반적 패턴)
    r = requests.post(
        f"{base}/api/generate",
        json={"prompt": prompt, "make_instrumental": True, "wait_audio": False},
        headers=headers, timeout=60,
    )
    r.raise_for_status()
    body = r.json()
    clip = body[0] if isinstance(body, list) else body
    clip_id = clip.get("id") or clip.get("clip_id")

    # 2) 완료까지 폴링 → audio_url
    audio_url = clip.get("audio_url")
    for _ in range(60):  # 최대 ~2분
        if audio_url:
            break
        time.sleep(2)
        g = requests.get(f"{base}/api/get?ids={clip_id}", headers=headers, timeout=30)
        item = g.json()
        item = item[0] if isinstance(item, list) else item
        audio_url = item.get("audio_url")
    if not audio_url:
        raise RuntimeError("Suno 음악 생성 시간 초과")

    # 3) 다운로드
    audio = requests.get(audio_url, timeout=60).content
    path = os.path.join(save_dir, f"{uuid.uuid4().hex}.mp3")
    with open(path, "wb") as f:
        f.write(audio)
    return path


# ───────────────────── 로컬 경로 (MusicGen) ─────────────────────
LOCAL_MUSIC_MODEL = "facebook/musicgen-small"
MUSIC_TOKENS = 256  # 약 5초 (약 50토큰 = 1초, 늘리면 더 길어짐)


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
    """MusicGen으로 배경음 생성 → wav 경로 반환."""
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
