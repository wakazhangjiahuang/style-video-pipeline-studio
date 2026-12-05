# 阶段 B 全模块一手 GitHub 项目源清单

| 模块子包 | 功能定位 | 一手 GitHub 项目源 |
|---|---|---|
| `01_input_and_asr_alignment.zip` | 毫秒级词时间戳 + 原稿字幕强制对齐 | https://github.com/SYSTRAN/faster-whisper |
| `02_dynamic_shotbook_engine.zip` | 动态分镜校验 + 动效/音效技能 + 122 BPM 闪避 | https://github.com/vibe-motion/skills<br>https://github.com/Vincentwei1021/video-shotcraft<br>https://github.com/pyang5166/gbro-collage-broll |
| `03_local_web_workbench.zip` | Local-First 独立网页交互工作台（`http://127.0.0.1:8787`） | 本项目内置（零外部依赖 Python stdlib） |
| `04_hyperframes_renderer.zip` | 跨平台 60fps 确定性渲染主引擎（+可选剪映草稿） | https://github.com/heygen-com/hyperframes<br>https://github.com/heygen-com/hyperframes-launches<br>https://github.com/YeJe-cpu/SeeCut<br>https://github.com/YeJe-cpu/easy-jianying |
| `05_editroom_mcp_optional.zip` | 可选精修器（44 工具 MCP，仅 Apple Silicon Mac） | https://github.com/robbietilton/Editroom |
| `06_qa_gate_b_and_delivery.zip` | 独立验证门 B（字幕 Diff + 截帧 + `ffprobe`） | 本项目内置（基于 `ffprobe` / `ffmpeg`） |
