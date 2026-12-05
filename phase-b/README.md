# 阶段 B 本地运行

从仓库根目录启动本地网页：

```sh
python3 phase-b/03_local_web_workbench/server.py
```

Windows 可使用 `py -3 phase-b/03_local_web_workbench/server.py`。打开 http://127.0.0.1:8787。基础编辑和导出使用 Python 标准库。成片检查需要先在本机路径中配置 ffmpeg / ffprobe。ASR 需要 faster-whisper，渲染需要 Node 和 HyperFrames。

| 模块 | 用法 |
| --- | --- |
| [01 输入与字幕对齐](01_input_and_asr_alignment/) | 以确认稿和实拍 / 干声为输入，生成毫秒时间戳 JSON 和 SRT，再听校句段。 |
| [02 分镜与混音](02_dynamic_shotbook_engine/) | 检查 SHOTBOOK，再用 ffmpeg 处理配乐闪避。 |
| [03 本地工作台](03_local_web_workbench/) | 编辑风格和分镜草稿，导出 Markdown、JSON，调用本地媒体检查。 |
| [04 主渲染](04_hyperframes_renderer/) | 在确认 composition 后串行渲染。 |
| [05 可选精修](05_editroom_mcp_optional/) | Apple Silicon Mac 上准备 Editroom，检查整数帧和音轨。 |
| [06 成片验收](06_qa_gate_b_and_delivery/) | 复核字幕与成片指标，抽取安全区证据，再人工终审。 |

原始部署包和 A4 架构 PDF 见仓库的 [附件目录](../assets/downloads/)。GitHub Pages 的[完整流程](../workbench/content.html)列出架构目标和当前脚本的差异。本地分镜草稿保存在 `phase-b/workspace_shotbook.json`，可主动导出交接；风格可从页面存入 `templates/`，本地 Git 按钮只提交该目录。
