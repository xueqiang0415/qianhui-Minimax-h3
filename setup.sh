#!/usr/bin/env bash
#
# setup.sh —— AutoDL 一键完整部署
#   bash setup.sh           仅环境（ComfyUI + 节点 + 工作流），不下载模型
#   bash setup.sh --models  环境 + 下载全部模型（约 40G，耗时较长）
#   bash setup.sh --all     环境 + 模型 + 启动服务（6006）
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"

echo "========== [1/4] ComfyUI =========="
bash scripts/install_comfyui.sh

echo "========== [2/4] 自定义节点 + 工作流 =========="
bash scripts/setup_autodl.sh

if [[ "$*" == *--models* || "$*" == *--all* ]]; then
  echo "========== [3/4] 下载模型（hf-mirror） =========="
  bash scripts/download_models.sh
fi

if [[ "$*" == *--all* ]]; then
  echo "========== [4/4] 启动 ComfyUI（端口 6006） =========="
  bash scripts/start_comfyui.sh
fi

echo
echo "部署完成。下一步："
echo "  - 启动服务:  bash scripts/start_comfyui.sh"
echo "  - 浏览器打开 AutoDL 控制台生成的自定义服务地址，拖入 workflows/ 下的 JSON 即可生成"
