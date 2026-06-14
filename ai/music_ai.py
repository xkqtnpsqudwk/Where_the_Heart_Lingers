"""감정 카테고리를 무료 배경음 파일에 매핑한다.

assets/music/ 폴더에 아래 8개 mp3를 넣어주세요.
(자세한 안내: assets/music/README.md)
나중에 진짜 AI 음악 생성(MusicGen)으로 바꾸려면 이 파일만 교체하면 된다."""
import os

EMOTION_TO_MUSIC = {
    "평온": "assets/music/calm.mp3",
    "기쁨": "assets/music/joy.mp3",
    "설렘": "assets/music/flutter.mp3",
    "그리움": "assets/music/longing.mp3",
    "슬픔": "assets/music/sad.mp3",
    "불안": "assets/music/anxious.mp3",
    "분노": "assets/music/anger.mp3",
    "공허": "assets/music/empty.mp3",
}


def get_music_for_emotion(emotion):
    """감정 → 배경음 파일 경로. 파일이 없으면 None(재생 생략)."""
    path = EMOTION_TO_MUSIC.get(emotion, "assets/music/calm.mp3")
    return path if os.path.exists(path) else None
