# AutoDL 镜像交付指南（用户开机即用）

目标：把「ComfyUI + MiniMax H3 工作流 + 全部模型」打包成 AutoDL 镜像，
共享给用户后，对方租用新实例时直接选这个镜像，**开机 → 启动服务 → 开干**，
不需要再装任何东西。

## 原理（AutoDL 官方机制）

- AutoDL 的「保存镜像」保存的是**实例的整个系统盘**；
- 保存后可在「镜像」菜单看到，能**共享给指定用户**（按对方用户 ID）；
- 对方租新实例时在镜像一栏选「我的镜像 / 共享给我的镜像」即可恢复全部环境；
- 数据盘（`/root/autodl-tmp`）**不包含在镜像里**，所以模型和 ComfyUI
  必须放在系统盘（默认 `/root/ComfyUI`，本仓库脚本的默认路径）。

> AutoDL 官方不支持公开镜像市场发布；对外交付用「共享镜像」或
> GitHub 仓库 + `setup.sh --all` 两种方式即可。

## 步骤 A：在实例上完成部署（一次性）

```bash
cd /root
git clone https://github.com/xueqiang0415/qianhui-Minimax-h3.git
cd qianhui-Minimax-h3
bash setup.sh --all      # 装 ComfyUI（如缺）+ 节点 + 模型 + 启动 6006
```

开始前先确认系统盘容量够放模型（约 40G）：

```bash
df -h /root
```

如果系统盘偏小，先在租用页面「重装/更换配置」时加大系统盘，或删除无关大文件，
再执行下载；模型全部在 `/root/ComfyUI/models` 下，保存镜像时会被一起带走。

## 步骤 B：验证可用

1. 启动服务：`bash scripts/start_comfyui.sh`（或已由 `--all` 启动）；
2. AutoDL 控制台 → 实例 → 「自定义服务」端口填 **6006**；
3. 浏览器打开生成的 `https://<主机>.seetacloud.com:<端口>`；
4. 拖入 `workflows/autodl_ref2va_multiref_8step_standard.json`，
   填参考图与台词，跑通一段 10s 视频再保存镜像。

## 步骤 C：保存并共享镜像

1. **关机**（必须）；
2. 实例操作 → 更多 → **保存镜像** → 命名，例如 `MiniMax-H3-ComfyUI-8step`；
3. 「镜像」菜单里找到该镜像 → **共享** → 填入对方用户 ID
   （对方用户 ID 在对方页头用户名下拉菜单里）；
4. 对方租用新实例时：算力市场选 GPU → 镜像选「我的镜像 / 共享」→
   找到这个镜像 → 创建实例。

## 步骤 D：用户开机即用

用户拿到实例后只需三步：

```bash
bash /root/qianhui-Minimax-h3/scripts/start_comfyui.sh
```

然后在 AutoDL 控制台「自定义服务」把 6006 端口打开，浏览器访问生成的地址，
拖入工作流 JSON 即可生成，无需安装任何依赖。

## 常见坑

| 坑 | 处理 |
|---|---|
| 保存的镜像里没有模型 | 模型必须放系统盘 `/root/ComfyUI/models`；`/root/autodl-tmp` 不会进镜像 |
| 镜像很大、保存慢 | 正常，约 40G+；保存期间实例保持关机状态 |
| 共享后对方看不到 | 确认用的是对方用户 ID（不是用户名），且对方在「镜像」页查看 |
| 对方实例开机后端口打不开 | 让其在控制台「自定义服务」确认 6006 已开启；实例空闲会休眠需唤醒 |
| 对方换 GPU 型号 | 同架构（N 卡）镜像可直接用；5090/4090 等 Blackwell/Ampere 均支持 |
