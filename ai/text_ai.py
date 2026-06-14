"""감정 입력을 받아 로컬 LLM(Ollama, EXAONE)으로 분석한다.

2단계로 처리한다 (작은 모델은 '한국어 생성'과 '영어 생성'을 분리하면 품질이 안정적):
  1) 한국어 감정 분석  → emotion, description, poetic_line, color
  2) 위 한국어 묘사를 영어 이미지 프롬프트로 번역 → image_prompt
"""
import json

import ollama

# 한국어 특화 경량 모델 (SD와 VRAM 공존 가능). 바꾸려면 이 값만 수정.
MODEL = "exaone3.5:2.4b"

EMOTIONS = ["평온", "기쁨", "설렘", "그리움", "슬픔", "불안", "분노", "공허"]

# 1단계: 한국어 감정 분석 시스템 프롬프트
ANALYZE_SYSTEM = """너는 사용자의 하루 감정을 분석하는 큐레이터야. 입력을 읽고 JSON으로만 답해.
규칙: description, poetic_line 은 자연스러운 한국어로만 쓰고 한자나 영어 단어를 섞지 마.
emotion 은 [평온, 기쁨, 설렘, 그리움, 슬픔, 불안, 분노, 공허] 중 하나만 고른다.
형식: {"emotion":"...","description":"2~3문장 한국어","poetic_line":"시적인 한 줄(20자 내외)","color":"#hex"}"""

# 영어 번역 실패 시 사용할 감정별 안전망 프롬프트
FALLBACK_STYLE = {
    "평온": "calm serene landscape, soft pastel tones",
    "기쁨": "bright joyful scenery, warm vivid colors",
    "설렘": "dreamy fluttering atmosphere, soft pink light",
    "그리움": "nostalgic misty landscape, muted blue tones",
    "슬픔": "melancholic rainy scenery, cold grey-blue tones",
    "불안": "uneasy moody dark scene, deep shadows",
    "분노": "stormy turbulent sky, intense red and black",
    "공허": "empty minimal void, faded desaturated tones",
}


def _has_korean(text):
    return any("가" <= ch <= "힣" for ch in text)


def _chat_json(messages, model, temperature):
    """Ollama 채팅 → JSON(dict) 파싱."""
    resp = ollama.chat(
        model=model,
        messages=messages,
        format="json",
        options={"temperature": temperature},
    )
    content = resp["message"]["content"]
    start, end = content.find("{"), content.rfind("}")
    return json.loads(content[start:end + 1])


def _to_english_prompt(description, emotion, model):
    """한국어 장면 묘사 → 영어 이미지 프롬프트 (실패 시 감정 기반 안전망)."""
    user = (
        "다음 한국어 장면을 Stable Diffusion용 영어 이미지 프롬프트로 번역해. "
        "영어로만(한글 절대 금지), 분위기와 색감과 화풍 포함, 사람 얼굴 제외. "
        'JSON으로만: {"image_prompt":"..."}\n\n'
        f"장면: {description}"
    )
    try:
        data = _chat_json([{"role": "user", "content": user}], model, 0.5)
        prompt = (data.get("image_prompt") or "").strip()
        if prompt and not _has_korean(prompt):
            return prompt
    except Exception:
        pass
    return f"{FALLBACK_STYLE.get(emotion, 'serene abstract landscape')}, no people, impressionist digital painting"


def analyze_emotion(mood, sentence, color, keywords, model=MODEL):
    """사용자 입력 → {emotion, description, poetic_line, color, image_prompt}."""
    user_msg = (
        f"[오늘의 감정/상태] {mood}\n"
        f"[하루를 표현하는 문장] {sentence}\n"
        f"[색상] {color}\n"
        f"[키워드] {keywords}"
    )
    # 1단계: 한국어 감정 분석
    data = _chat_json(
        [{"role": "system", "content": ANALYZE_SYSTEM},
         {"role": "user", "content": user_msg}],
        model, 0.8,
    )
    # 값 보정
    if data.get("emotion") not in EMOTIONS:
        data["emotion"] = "평온"
    if not str(data.get("color", "")).startswith("#"):
        data["color"] = color or "#88aabb"

    # 2단계: 영어 이미지 프롬프트
    data["image_prompt"] = _to_english_prompt(
        data.get("description", ""), data["emotion"], model
    )
    return data
