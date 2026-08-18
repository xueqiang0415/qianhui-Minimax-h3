# 原版 63 工作流（对照参考）

`63-MiniMax-H3-ref2va-多参生音视频-V2-机智罗原版.json` 是社区流传的
「63-MiniMax-H3 ref2va 多参生音视频 V2」工作流原版（作者：机智罗 / XB_ToolBox）。

⚠️ 该版本依赖 XB_ToolBox 全家桶（`XB_llamaModelLoader`、`XB_llamaInstruct`、
`XB_llamaMiniMaxRef2va`、`XB_HailuoH3VideoParams` 等）与 Ref2VA + lightx2v
4 步加速，AutoDL 上直接提交会报 `missing_node_type`。

本仓库实际使用的工作流是它在 AutoDL 环境下的现代化改造版
（FL2VA + 官方 8 步 Turbo LoRA、去 XB 依赖、AutoDL 目录布局），
改动明细见 [docs/changelog_63.md](../../docs/changelog_63.md)。
