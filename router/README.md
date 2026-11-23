# router 包：顶层入口

只有一个 skill：`research-router`。它只回答"现在该进哪条链"（E 实验证据链 `research/`、P 英文论文链 `paper/`、T 中文学位论文链 `thesis/`、F 图与汇报层 `presentation/`），并检查两个交接文件（论文合同、论断账本）是否就绪，然后由那条链自己的入口继续路由。

```
skills/research-router/   SKILL.md, PROVENANCE.md, agents/openai.yaml, assets/
scripts/                  lint_skills.py, lint_project.py, check_shared_sync.py, build_meta.py
AUTHORING.md              规范
external_skills.txt       可路由到的其他包的 skill 名单
```

项目整体介绍见仓库根目录的 [README.md](../README.md)。
