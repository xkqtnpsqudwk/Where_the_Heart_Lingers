"""이미지 생성.

OpenAI 키가 있으면 DALL·E 3, 없으면 로컬 SDXL-Turbo.
무거운 라이브러리(torch/diffusers)는 로컬을 쓸 때만 import 한다.
"""
import os
import uuid


# ───────────────────── OpenAI 경로 (DALL·E 3) ─────────────────────
def generate_image_openai(image_prompt, save_dir="data/images"):
    import requests

    from ai import config

    os.makedirs(save_dir, exist_ok=True)
    client = config.openai_client()
    result = client.images.generate(
        model="dall-e-3",
        prompt=image_prompt,
        size="1024x1024",
        quality="standard",
        n=1,
    )
    url = result.data[0].url
    img_bytes = requests.get(url, timeout=60).content  # URL은 ~1시간 후 만료 → 즉시 저장
    path = os.path.join(save_dir, f"{uuid.uuid4().hex}.png")
    with open(path, "wb") as f:
        f.write(img_bytes)
    return path


# ───────────────────── 로컬 경로 (SDXL-Turbo) ─────────────────────
LOCAL_MODEL_ID = "stabilityai/sdxl-turbo"


def load_local_pipeline(model_id=LOCAL_MODEL_ID):
    """SD 파이프라인을 1회 로드해서 반환 (app.py에서 캐싱)."""
    import torch
    from diffusers import AutoPipelineForText2Image

    pipe = AutoPipelineForText2Image.from_pretrained(
        model_id, torch_dtype=torch.float16, variant="fp16",
    )
    if torch.cuda.is_available():
        pipe.enable_model_cpu_offload()   # 8GB VRAM에서 LLM과 공존
    else:
        pipe = pipe.to("cpu")             # GPU 없으면 CPU (매우 느림)
    return pipe


def generate_image_local(pipe, image_prompt, save_dir="data/images"):
    os.makedirs(save_dir, exist_ok=True)
    image = pipe(
        prompt=image_prompt,
        num_inference_steps=4,   # Turbo는 1~4면 충분
        guidance_scale=0.0,      # Turbo는 CFG 미사용
    ).images[0]
    path = os.path.join(save_dir, f"{uuid.uuid4().hex}.png")
    image.save(path)
    return path
