"""배경음 생성.

Suno 키가 있으면 Suno API(EvoLink), 없으면 로컬 ACE-Step 1.5 API 서버.
- 둘 다 '풀 곡(약 3~4분) instrumental'을 만들고, 앱에서 루프 재생한다.
- ACE-Step는 별도 환경에서 자체 API 서버로 실행되고(기본 http://localhost:8001),
  우리 앱은 HTTP로만 호출한다 (현재 venv와 의존성 격리).
"""
import os
import uuid

# 감정 → 영어 음악 스타일 (Suno/ACE-Step 프롬프트)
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
SUNO_MODEL = "suno-v4.5-beta"  # 대안: suno-v5-beta(고품질), suno-v4-beta(최대 4분)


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

    r = requests.post(
        f"{base}/audios/generations",
        json={"model": SUNO_MODEL, "prompt": prompt, "instrumental": True},
        headers=headers, timeout=60,
    )
    r.raise_for_status()
    body = r.json()
    task_id = body.get("id") or body.get("task_id")

    audio_url = None
    for _ in range(60):  # 최대 ~5분
        time.sleep(5)
        g = requests.get(f"{base}/tasks/{task_id}", headers=headers, timeout=30)
        data = g.json()
        if data.get("status") == "completed":
            audio_url = data["result_data"][0]["audio_url"]
            break
        if data.get("status") == "failed":
            raise RuntimeError(f"Suno 생성 실패: {data.get('error')}")
    if not audio_url:
        raise RuntimeError("Suno 음악 생성 시간 초과")

    audio = requests.get(audio_url, timeout=120).content
    path = os.path.join(save_dir, f"{uuid.uuid4().hex}.mp3")
    with open(path, "wb") as f:
        f.write(audio)
    return path


# ───────────────────── 로컬 경로 (ACE-Step 1.5 API) ─────────────────────
ACESTEP_DEFAULT_BASE = "http://localhost:8001"
ACESTEP_DURATION = 200   # 초 (약 3분 20초). 10~600 허용 → 3~4분 배경음
ACESTEP_STEPS = 8        # turbo (1~20)
# query_result status 코드: 0=진행중, 1=성공, 2=실패


def generate_music_local(prompt, save_dir="data/music"):
    """ACE-Step 1.5 API 서버로 instrumental 배경음(약 3~4분) 생성 → 파일 경로.
    ※ ACE-Step API 서버가 실행 중이어야 함 (별도 환경, 기본 http://localhost:8001)."""
    import json
    import time

    import requests

    from ai import config

    base = (config.ACESTEP_API_BASE or ACESTEP_DEFAULT_BASE).rstrip("/")
    os.makedirs(save_dir, exist_ok=True)

    # 1) 생성 작업 등록 → task_id
    payload = {
        "prompt": prompt,
        "lyrics": "[Instrumental]",        # 보컬 없는 배경음
        "audio_duration": ACESTEP_DURATION,
        "inference_steps": ACESTEP_STEPS,
        "guidance_scale": 7.0,
        "seed": -1,
        "audio_format": "mp3",
        "task_type": "text2music",
    }
    r = requests.post(f"{base}/release_task", json=payload, timeout=60)
    r.raise_for_status()
    task_id = r.json()["data"]["task_id"]

    # 2) 완료까지 폴링 (status 1=성공, 2=실패, 0=진행)
    #    성공 시 file 은 이미 '/v1/audio?path=...' 형태의 (상대) 다운로드 URL이다.
    audio_ref = None
    for _ in range(180):  # 최대 ~6분 (첫 실행은 모델 다운로드로 더 걸릴 수 있음)
        time.sleep(2)
        q = requests.post(f"{base}/query_result",
                          json={"task_id_list": [task_id]}, timeout=30)
        q.raise_for_status()
        items = q.json().get("data") or []
        if not items:
            continue
        item = items[0]
        if item.get("status") == 1:                       # 성공
            inner = json.loads(item.get("result") or "[]")
            if inner and inner[0].get("file"):
                audio_ref = inner[0]["file"]
                break
        elif item.get("status") == 2:                     # 실패
            raise RuntimeError("ACE-Step 음악 생성 실패")

    if not audio_ref:
        raise RuntimeError("ACE-Step 음악 생성 시간 초과")

    # 3) 오디오 다운로드 (file 은 이미 다운로드 URL → base만 붙임)
    url = audio_ref if str(audio_ref).startswith("http") else f"{base}{audio_ref}"
    resp = requests.get(url, timeout=180)
    resp.raise_for_status()
    out = os.path.join(save_dir, f"{uuid.uuid4().hex}.mp3")
    with open(out, "wb") as f:
        f.write(resp.content)
    return out
