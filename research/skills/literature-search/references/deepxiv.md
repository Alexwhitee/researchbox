# DeepXiv 补充检索与章节取证

使用 DeepXiv 官方 SDK 1.2.2 的 `search` 和 `paper` 命令。适用于用户明确要求用 DeepXiv 找计算机论文、补 AI 方向的 arXiv 候选、建立 baseline 表，或定位特定论文的实验章节。现有检索、去重与 DOI 核验流程继续用于形成最终文献池。

## 准备

在单独虚拟环境中安装 `deepxiv-sdk==1.2.2`，或使用已安装的官方 CLI。查询会发送到 DeepXiv 服务。仅使用已配置的 `DEEPXIV_TOKEN` 环境变量，缺失时使用现有文献来源。SDK 在无令牌时可能自动注册，所以在发起请求前确认变量已设置。查询只含可外发的主题词、公开论文编号和章节名。

官方版与增强版同名，都安装 `deepxiv` 命令。需要二者时使用两个虚拟环境，并用其对应的可执行文件。命令参数来自官方 1.2.2 的 CLI 实现。

## 最小流程

从用户的检索问题中抽出公开关键词。先用较小结果集找候选，读摘要后才按需查章节。下面的主题、论文号和章节名均为示例，请使用检索所得的实际值。

```bash
if [ -n "${DEEPXIV_TOKEN:-}" ]; then
  deepxiv search "agent memory benchmark" --limit 10 --format json > deepxiv-search.json
fi
```

```bash
deepxiv paper ARXIV_ID --brief --format json
deepxiv paper ARXIV_ID --head
deepxiv paper ARXIV_ID --section "Experiments" --format json
```

- 命中项是候选。用 DOI、arXiv ID 或题名去重，并从原文或正式出版来源核对版本、年份、作者、发表情况和代码地址。
- 记录读取范围。章节返回的内容可帮助定位原文。引用数、摘要和服务生成的简述只用于筛选。对数据集、指标、设置与分数的引用，核对原表、图或正文位置。
- 遇到权限、服务故障或限流时，记录受影响的来源，按服务返回的时间退避，并用现有来源补检。
- 想把搜索 JSON 或增强版的已生成证据缓存接入综述，调用 `literature-review-zh` 的 DeepXiv 导入模式。主题综述和 baseline 表可以作为组会幻灯片的来源材料。

源码依据见 [官方 SDK 的公开快照](https://github.com/DeepXiv/deepxiv_sdk/tree/95676a17a732655c73d8b28fd7b0c177485db9e8)。
