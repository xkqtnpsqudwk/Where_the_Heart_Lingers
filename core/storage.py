"""감정 기록을 JSON 파일에 저장하고 불러온다 (갤러리용)."""
import os
import json

RECORDS_FILE = "data/records.json"


def load_records():
    """저장된 기록 목록(list) 반환. 없으면 빈 리스트."""
    if not os.path.exists(RECORDS_FILE):
        return []
    with open(RECORDS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_record(record):
    """기록 하나(dict)를 맨 앞(최신)에 추가하여 저장."""
    records = load_records()
    records.insert(0, record)  # 최신순
    os.makedirs(os.path.dirname(RECORDS_FILE), exist_ok=True)
    with open(RECORDS_FILE, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)
