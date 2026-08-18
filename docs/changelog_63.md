# 相对「63-MiniMax-H3 ref2va 多参生音视频 V2」的改动

原版工作流（`workflows/original/`，作者机智罗）依赖 XB_ToolBox 全家桶与
Ref2VA + lightx2v 4 步加速。在 AutoDL 上直接提交会因缺少节点报
`missing_node_type`，且 2026-08-16 实测其画质组合已被 FL2VA + 官方 8 步 LoRA
取代（噪点多 39%、闪烁多 34%、更油腻）。本仓库按以下原则重做：

## 结构改动

| 原版 | 本仓库 | 原因 |
|---|---|---|
| `XB_llamaModelLoader` / `XB_llamaInstruct` / `XB_llamaParameters` / `XB_llamaMiniMaxRef2va` | 删除，提示词由 `PrimitiveStringMultiline` 直接喂给生成节点 | AutoDL 未装 XB 套件 → 提交 400；且规则文本在提示词结尾会被模型当台词念出 |
| `XB_HailuoH3VideoParams` / `XB_BatchImages` / `XB_VideoLoader` | `MiniMaxH3ReferenceToVideo` 直接给 width/height/length；参考素材用标准 `LoadImage`/`LoadAudio`/`LoadVideo` | 去掉 XB 依赖，槽位按 H3 官方节点动态分配 |
| `XB_VAEDecode` | 标准 `VAEDecode` | AutoDL 无 XB 节点；标准节点即可解出视频 |
| `MiniMax-H3\` 模型前缀 | `MiniMax\`（UNet/VAE），LoRA/CLIP 根目录 | AutoDL 目录约定（仙宫云才是 `MiniMax-H3`） |
| `minimax_h3_ref2va_pruned_int8_convrot` + lightx2v 4 步 LoRA | `minimax_h3_fl2va_pruned_int8_convrot` + 官方 8 步 Turbo LoRA（strength 1.0） | 2026-08-16 实测画质与速度综合最优 |
| 50 步（默认） | 8 步（音视频各 8） | 配合 8 步 LoRA；EXPT8 版 shift 12/3 |
| `VHS_VideoCombine` 输出目录 | `视频/MiniMax-H3/AutoDL-8step` | 与 AutoDL 环境一致的输出位置 |

## 参数（已固化）

- `ref_image_size = match`
- `length = 时长(秒) × 24 + 3`（H3 帧数必须为 17n+5）
- 采样 `res_multistep` / 调度 `simple`
- EXPT8 加速版：`video_steps=8`、`audio_steps=8`、`shift_video=12`、`shift_audio=3`

## 三个工作流文件怎么选

- `*_standard.json`：只依赖 ComfyUI 核心 + VideoHelperSuite，最稳，推荐默认使用。
- `*_expt8.json`：额外需要 KJNodes（Sage 补丁）+ T8 采样器，视频/音频步数可分开调。
- `*_api.json`：给程序化流水线（如 H3Studio 云端生成）POST /prompt 用，
  与 `tools/build_workflows.py` 的生成逻辑一一对应。

## 提示词要点（沿用项目铁律）

- 六段纯净结构：`subject_definitions / summary / retention_analysis /
  detailed_description / overall_soundscape / non_diegetic_music`；
- 台词 `<d>[Chinese] 原文</d>` 自然内嵌，说话标 `lip-synced`；
- 参考槽按 `<Picture N>` / `<Audio N>` / `<Video N>` 顺序引用；
- 锁定画面人数、站位、坐/站状态，禁止凭空出现/消失/瞬移；
- 台词随镜开始、停在镜内；无台词镜头保持静默。
