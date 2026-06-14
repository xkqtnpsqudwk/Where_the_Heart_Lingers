"""마음이 머무는 풍경 — AI 감정 시각화 웹 전시 (Streamlit 메인, 로컬 모델 버전).

- 텍스트: Ollama (로컬 LLM)
- 이미지: Stable Diffusion (로컬, diffusers)
- 음악: 감정별 무료 배경음 (assets/music)
"""
import os
from datetime import date

import streamlit as st

from ai.text_ai import analyze_emotion
from ai.image_ai import load_pipeline, generate_image
from ai.music_ai import get_music_for_emotion
from core.storage import load_records, save_record

st.set_page_config(page_title="마음이 머무는 풍경", page_icon="🌌", layout="wide")


@st.cache_resource(show_spinner="이미지 생성 모델을 불러오는 중... (최초 1회, 다운로드 포함 수 분)")
def get_pipeline():
    """SD 파이프라인을 앱 전체에서 1회만 로드 (이후 재사용)."""
    return load_pipeline()


def apply_background(color="#0e1117"):
    """감정 색으로 배경을 부드럽게 전환 (시각 효과)."""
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


page = st.sidebar.radio("메뉴", ["감정 입력", "갤러리"])

# ───────────────────────── 감정 입력 ─────────────────────────
if page == "감정 입력":
    apply_background()
    st.title("🌌 마음이 머무는 풍경")
    st.caption("오늘의 감정을 입력하면 AI가 풍경으로 바꿔드려요. (전부 로컬 실행)")

    with st.form("emotion_form"):
        mood = st.text_input("오늘의 기분 / 상태", placeholder="예: 차분하지만 조금 외로운")
        sentence = st.text_area("오늘 하루를 표현하는 문장")
        color = st.color_picker("오늘의 색", "#88aabb")
        keywords = st.text_input("키워드 (쉼표로 구분)", placeholder="예: 바다, 노을, 산책")
        submitted = st.form_submit_button("풍경 만들기 ✨")

    if submitted:
        try:
            with st.spinner("AI가 감정을 분석하고 있어요... (Ollama)"):
                result = analyze_emotion(mood, sentence, color, keywords)
            pipe = get_pipeline()
            with st.spinner("감정에 어울리는 풍경을 그리고 있어요... (Stable Diffusion)"):
                image_path = generate_image(pipe, result["image_prompt"])
        except Exception as e:
            st.error(
                "생성 중 문제가 발생했어요.\n\n"
                "• Ollama가 실행 중인지\n"
                "• 모델(qwen2.5:3b)이 받아져 있는지 (`ollama list`)\n"
                "• GPU 메모리가 부족하진 않은지\n"
                "확인 후 다시 시도해 주세요.\n\n"
                f"에러: {e}"
            )
            st.stop()

        music_path = get_music_for_emotion(result["emotion"])

        # ── 결과 화면 ──
        apply_background(result["color"])  # 생성된 감정 색으로 배경 전환
        st.markdown(f"## *{result['poetic_line']}*")
        c1, c2 = st.columns([3, 2])
        with c1:
            st.image(image_path, use_container_width=True)
        with c2:
            st.markdown(f"**감정:** {result['emotion']}")
            st.write(result["description"])
            if music_path:
                st.audio(music_path)
            else:
                st.caption("🎵 assets/music 에 배경음을 추가하면 여기서 재생돼요.")

        # ── 갤러리에 저장 ──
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
