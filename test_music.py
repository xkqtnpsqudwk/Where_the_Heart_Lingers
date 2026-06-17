"""로컬 배경음 생성(ACE-Step 1.5 API) 단독 검증.
   ※ ACE-Step API 서버가 실행 중이어야 함 (별도 환경, 기본 http://localhost:8001).
   사용: python test_music.py"""
from ai import music_ai, config

print("ACE-Step API:", config.ACESTEP_API_BASE)
prompt = music_ai.build_music_prompt("그리움")
print("음악 생성 중:", prompt)
path = music_ai.generate_music_local(prompt)
print("저장됨:", path)
