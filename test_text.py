"""텍스트 AI(로컬 Ollama)만 콘솔에서 빠르게 확인.
   사용:  python test_text.py   (Ollama 실행 + 모델 받아져 있어야 함)"""
from ai.text_ai import analyze_emotion

result = analyze_emotion(
    mood="차분하지만 조금 외로운",
    sentence="비 오는 저녁에 혼자 골목을 걸었다.",
    color="#5577aa",
    keywords="비, 골목, 가로등",
)

for key, value in result.items():
    print(f"{key}: {value}")
