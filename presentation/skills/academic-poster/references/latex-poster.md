# LaTeX 海报骨架（未经编译验证）

## 目录

1. 何时用 LaTeX
2. tikzposter 骨架
3. 使用要点

## 1. 何时用 LaTeX

作者已有 LaTeX 工作流、公式很多、或会议提供了 LaTeX 海报模板时。会议模板优先于下面的骨架。整理本 skill 时机器上没有 TeX，下面的骨架**没有编译过**，使用前先编译一次，按报错调整。中文需要 XeLaTeX 与 `ctex`。

## 2. tikzposter 骨架

```latex
\documentclass[25pt, a1paper, portrait]{tikzposter}
\usepackage{graphicx}
\usepackage{ctex}   % Chinese posters: compile with xelatex

\title{标题}
\author{作者}
\institute{单位}
\usetheme{Default}

\begin{document}
\maketitle
\begin{columns}
  \column{0.5}
  \block{背景与问题}{
    \begin{itemize}
      \item 要点一
      \item 要点二
    \end{itemize}
    \includegraphics[width=\linewidth]{figs/fig1.png}
  }
  \column{0.5}
  \block{结果}{要点}
  \note[targetoffsetx=0cm, targetoffsety=-3cm, width=0.4\linewidth]{一句话主张}
\end{columns}
\end{document}
```

## 3. 使用要点

- 图、数字、公式直接取自论文源文件，可用 `scripts/check_trace.py --slides poster.tex --source paper.tex` 检查数字和公式（对 `.tex` 只检查整份文档）。
- 版面尺寸、字号以会议要求为准，不要沿用骨架里的值。
