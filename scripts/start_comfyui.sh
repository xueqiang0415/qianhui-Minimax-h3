#!/usr/bin/env bash
#
# start_comfyui.sh —— 以 AutoDL 自定义服务方式启动 ComfyUI
#   AutoDL 控制台「自定义服务」端口填 6006，即可获得
#   https://<主机>.seetacloud.com:<端口> 公网访问地址。
set -euo pipefail

COMFYUI_DIR="${COMFYUI_DIR:-/root/ComfyUI}"
PORT="${PORT:-6006}"

cd "$COMFYUI_DIR"
echo "启动 ComfyUI（监听 0.0.0.0:$PORT）..."
exec python main.py --listen 0.0.0.0 --port "$PORT" --disable-auto-launch "$@"
