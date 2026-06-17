"""환경설정 + 제공자(provider) 선택.

.env 의 키 유무로 'API 우선, 없으면 로컬' 을 결정한다.
- OPENAI_API_KEY 있으면 → 감정분석/이미지를 OpenAI 로
- SUNO_API_KEY   있으면 → 배경음을 Suno 로
없으면 각각 로컬 모델로 자동 폴백.
"""
import os

from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
SUNO_API_KEY = os.getenv("SUNO_API_KEY", "").strip()
SUNO_API_BASE = os.getenv("SUNO_API_BASE", "").strip()

# 로컬 음악: ACE-Step 1.5 API 서버 (별도 환경에서 실행). Suno 키 없을 때 사용.
ACESTEP_API_BASE = os.getenv("ACESTEP_API_BASE", "http://localhost:8001").strip()


def has_openai():
    """OpenAI 키가 있으면 True (감정분석·이미지를 OpenAI로)."""
    return bool(OPENAI_API_KEY)


def has_suno():
    """Suno 키가 있으면 True (배경음을 Suno로)."""
    return bool(SUNO_API_KEY)


def openai_client():
    """OpenAI 클라이언트 (필요할 때만 import)."""
    from openai import OpenAI
    return OpenAI(api_key=OPENAI_API_KEY)
