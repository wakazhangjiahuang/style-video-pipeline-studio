# 知识口播视频生产工作台

从参考片拆解、风格入库到新稿分镜、渲染与交付验收。查阅全链路规格、启动本地生产工作台，或下载架构图和部署包。

## 在线入口

- 展示主页: https://wakazhangjiahuang.github.io/style-video-pipeline-studio/
- 完整内容: https://wakazhangjiahuang.github.io/style-video-pipeline-studio/workbench/content.html
- 检索工作台: https://wakazhangjiahuang.github.io/style-video-pipeline-studio/workbench/
- 静态索引: https://wakazhangjiahuang.github.io/style-video-pipeline-studio/registries/index.json

## 本地生产

从仓库根目录运行 `python3 phase-b/03_local_web_workbench/server.py`，打开 http://127.0.0.1:8787。其余模块和依赖见[本地运行说明](phase-b/README.md)。原始架构图和部署包位于[附件目录](assets/downloads/)。

## 更新知识工作台

修改 `knowledge.json`，然后运行 `node scripts/build-registry.mjs`。核对记录保存在当前浏览器，并可导出交接。页面采用用户的 OPS·SOP 工作台模板。
