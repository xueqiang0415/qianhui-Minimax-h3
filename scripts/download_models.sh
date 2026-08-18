#!/usr/bin/env bash
#
# download_models.sh —— 下载 MiniMax H3 ComfyUI 模型（AutoDL 目录约定）
#
# AutoDL 网络加速：默认走 hf-mirror.com（国内可直连），
# 需要直连 huggingface.co 时：  HF_ENDPOINT=https://huggingface.co ./download_models.sh
#
# 目录约定（与本仓库工作流一致）：
#   models/diffusion_models/MiniMax/   UNet
#   models/vae/MiniMax/                Video/ Audio VAE
#   models/text_encoders/              Qwen3-VL-32B CLIP（根目录）
#   models/loras/                      Turbo LoRA（根目录）
set -euo pipefail

COMFYUI_DIR="${COMFYUI_DIR:-/root/ComfyUI}"
if [ ! -d "$COMFYUI_DIR" ]; then
  echo "[!] 未找到 ComfyUI 目录: $COMFYUI_DIR"
  echo "    请设置 COMFYUI_DIR 指向 ComfyUI 根目录后重试。"
  exit 1
fi
MODELS="$COMFYUI_DIR/models"
HF_ENDPOINT="${HF_ENDPOINT:-https://hf-mirror.com}"
HF="Comfy-Org/MiniMax-H3"
HF_LORA="lightx2v/Minimax-h3-Turbo"

mkdir -p "$MODELS/diffusion_models/MiniMax" \
         "$MODELS/vae/MiniMax" \
         "$MODELS/text_encoders" \
         "$MODELS/loras"

download() {  # url 目标文件
  local url="$1" out="$2"
  echo "==> $out"
  if [ -s "$out" ]; then
    echo "    已存在，跳过（如需重下请先删除该文件）。"
    return 0
  fi
  wget -c --timeout=60 --tries=3 -O "$out" "$url"
  if [ ! -s "$out" ]; then
    echo "[!] 下载失败: $url"
    exit 1
  fi
}

echo "模型根目录: $MODELS"
echo "HF 镜像: $HF_ENDPOINT"
echo

download "$HF_ENDPOINT/$HF/resolve/main/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors" \
         "$MODELS/diffusion_models/MiniMax/minimax_h3_fl2va_pruned_int8_convrot.safetensors"

download "$HF_ENDPOINT/$HF/resolve/main/text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors" \
         "$MODELS/text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors"

download "$HF_ENDPOINT/$HF/resolve/main/vae/minimax_h3_video_vae_fp16.safetensors" \
         "$MODELS/vae/MiniMax/minimax_h3_video_vae_fp16.safetensors"

download "$HF_ENDPOINT/$HF/resolve/main/vae/minimax_h3_audio_vae_fp32.safetensors" \
         "$MODELS/vae/MiniMax/minimax_h3_audio_vae_fp32.safetensors"

download "$HF_ENDPOINT/$HF_LORA/resolve/main/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors" \
         "$MODELS/loras/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors"

echo
echo "全部完成。当前模型布局："
find "$MODELS" -maxdepth 2 -type d \( -name MiniMax -o -name text_encoders -o -name loras -o -name diffusion_models -o -name vae \) -print
ls -lh "$MODELS/diffusion_models/MiniMax" "$MODELS/vae/MiniMax" "$MODELS/text_encoders" "$MODELS/loras"
