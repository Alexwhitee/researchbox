# LaTeX File Header Template

Standard preamble for generated Beamer files. Fill placeholders from `config.yaml`.

```latex
\documentclass[aspectratio={{ASPECT_RATIO}}, {{FONT_SIZE}}, t]{beamer}

% ---------- Theme ----------
\usepackage{beamerthemeAcademic}
{{COLOR_COMMAND}}

% ---------- CJK Fonts: pick the row for your OS from the table below ----------
\usepackage{xeCJK}
\setCJKmainfont{{{CJK_MAIN}}}[BoldFont={{CJK_SANS}}, ItalicFont={{CJK_ITALIC}}]
\setCJKsansfont{{{CJK_SANS}}}
\setCJKmonofont{{{CJK_MONO}}}
\setmainfont{{{LATIN_MAIN}}}
\setsansfont{{{LATIN_SANS}}}

% ---------- Packages ----------
\usepackage{amsmath, amssymb, amsfonts}
\usepackage{booktabs}
\usepackage{colortbl}
\usepackage{multirow}
\usepackage{array}
\usepackage{hyperref}
\usepackage{tikz}
\usepackage{pifont}
\usetikzlibrary{arrows.meta, positioning, calc}

\setlength{\emergencystretch}{2em}
\graphicspath{{materials/figures/}{./}}
\AtBeginSection[]{}

% ---------- Accent colors for hypotheses (optional) ----------
\definecolor{textgray}{RGB}{90, 90, 90}
\definecolor{lightline}{RGB}{200, 200, 200}

% ---------- Metadata ----------
\title[{{SHORT_TITLE}}]{{{FULL_TITLE}}}
\author[{{AUTHOR}}]{{{AUTHOR}}}
\institute[{{INSTITUTE}}]{{{INSTITUTE}} {{DEPARTMENT}}}
\date{{{DATE}}}
\setsupervisor{{{SUPERVISOR}}}
\setmajor{{{MAJOR}}}

\begin{document}
```

## Color Command Mapping

| config.yaml `color_scheme` | LaTeX command |
|---------------------------|--------------|
| `blue` | `\useblue` |
| `red` | `\usered` |
| `green` | `\usegreen` |
| `purple` | `\usepurple` |
| `teal` | `\useteal` |

## Font Defaults by OS

| OS | CJK_MAIN | CJK_SANS | CJK_MONO | CJK_ITALIC | LATIN_MAIN | LATIN_SANS |
|----|-----------|----------|----------|------------|------------|------------|
| macOS | Songti SC | Heiti SC | STFangsong | Kaiti SC | Times New Roman | Helvetica |
| Windows | SimSun | SimHei | FangSong | KaiTi | Times New Roman | Arial |
| Linux | Noto Serif CJK SC | Noto Sans CJK SC | Noto Sans Mono CJK SC | Noto Serif CJK SC | TeX Gyre Termes | TeX Gyre Heros |

Check that the chosen fonts exist before compiling (`fc-list :lang=zh` on Linux/macOS, the
Fonts settings page on Windows); a missing font is the most common first-compile failure.
The Windows row was not compile-tested here (no TeX installation available when this skill was assembled).
