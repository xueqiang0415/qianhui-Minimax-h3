# MiniMax H3 ComfyUI · AutoDL 镜像仓库

MiniMax H3（Hailuo 3.0）多参考「文/图/音 → 视频+原生立体声」ComfyUI 工作流，
按 **AutoDL 算力云**的目录与节点约定重新打包，可直接在 AutoDL 实例上跑。

本仓库是 [MiniMaxH3ComfyUI/MiniMax-H3-ComfyUI](https://github.com/MiniMaxH3ComfyUI/MiniMax-H3-ComfyUI)
生态的 AutoDL 适配镜像；工作流主体源自社区广泛流传的
「63-MiniMax-H3 ref2va 多参生音视频 V2」工作流（作者：机智罗 / XB_ToolBox），
按 2026-08-16 实测固化的参数重新整理：**FL2VA pruned INT8 + 官方 8 步 Turbo LoRA**、
音视频各 8 步、`ref_image_size=match`、shift 12/3、去除 XB_llama 依赖。

> RTX 5090 32G / ComfyUI 0.30+ 实测可用。默认 1280×720、10s（约 243 帧）。

---

## 仓库结构

```
├── setup.sh                         一键完整部署（ComfyUI + 节点 + 模型 + 启动）
├── workflows/
│   ├── autodl_ref2va_multiref_8step_standard.json   标准版：核心节点 + VHS（推荐，AutoDL 装了节点就能跑）
│   ├── autodl_ref2va_multiref_8step_expt8.json      加速版：SageAttention + EXPT8 多速率采样（8v8a / shift 12-3）
│   ├── autodl_ref2va_multiref_8step_api.json        API 格式：POST /prompt 程序化提交（H3Studio 流水线同构）
│   └── original/                                    原版 63 工作流（机智罗，含 XB 节点，仅作对照）
├── scripts/
│   ├── install_comfyui.sh  安装/检测 ComfyUI + ffmpeg + PyTorch
│   ├── download_models.sh   下载模型（hf-mirror 加速，AutoDL 目录布局）
│   ├── setup_autodl.sh      一键装自定义节点 + 复制工作流
│   ├── start_comfyui.sh     以 6006 端口启动（AutoDL 自定义服务）
│   └── submit_workflow.py   API 提交示例
├── tools/build_workflows.py 工作流生成器（改模型路径/步数后重新生成）
└── docs/
    ├── autodl_guide.md      AutoDL 从零部署指南
    ├── autodl_image_guide.md AutoDL 镜像交付指南（保存/共享镜像，用户开机即用）
    ├── model_files.md       模型清单与下载地址
    └── changelog_63.md      相对原版 63 工作流的改动说明
```

## 快速开始（AutoDL）

在实例终端执行（或直接 `bash` 本仓库脚本）：

```bash
git clone https://github.com/<你的账号>/MiniMax-H3-ComfyUI-AutoDL.git
cd MiniMax-H3-ComfyUI-AutoDL
bash setup.sh --all               # 一条命令：装 ComfyUI + 节点 + 下模型 + 启动 6006
```

也可以分步执行：

```bash
bash setup.sh                     # 只装环境（ComfyUI + 节点 + 工作流）
bash scripts/download_models.sh   # 单独下模型（约 40 GB，走 hf-mirror）
bash scripts/start_comfyui.sh     # 启动服务（自定义服务端口 6006）
```

启动后在 AutoDL 控制台把 **自定义服务端口设为 6006**，浏览器打开
`https://<主机>.seetacloud.com:<端口>`，把 `workflows/autodl_ref2va_multiref_8step_standard.json`
拖进画布，填好参考图和台词后即可生成。

想交付给其他用户（对方开机即用、零安装）？按
[docs/autodl_image_guide.md](docs/autodl_image_guide.md) 把配置好的实例
保存为 AutoDL 镜像并共享即可。

## 完整依赖清单

| 组件 | 说明 | 安装方式 |
|---|---|---|
| ComfyUI（≥ 0.30） | 工作流运行本体，H3 节点已内置 | `install_comfyui.sh` 自动克隆安装 |
| Python 3.10+ / PyTorch(CUDA) / ffmpeg | 基础运行环境 | 脚本自动检测/安装；AutoDL 镜像自带 |
| 自定义节点 | VideoHelperSuite、KJNodes、T8 采样器 | `setup_autodl.sh` 自动克隆安装 |
| MiniMax H3 模型（约 40 GB，5 个文件） | FL2VA UNet、Qwen3-VL CLIP、视频/音频 VAE、8 步 Turbo LoRA | `download_models.sh` 从 hf-mirror 下载 |
| 工作流 JSON | 三个版本（标准/EXPT8/API） | 仓库内已带，`setup_autodl.sh` 自动复制 |

> GitHub 有单文件与仓库体积限制，**模型权重不放进仓库**（也违反 MiniMax H3
> 社区许可的分发约定）；仓库提供的是完整的一键下载脚本，来源与地址见
> [docs/model_files.md](docs/model_files.md)。

## 模型目录约定（AutoDL）

```
ComfyUI/models/
├── diffusion_models/MiniMax/minimax_h3_fl2va_pruned_int8_convrot.safetensors
├── vae/MiniMax/minimax_h3_video_vae_fp16.safetensors
├── vae/MiniMax/minimax_h3_audio_vae_fp32.safetensors
├── text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors
└── loras/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors
```

> 与仙宫云（`MiniMax-H3/` 前缀）不同：AutoDL 的 UNet/VAE 放在 `MiniMax/` 子目录，
> LoRA 和 CLIP 放在各自目录根下。改集群时用 `tools/build_workflows.py` 重新生成。

## 节点依赖

| 节点 | 来源 | 说明 |
|---|---|---|
| `MiniMaxH3ReferenceToVideo` / `VAEDecodeAudio` | ComfyUI 核心（≥0.30） | 官方内置 |
| `VHS_VideoCombine` / `LoadVideo` | [Kosinkadink/ComfyUI-VideoHelperSuite](https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite) | 合流输出 |
| `MiniMaxH3MemoryEfficientSageAttentionPatch` | [kijai/ComfyUI-KJNodes](https://github.com/kijai/ComfyUI-KJNodes) | 仅 EXPT8 加速版 |
| `MiniMaxH3MultiRateSamplerEXPT8` | [T8mars/comfyui-minimax-h3-audio-T8](https://github.com/T8mars/comfyui-minimax-h3-audio-T8) | 仅 EXPT8 加速版 |

标准版只需要 ComfyUI 核心 + VideoHelperSuite；`setup_autodl.sh` 会把上面全部装好。

## 生成参数（已固化）

- 模型：`minimax_h3_fl2va_pruned_int8_convrot`（FL2VA）
- 加速：`minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16`，强度 1.0
- 步数：标准版 8 步（音视频同）；EXPT8 版 video 8 / audio 8，shift 12/3
- 采样：`res_multistep` / `simple`；`ref_image_size=match`；`length = 时长×24+3`
- 输出：24fps H.264 MP4（视频 + 原生音频）

## 提示词写法（要点）

六段式结构（英文描述 + 中文台词标签），台词用 `<d>[Chinese] ...</d>` 内嵌，
参考槽用 `<Picture N>` / `<Audio N>` / `<Video N>` 按连接顺序引用；说话段写明
`lip-synced`，并锁定画面人数/站位/坐站状态。仓库工作流自带示例提示词。

## 许可与致谢

- 本仓库代码：Boost Software License 1.0（见 [LICENSE](LICENSE)）
- 上游封装代码 [MiniMaxH3ComfyUI/MiniMax-H3-ComfyUI](https://github.com/MiniMaxH3ComfyUI/MiniMax-H3-ComfyUI) 为 MIT License
- 模型权重：MiniMax H3 Community License Agreement
- 模型重打包：[Comfy-Org/MiniMax-H3](https://huggingface.co/Comfy-Org/MiniMax-H3)、
  [lightx2v/Minimax-h3-Turbo](https://huggingface.co/lightx2v/Minimax-h3-Turbo)
- 工作流原始作者：机智罗（XB_ToolBox 与 63 工作流）；采样节点：T8mars、kijai
