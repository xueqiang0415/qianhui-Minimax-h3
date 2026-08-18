# 模型清单与下载地址

来源：官方 ComfyUI 重打包仓库
[Comfy-Org/MiniMax-H3](https://huggingface.co/Comfy-Org/MiniMax-H3)
和 Turbo LoRA 仓库
[lightx2v/Minimax-h3-Turbo](https://huggingface.co/lightx2v/Minimax-h3-Turbo)。
国内加速镜像：`https://hf-mirror.com`（`download_models.sh` 默认使用）。

| 文件 | 目标位置（AutoDL） | 下载地址 | 说明 |
|---|---|---|---|
| `minimax_h3_fl2va_pruned_int8_convrot.safetensors` | `models/diffusion_models/MiniMax/` | [HF](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors) | FL2VA 剪枝 INT8 UNet（约 20.9G） |
| `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` | `models/text_encoders/` | [HF](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main/text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors) | Qwen3-VL-32B 文本编码器（NVFP4，无需 Blackwell） |
| `minimax_h3_video_vae_fp16.safetensors` | `models/vae/MiniMax/` | [HF](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main/vae/minimax_h3_video_vae_fp16.safetensors) | 视频 VAE |
| `minimax_h3_audio_vae_fp32.safetensors` | `models/vae/MiniMax/` | [HF](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main/vae/minimax_h3_audio_vae_fp32.safetensors) | 音频 VAE（32kHz 立体声） |
| `minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors` | `models/loras/` | [HF](https://huggingface.co/lightx2v/Minimax-h3-Turbo/resolve/main/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors) | 官方 8 步 Turbo LoRA（默认加速） |

可选（非本仓库默认）：

| 文件 | 说明 |
|---|---|
| `minimax_h3_ref2va_pruned_int8_convrot.safetensors` | Ref2VA 专用 UNet（原版 63 工作流用） |
| `minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors` | Ref2VA 4 步 LoRA |
| `minimax_h3_fl2v_turbo_4step_v1.0_768p_comfyui_bf16.safetensors` | FL2VA 4 步 768p LoRA |

社区常用网盘（作者原始分发，速度可能更快）：

- 机智罗模型总仓库：https://pan.quark.cn/s/6ec0a5f56d08
- 机智罗工作流仓库：https://pan.quark.cn/s/65b5abcb7879

> 具体体积以下载页为准；如用网盘版本，注意文件名/格式需与工作流一致。
