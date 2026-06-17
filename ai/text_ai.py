"""감정 입력 분석.

OpenAI 키가 있으면 OpenAI(GPT-4o-mini) 한 번에 처리,
없으면 로컬(Ollama EXAONE) 2단계(한국어 분석 → 영어 프롬프트 번역)로 폴백.
반환: {emotion, description, poetic_line, image_prompt, color}
"""
import json

from ai import config

EMOTIONS = ["평온", "기쁨", "설렘", "그리움", "슬픔", "불안", "분노", "공허"]

# 로컬 LLM (한국어 특화 경량). 바꾸려면 이 값만 수정.
LOCAL_MODEL = "exaone3.5:2.4b"


# ───────────────────────── 공통 ─────────────────────────
def _normalize(data, color):
    if data.get("emotion") not in EMOTIONS:
        data["emotion"] = "평온"
    if not str(data.get("color", "")).startswith("#"):
        data["color"] = color or "#88aabb"
    return data


def analyze_emotion(mood, sentence, color, keywords):
    """제공자 자동 선택: OpenAI 키 있으면 OpenAI, 없으면 로컬."""
    if config.has_openai():
        return _analyze_openai(mood, sentence, color, keywords)
    return _analyze_local(mood, sentence, color, keywords)


# ───────────────────── OpenAI 경로 ─────────────────────
OPENAI_SYSTEM = """너는 사용자의 하루 감정을 '감정 풍경'으로 바꿔주는 큐레이터야.
입력(감정, 문장, 색상, 키워드)을 읽고 반드시 아래 JSON 형식으로만 답해.
- description, poetic_line 은 자연스러운 한국어로 작성.
- image_prompt 는 영어로 작성 (분위기·색감·화풍 포함, 사람 얼굴 제외).
- emotion 은 [평온, 기쁨, 설렘, 그리움, 슬픔, 불안, 분노, 공허] 중 하나.

{
  "emotion": "위 8개 중 하나",
  "description": "감정을 따뜻하게 풀어 설명하는 2~3문장",
  "poetic_line": "감정을 담은 시적인 한 줄 (20자 내외)",
  "image_prompt": "an english prompt describing the scene and atmosphere",
  "color": "#hex"
}"""


def _analyze_openai(mood, sentence, color, keywords):
    client = config.openai_client()
    user_msg = (
        f"[오늘의 감정/상태] {mood}\n"
        f"[하루를 표현하는 문장] {sentence}\n"
        f"[색상] {color}\n"
        f"[키워드] {keywords}"
    )
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": OPENAI_SYSTEM},
            {"role": "user", "content": user_msg},
        ],
        response_format={"type": "json_object"},
        temperature=0.8,
    )
    return _normalize(json.loads(resp.choices[0].message.content), color)


# ───────────────────── 로컬 경로 (EXAONE) ─────────────────────
ANALYZE_SYSTEM = """너는 사용자의 하루 감정을 분석하는 큐레이터야. 입력을 읽고 JSON으로만 답해.
규칙: description, poetic_line 은 자연스러운 한국어로만 쓰고 한자나 영어 단어를 섞지 마.
emotion 은 [평온, 기쁨, 설렘, 그리움, 슬픔, 불안, 분노, 공허] 중 하나만 고른다.
형식: {"emotion":"...","description":"2~3문장 한국어","poetic_line":"시적인 한 줄(20자 내외)","color":"#hex"}"""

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


def _chat_json(messages, model, temperature, keep_alive=None):
    import ollama
    kwargs = {"model": model, "messages": messages, "format": "json",
              "options": {"temperature": temperature}}
    if keep_alive is not None:
        kwargs["keep_alive"] = keep_alive  # 0이면 응답 후 VRAM 즉시 반납
    resp = ollama.chat(**kwargs)
    content = resp["message"]["content"]
    start, end = content.find("{"), content.rfind("}")
    return json.loads(content[start:end + 1])


def _to_english_prompt(description, emotion, model):
    user = (
        "다음 한국어 장면을 Stable Diffusion용 영어 이미지 프롬프트로 번역해. "
        "영어로만(한글 절대 금지), 분위기와 색감과 화풍 포함, 사람 얼굴 제외. "
        'JSON으로만: {"image_prompt":"..."}\n\n'
        f"장면: {description}"
    )
    try:
        # 마지막 텍스트 호출 → 끝나면 EXAONE를 VRAM에서 내려 이미지/음악(ACE-Step)에 자리 확보
        data = _chat_json([{"role": "user", "content": user}], model, 0.5, keep_alive=0)
        prompt = (data.get("image_prompt") or "").strip()
        if prompt and not _has_korean(prompt):
            return prompt
    except Exception:
        pass
    return f"{FALLBACK_STYLE.get(emotion, 'serene abstract landscape')}, no people, impressionist digital painting"


def _analyze_local(mood, sentence, color, keywords, model=LOCAL_MODEL):
    user_msg = (
        f"[오늘의 감정/상태] {mood}\n"
        f"[하루를 표현하는 문장] {sentence}\n"
        f"[색상] {color}\n"
        f"[키워드] {keywords}"
    )
    data = _chat_json(
        [{"role": "system", "content": ANALYZE_SYSTEM},
         {"role": "user", "content": user_msg}],
        model, 0.8,
    )
    data = _normalize(data, color)
    data["image_prompt"] = _to_english_prompt(
        data.get("description", ""), data["emotion"], model
    )
    return data
