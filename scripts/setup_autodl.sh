#!/usr/bin/env bash
#
# setup_autodl.sh —— AutoDL 一键环境准备
#   1. 检查 ComfyUI 版本（要求 >= 0.30）
#   2. 安装缺失的自定义节点（VideoHelperSuite / KJNodes / T8 采样器）
#   3. 把本仓库工作流复制进 ComfyUI/user/default/workflows/
#   4. 提示下一步（下载模型、启动服务）
#
# GitHub 克隆失败时自动回退 ghproxy 加速。
set -euo pipefail

COMFYUI_DIR="${COMFYUI_DIR:-/root/ComfyUI}"
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [ ! -d "$COMFYUI_DIR" ]; then
  echo "[!] 未找到 ComfyUI: $COMFYUI_DIR"
  echo "    请设置 COMFYUI_DIR=/path/to/ComfyUI 后重试。"
  exit 1
fi
echo "ComfyUI 目录: $COMFYUI_DIR"

# ---- 1. 版本检查（0.30+ 才内置 MiniMaxH3ReferenceToVideo / VAEDecodeAudio）----
VERSION_FILE="$COMFYUI_DIR/comfyui_version.py"
if [ -f "$VERSION_FILE" ]; then
  VER="$(grep -oP "__version__\s*=\s*[\"']\K[^\"']+" "$VERSION_FILE" | head -1 || true)"
fi
echo "ComfyUI 版本: ${VER:-未知（请确认 >= 0.30）}"

# ---- 2. 自定义节点 ----
NODES="$COMFYUI_DIR/custom_nodes"
mkdir -p "$NODES"

clone_gh() {  # repo 短名（owner/name）
  local repo="$1"
  if [ -d "$NODES/$(basename "$repo")" ]; then
    echo "  [已有] $repo"
    return 0
  fi
  echo "  [安装] $repo ..."
  if ! git clone --depth 1 "https://github.com/$repo.git" "$NODES/$(basename "$repo")" 2>/dev/null; then
    echo "  直连失败，尝试 ghproxy 加速 ..."
    git clone --depth 1 "https://ghproxy.link/https://github.com/$repo.git" "$NODES/$(basename "$repo")"
  fi
}

echo "== 自定义节点 =="
# VHS_VideoCombine / LoadVideo
clone_gh "Kosinkadink/ComfyUI-VideoHelperSuite"
# MiniMaxH3MemoryEfficientSageAttentionPatch
clone_gh "kijai/ComfyUI-KJNodes"
# MiniMaxH3MultiRateSamplerEXPT8（EXPT8 多速率采样器，仅加速版工作流需要）
clone_gh "T8mars/comfyui-minimax-h3-audio-T8"

for d in "$NODES"/*/; do
  if [ -f "$d/requirements.txt" ]; then
    echo "  [pip] $(basename "$d")"
    pip install -r "$d/requirements.txt" >/dev/null
  fi
done

# ---- 3. 复制工作流 ----
echo "== 复制工作流 =="
WF_DIR="$COMFYUI_DIR/user/default/workflows"
mkdir -p "$WF_DIR"
cp -f "$REPO_DIR"/workflows/autodl_ref2va_multiref_8step_*.json "$WF_DIR/"
ls -1 "$WF_DIR"/autodl_ref2va_multiref_8step_*.json

echo
echo "环境准备完成。下一步："
echo "  1) 下载模型:  ./scripts/download_models.sh"
echo "  2) 启动服务:  ./scripts/start_comfyui.sh   (AutoDL 自定义服务端口 6006)"
