# B3 上下文隔离指令（画面定稿后必做）
1. 先执行 `git commit -m "chore: lock visual composition before audio"` 存档。
2. 在宿主终端执行 `/clear` 清空前面修改画面的冗长上下文。
3. 新上下文仅加载 `SHOTBOOK.json` 与 `word_timestamps.json`，调用 `audio_ducking.py` 或项目级 `vibe-motion/skills` 音效技能配乐并自动闪避人声。
