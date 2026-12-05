# 主渲染 · HyperFrames 串行执行

## 渲染入口

模块 04 提供 `render_serial.sh` 和起始 HTML。实际项目先将镜头编译为 HyperFrames composition，再调用 CLI。8 GB 内存环境按单条串行、2D 优先。包内命令依赖 Node / npx，并通过模块脚本调用 HyperFrames；输出进入门 B 验证。

## 上游材料

[HyperFrames](https://github.com/heygen-com/hyperframes) 与 [HyperFrames Launches](https://github.com/heygen-com/hyperframes-launches) 是部署包标注的渲染工程来源。剪映草稿有关入口在上游清单中另列。这里的起始组合供验证配置使用。

## RENDER-01 · 按项目画幅和帧率准备组合

层级：渲染 → 执行策略
- 达标标准：目标成片为 60 fps。8 GB 环境单条串行，并以 2D 组合为主。
- 雷区/例外：脚本文件名中的 60fps 不构成实测。以产物时间戳和验证门 B 为准。
- 依据：架构图 · 主渲染器；部署包 · 模块 04
- 优先级：必查
