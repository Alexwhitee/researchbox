# 文献全文获取

使用 `literature-download` 从出版商、开放获取来源和已授权的机构入口取论文 PDF 与补充材料。任务说明、入口与权限边界见 [SKILL.md](SKILL.md)。

Python 工具依赖列在 [requirements.txt](requirements.txt)。批量下载器依赖 Node.js 或 Bun。机构浏览器流程只使用用户已授权的会话。密钥使用环境变量、宿主密钥服务或用户本地配置。

- [机构访问浏览器流程](references/institutional-browser-workflow.md)
- [下载核验和失败处理](references/delivery-verification-and-failures.md)
