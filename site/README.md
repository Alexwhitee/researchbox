# ResearchBox 项目网站

`index.html` 是首页片段，`docs/USER_GUIDE.md` 是线上手册，技能目录从根 README 的说明表生成。构建会用仓库里的真实技能清单核对目录，并检查站内链接、锚点和发布文件。

在仓库根目录执行。需要 Python 3.9+ 和 Pandoc。

```bash
python site/build.py
python -m http.server 8765 --bind 127.0.0.1 --directory site/dist
```

Cloudflare Pages 项目为 `researchbox`，生产分支为 `main`，使用 Direct Upload。验证页面后，从仓库根目录发布。

```bash
python site/build.py
WRANGLER_SEND_METRICS=false wrangler pages deploy site/dist --project-name researchbox --branch main --commit-dirty=true
```

发布内容是自撰项目介绍、手册、技能目录和合成示例。构建输入由脚本显式指定，发布目录仅包含静态页面和资源。
