#!/usr/bin/env bash
#
# install_comfyui.sh —— 安装 / 更新 ComfyUI（AutoDL 一键完整部署用）
#   - 没有 ComfyUI：git clone 官方仓库 + 安装依赖
#   - 已有 ComfyUI：检测版本并提示（不强制升级）
#   - 确保 Python 3.10+ 与 ffmpeg 可用
set -euo pipefail

COMFYUI_DIR="${COMFYUI_DIR:-/root/ComfyUI}"
PYTHON="${PYTHON:-python}"

clone_gh() {  # 仓库 URL 目标目录
  local repo="$1" dest="$2"
  echo "==> git clone $repo"
  if ! git clone --depth 1 "$repo" "$dest" 2>/dev/null; then
    echo "    直连失败，尝试 ghproxy 加速 ..."
    git clone --depth 1 "https://ghproxy.link/$repo" "$dest"
  fi
}

# ---- 1. Python 版本 ----
echo "Python: $($PYTHON --version 2>&1)"
if ! $PYTHON -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)"; then
  echo "[!] 需要 Python 3.10+，当前版本过低。请换用带较新 PyTorch 的镜像。"
  exit 1
fi

# ---- 2. ffmpeg（VHS 合流需要）----
if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "==> 安装 ffmpeg"
  (apt-get update -y && apt-get install -y ffmpeg) || \
  (conda install -y -c conda-forge ffmpeg) || \
  echo "[!] ffmpeg 安装失败，请手动安装后重试"
else
  echo "ffmpeg: $(ffmpeg -version 2>&1 | head -1)"
fi

# ---- 3. ComfyUI 本体 ----
if [ -f "$COMFYUI_DIR/main.py" ]; then
  VER=""
  if [ -f "$COMFYUI_DIR/comfyui_version.py" ]; then
    VER="$(grep -oP "__version__\s*=\s*[\"']\K[^\"']+" "$COMFYUI_DIR/comfyui_version.py" | head -1 || true)"
  fi
  echo "ComfyUI 已存在: ${VER:-版本未知}（工作流要求 >= 0.30）"
  echo "如需升级：cd $COMFYUI_DIR && git pull && pip install -r requirements.txt"
else
  echo "==> 安装 ComfyUI 到 $COMFYUI_DIR"
  mkdir -p "$(dirname "$COMFYUI_DIR")"
  clone_gh "https://github.com/comfyanonymous/ComfyUI.git" "$COMFYUI_DIR"
fi

# ---- 4. Python 依赖 ----
echo "==> 安装 ComfyUI 依赖"
$PYTHON -m pip install --upgrade pip >/dev/null
$PYTHON -m pip install -r "$COMFYUI_DIR/requirements.txt"

# ---- 5. PyTorch（AutoDL PyTorch 镜像自带；裸镜像才需要）----
if ! $PYTHON -c "import torch; raise SystemExit(0 if torch.cuda.is_available() else 1)" 2>/dev/null; then
  echo "==> 安装 PyTorch (CUDA 12.4)"
  $PYTHON -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu124
else
  echo "PyTorch: $($PYTHON -c "import torch; print(torch.__version__, 'CUDA', torch.version.cuda)" 2>/dev/null || echo 未检测到)"
fi

echo
echo "ComfyUI 安装完成：$COMFYUI_DIR"
