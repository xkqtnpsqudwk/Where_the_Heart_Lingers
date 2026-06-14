"""로컬 Stable Diffusion(SDXL-Turbo)으로 이미지를 생성한다.

- 8GB VRAM에서 LLM(Ollama)과 함께 쓰기 위해 model_cpu_offload 사용
  (모델을 평소엔 CPU RAM에 두고, 생성할 때만 필요한 부분을 GPU로 올림)
- SDXL-Turbo: 1~4 스텝, guidance_scale=0 으로 빠르게 생성
"""
import os
import uuid

import torch
from diffusers import AutoPipelineForText2Image

MODEL_ID = "stabilityai/sdxl-turbo"


def load_pipeline(model_id=MODEL_ID):
    """SD 파이프라인을 1회 로드해서 반환 (app.py에서 캐싱)."""
    pipe = AutoPipelineForText2Image.from_pretrained(
        model_id,
        torch_dtype=torch.float16,
        variant="fp16",
    )
    if torch.cuda.is_available():
        pipe.enable_model_cpu_offload()   # VRAM 절약 (8GB에서 LLM과 공존)
    else:
        pipe = pipe.to("cpu")             # GPU 없으면 CPU (매우 느림)
    return pipe


def generate_image(pipe, image_prompt, save_dir="data/images"):
    """이미지 프롬프트 → 생성된 PNG 파일 경로 반환."""
    os.makedirs(save_dir, exist_ok=True)
    image = pipe(
        prompt=image_prompt,
        num_inference_steps=4,   # Turbo는 1~4면 충분
        guidance_scale=0.0,      # Turbo는 CFG 미사용
    ).images[0]
    path = os.path.join(save_dir, f"{uuid.uuid4().hex}.png")
    image.save(path)
    return path
