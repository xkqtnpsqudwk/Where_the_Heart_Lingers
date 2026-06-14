"""로컬 이미지 생성(SDXL-Turbo) 단독 검증.
   최초 실행 시 모델(~7GB) 자동 다운로드. 사용: python test_image.py"""
import torch

from ai.image_ai import load_local_pipeline, generate_image_local

print("CUDA 사용 가능:", torch.cuda.is_available())
if torch.cuda.is_available():
    print("GPU:", torch.cuda.get_device_name(0))

print("파이프라인 로딩 중...")
pipe = load_local_pipeline()

print("이미지 생성 중...")
path = generate_image_local(
    pipe,
    "a quiet rainy alley at night, soft teal streetlights, "
    "lonely melancholic mood, impressionist oil painting",
)
print("저장됨:", path)
