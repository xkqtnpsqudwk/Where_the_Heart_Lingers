"""이미지 생성(로컬 SDXL-Turbo) 검증.
   처음 실행 시 모델(~7GB)을 자동 다운로드한다. 사용: python test_image.py"""
import torch

from ai.image_ai import load_pipeline, generate_image

print("CUDA 사용 가능:", torch.cuda.is_available())
if torch.cuda.is_available():
    print("GPU:", torch.cuda.get_device_name(0))

print("파이프라인 로딩 중... (최초 1회 모델 다운로드, 수 분 소요)")
pipe = load_pipeline()

print("이미지 생성 중...")
path = generate_image(
    pipe,
    "a quiet rainy alley at night, soft teal streetlights, "
    "lonely melancholic mood, impressionist oil painting",
)
print("저장됨:", path)
