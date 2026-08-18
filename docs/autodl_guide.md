# AutoDL 从零部署指南

本文按 AutoDL 平台的实际使用方式编写（2026-08-16 在 RTX 5090 32G 实例上实测）。

## 1. 租实例

1. 在 [AutoDL 控制台](https://www.autodl.com/) 租一台 GPU 实例。
   - 已实测：**RTX 5090 32G**，ComfyUI 0.30 镜像。
   - 镜像选择带 **ComfyUI** 的 PyTorch 镜像（或任意 PyTorch 镜像 + 手动装 ComfyUI）。
   - 系统盘 ≥ 60G，数据盘建议 ≥ 80G（模型合计约 40G）。
2. 实例开机后，控制台会给出 SSH 连接信息：
   `ssh -p <端口> root@connect.<地域>.seetacloud.com`，密码在控制台显示。

## 2. 拉取本仓库并一键部署

```bash
cd /root
git clone https://github.com/<你的账号>/MiniMax-H3-ComfyUI-AutoDL.git
cd MiniMax-H3-ComfyUI-AutoDL
bash setup.sh --all               # 完整部署：ComfyUI + 节点 + 模型 + 启动
```

`setup.sh` 依次执行：

1. `install_comfyui.sh`：检测/克隆 ComfyUI（≥0.30）、安装 Python 依赖、补 ffmpeg 与 PyTorch（裸镜像才装）；
2. `setup_autodl.sh`：安装自定义节点 + 复制工作流；
3. `download_models.sh`：下载全部模型（约 40G，hf-mirror）；
4. `start_comfyui.sh`：以 6006 端口启动。

只想装环境不下模型：`bash setup.sh`；分步执行见 README。

自定义节点（`setup_autodl.sh` 自动安装）：

- `ComfyUI-VideoHelperSuite`（VHS_VideoCombine 合流输出、LoadVideo）
- `ComfyUI-KJNodes`（SageAttention 补丁，EXPT8 加速版需要）
- `comfyui-minimax-h3-audio-T8`（EXPT8 多速率采样器，EXPT8 加速版需要）

GitHub 直连慢/失败时会自动回退 `ghproxy.link` 加速。模型走 `hf-mirror.com`。

模型不在 GitHub 仓库里（体积与许可原因），由 `download_models.sh` 从
HuggingFace / hf-mirror 下载到 AutoDL 约定目录，文件清单见
[model_files.md](model_files.md)。

## 3. 启动 ComfyUI（自定义服务）

```bash
bash scripts/start_comfyui.sh   # 默认监听 0.0.0.0:6006
```

然后在 AutoDL 控制台 → 实例 →「自定义服务」：

- 服务端口填 **6006**（保持后台运行，可用 `nohup` 或 tmux/screen 挂起）
- 稍等片刻控制台会出现访问地址 `https://<主机>.seetacloud.com:<端口>`

> 实例**空闲会自动休眠**，长时间不用 6006 端口会挂起；生成前先到控制台「开机」。

## 4. 使用工作流

浏览器打开 ComfyUI 地址，把 `workflows/autodl_ref2va_multiref_8step_standard.json`
拖进画布：

1. 在左侧 4 个 `LoadImage` 里选参考图（人物/场景/细节），2 个 `LoadAudio` 里选音色参考；
2. 在 `PrimitiveStringMultiline` 里写六段式提示词（见 README「提示词写法」）；
3. 点 Queue。输出在 `ComfyUI/output/视频/MiniMax-H3/` 下。

### 程序化提交（API）

```bash
python scripts/submit_workflow.py \
  --url https://<主机>.seetacloud.com:<端口> \
  --workflow workflows/autodl_ref2va_multiref_8step_api.json \
  --prompt "你的提示词"
```

注意：提交时外层包 `{"prompt": <工作流字典>}`，不要双重包装，否则会报
`missing_node_type`。

## 5. 常见问题

| 现象 | 原因与处理 |
|---|---|
| 提交 400 `missing_node_type` | 缺节点：跑一次 `setup_autodl.sh`；或确认提交体是 `{"prompt": ...}` 且未双重包装 |
| `MiniMaxH3ReferenceToVideo` 找不到 | ComfyUI < 0.30，`cd /root/ComfyUI && git pull` 升级 |
| `VAEDecodeAudio` 报输入名错误 | H3 节点的音频 VAE 输入名是 `vae`（不是 `audio_vae`），本仓库已按此构建 |
| SageAttention 出灰噪/显存崩溃 | 保持 sage 相关包版本与 KJNodes 要求一致；SM89/SM90 已知问题可改用**标准版工作流** |
| 下载模型慢 | 默认已走 hf-mirror；仍慢可改用内网/夸克网盘（见 docs/model_files.md） |
| 画面烧字幕/水印 | 低分辨率下 H3 常见；提高分辨率或后期消除，属出片质量问题而非环境问题 |

## 6. 换集群（仙宫云等）

仙宫云等 URL 直连实例的模型目录前缀是 `MiniMax-H3/`（LoRA 同目录），
与本仓库的 AutoDL 布局（`MiniMax/` + LoRA 根目录）不同。切集群时运行：

```bash
python tools/build_workflows.py --model-prefix MiniMax-H3 --lora-prefix MiniMax-H3
```

重新生成的工作流会覆盖 `workflows/` 下三个文件。
