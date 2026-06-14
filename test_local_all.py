"""로컬 전체 파이프라인 통합 테스트 (키 없는 상태 = 전부 로컬).
app.py 의 생성 흐름을 UI 없이 그대로 재현해, 세 모델이 8GB VRAM에서
함께 도는지(OOM 없는지)까지 확인한다.  사용: python test_local_all.py"""
from datetime import date

from ai import config, image_ai, music_ai
from ai.text_ai import analyze_emotion
from core.storage import save_record, load_records

print(f"has_openai={config.has_openai()} | has_suno={config.has_suno()}  (둘 다 False여야 로컬 테스트)")

print("\n[1/4] 감정 분석 (EXAONE)...")
result = analyze_emotion(
    "차분하지만 조금 외로운", "비 오는 저녁에 혼자 골목을 걸었다.",
    "#5577aa", "비, 골목, 가로등",
)
print("   emotion :", result["emotion"])
print("   poetic  :", result["poetic_line"])
print("   img무드 :", result["image_prompt"][:60], "...")

print("\n[2/4] 이미지 생성 (SDXL-Turbo)...")
pipe = image_ai.load_local_pipeline()
image_path = image_ai.generate_image_local(pipe, result["image_prompt"])
print("   저장:", image_path)

print("\n[3/4] 배경음 생성 (MusicGen)...")
musicgen = music_ai.load_musicgen()
music_path = music_ai.generate_music_local(musicgen, music_ai.build_music_prompt(result["emotion"]))
print("   저장:", music_path)

print("\n[4/4] 갤러리 저장...")
save_record({
    "date": str(date.today()),
    "emotion": result["emotion"],
    "poetic_line": result["poetic_line"],
    "description": result["description"],
    "color": result["color"],
    "image_path": image_path,
    "music_path": music_path,
})
print("   갤러리 기록 수:", len(load_records()))
print("\n✅ 전체 로컬 파이프라인 정상 (세 모델 공존 OK)")
