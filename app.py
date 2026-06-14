"""마음이 머무는 풍경 — AI 감정 시각화 웹 전시 (Streamlit).

제공자 자동 선택 (API 우선, 없으면 로컬):
- 감정분석/이미지: OpenAI 키 있으면 OpenAI, 없으면 로컬(EXAONE + SDXL-Turbo)
- 배경음: Suno 키 있으면 Suno, 없으면 로컬(MusicGen)
"""
import os
from datetime import date

import streamlit as st

from ai import config, image_ai, music_ai
from ai.text_ai import analyze_emotion
from core.storage import load_records, save_record

st.set_page_config(page_title="마음이 머무는 풍경", page_icon="🌌", layout="wide")


# 로컬 모델은 무거우니 필요할 때 1회만 로드하고 캐시
@st.cache_resource(show_spinner="이미지 모델 로딩 중... (최초 1회)")
def get_pipeline():
    return image_ai.load_local_pipeline()


@st.cache_resource(show_spinner="음악 모델 로딩 중... (최초 1회)")
def get_musicgen():
    return music_ai.load_musicgen()


def apply_background(color="#0e1117"):
    st.markdown(
        f"""
        <style>
        .stApp {{
            background: linear-gradient(135deg, {color}55, #0e1117 70%);
            transition: background 1.5s ease;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def make_image(image_prompt):
    if config.has_openai():
        return image_ai.generate_image_openai(image_prompt)
    return image_ai.generate_image_local(get_pipeline(), image_prompt)


def make_music(emotion):
    prompt = music_ai.build_music_prompt(emotion)
    if config.has_suno():
        return music_ai.generate_music_suno(prompt)
    return music_ai.generate_music_local(get_musicgen(), prompt)


# ───────────────────────── 사이드바 ─────────────────────────
page = st.sidebar.radio("메뉴", ["감정 입력", "갤러리"])
with st.sidebar:
    st.markdown("---")
    st.caption("⚙️ 엔진 상태")
    st.caption(f"🧠 텍스트 · 🎨 이미지 : {'OpenAI' if config.has_openai() else '로컬 (EXAONE·SDXL)'}")
    st.caption(f"🎵 배경음 : {'Suno' if config.has_suno() else '로컬 (MusicGen)'}")

# ───────────────────────── 감정 입력 ─────────────────────────
if page == "감정 입력":
    apply_background()
    st.title("🌌 마음이 머무는 풍경")
    st.caption("오늘의 감정을 입력하면 AI가 풍경으로 바꿔드려요.")

    with st.form("emotion_form"):
        mood = st.text_input("오늘의 기분 / 상태", placeholder="예: 차분하지만 조금 외로운")
        sentence = st.text_area("오늘 하루를 표현하는 문장")
        color = st.color_picker("오늘의 색", "#88aabb")
        keywords = st.text_input("키워드 (쉼표로 구분)", placeholder="예: 바다, 노을, 산책")
        submitted = st.form_submit_button("풍경 만들기 ✨")

    if submitted:
        try:
            with st.spinner("AI가 감정을 분석하고 있어요..."):
                result = analyze_emotion(mood, sentence, color, keywords)
            with st.spinner("감정에 어울리는 풍경을 그리고 있어요..."):
                image_path = make_image(result["image_prompt"])
        except Exception as e:
            st.error(f"생성 중 문제가 발생했어요. 다시 시도해 주세요.\n\n{e}")
            st.stop()

        # 배경음은 실패해도 전체를 막지 않음
        music_path = None
        try:
            with st.spinner("감정에 어울리는 배경음을 만들고 있어요..."):
                music_path = make_music(result["emotion"])
        except Exception as e:
            st.warning(f"배경음 생성은 건너뛰었어요: {e}")

        # ── 결과 화면 ──
        apply_background(result["color"])
        st.markdown(f"## *{result['poetic_line']}*")
        c1, c2 = st.columns([3, 2])
        with c1:
            st.image(image_path, use_container_width=True)
        with c2:
            st.markdown(f"**감정:** {result['emotion']}")
            st.write(result["description"])
            if music_path:
                st.audio(music_path, loop=True, autoplay=True)  # 배경음 무한 루프

        save_record({
            "date": str(date.today()),
            "emotion": result["emotion"],
            "poetic_line": result["poetic_line"],
            "description": result["description"],
            "color": result["color"],
            "image_path": image_path,
            "music_path": music_path or "",
        })
        st.success("갤러리에 저장되었어요!")

# ───────────────────────── 갤러리 ─────────────────────────
elif page == "갤러리":
    apply_background()
    st.title("🖼️ 감정 기록 갤러리")
    records = load_records()
    if not records:
        st.info("아직 기록이 없어요. '감정 입력'에서 첫 풍경을 만들어 보세요.")
    else:
        cols = st.columns(3)
        for i, r in enumerate(records):
            with cols[i % 3]:
                if r.get("image_path") and os.path.exists(r["image_path"]):
                    st.image(r["image_path"], use_container_width=True)
                st.caption(f"{r['date']} · {r['emotion']}")
                st.markdown(f"*{r['poetic_line']}*")
                if r.get("music_path") and os.path.exists(r["music_path"]):
                    st.audio(r["music_path"], loop=True)
