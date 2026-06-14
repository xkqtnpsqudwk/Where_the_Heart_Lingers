"""로컬 배경음 생성(MusicGen) 단독 검증.
   최초 실행 시 모델(~2GB) 자동 다운로드. 사용: python test_music.py"""
from ai.music_ai import load_musicgen, generate_music_local, build_music_prompt

print("MusicGen 로딩 중... (최초 1회 모델 다운로드)")
musicgen = load_musicgen()

prompt = build_music_prompt("그리움")
print("음악 생성 중:", prompt)
path = generate_music_local(musicgen, prompt)
print("저장됨:", path)
