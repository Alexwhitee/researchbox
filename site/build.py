#!/usr/bin/env python3
"""Build and validate the static ResearchBox introduction site."""

from html import escape
from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import unquote, urlsplit

SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
DIST = SITE / "dist"
LABELS = {
    "router": "科研入口",
    "research": "研究与实验",
    "paper": "英文论文",
    "thesis": "中文学位论文",
    "presentation": "图表与汇报",
}
REPOSITORY = "https://github.com/Alexwhitee/researchbox"
COMPILED = {"index.html", "guide/index.html", "404.html"}
ASSETS = {"site.css", "site.js", "favicon.png", "_headers"}


def page(title, content, active=""):
    home_current = ' aria-current="page"' if active == "home" else ""
    guide_current = ' aria-current="page"' if active == "guide" else ""
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="ResearchBox 是面向 Codex 与 Claude Code 的科研技能集合，覆盖文献、实验、写作、图表与汇报。">
<title>{escape(title)}</title>
<link rel="icon" href="/favicon.png">
<link rel="stylesheet" href="/site.css">
<script src="/site.js" defer></script>
</head>
<body>
<a class="skip" href="#content">跳至正文</a>
<header class="site-header">
  <div class="wrap bar">
    <a class="brand" href="/"><span class="mark" aria-hidden="true">&gt;_</span>ResearchBox</a>
    <button type="button" class="menu" aria-expanded="false" aria-controls="navigation" hidden>菜单</button>
    <nav class="nav" id="navigation" aria-label="主导航">
      <a href="/"{home_current}>首页</a><a href="/guide/"{guide_current}>使用手册</a>
      <a href="/guide/#skills">技能目录</a><a class="repo" href="{REPOSITORY}">GitHub ↗</a>
    </nav>
  </div>
</header>
<main id="content">{content}</main>
<footer class="footer">
  <div class="wrap"><span>ResearchBox · 科研工作流</span><a href="/guide/#maintenance">维护说明</a></div>
</footer>
</body>
</html>
"""


def catalog():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    readme = readme.split('id="skills"', 1)[1].split('id="flow"', 1)[0]
    current = None
    entries = {pack: {} for pack in LABELS}
    for line in readme.splitlines():
        section = re.match(r"### .*?[（(]`([a-z]+)/`[，,]", line)
        if section:
            current = section[1]
        row = re.fullmatch(r"\| `([a-z0-9-]+)` \| (.+) \|", line)
        if row and current:
            entries[current][row[1]] = row[2]
    for pack, rows in entries.items():
        actual = {path.parent.name for path in (ROOT / pack / "skills").glob("*/SKILL.md")}
        if set(rows) != actual:
            raise ValueError(f"{pack}: document missing {sorted(actual - set(rows))}, stale {sorted(set(rows) - actual)}")
    return entries


def guide_page(entries):
    source = ROOT / "docs" / "USER_GUIDE.md"

    def repository_link(match):
        path = (source.parent / match[1]).resolve()
        if not path.is_file():
            raise ValueError(f"missing guide reference {match[1]}")
        return f'href="{REPOSITORY}/blob/main/{path.relative_to(ROOT).as_posix()}{match[2] or ""}"'

    rendered = subprocess.run(
        ["pandoc", "--from=markdown-raw_html", "--to=html5", "--syntax-highlighting=none", str(source)],
        capture_output=True, encoding="utf-8", check=True,
    ).stdout
    rendered = re.sub(r'href="((?:\.\./|walkthrough/)[^"#]+\.md)(#[^"]+)?"', repository_link, rendered)
    # Pandoc emits inline widths for Markdown tables. Site styling is served from CSS.
    rendered = re.sub(r'<col style="width: [\d.]+%"\s*/>', '<col>', rendered)
    rendered = rendered.replace("<table>", '<div class="table-scroll"><table>').replace("</table>", "</table></div>")
    sections = re.findall(r"<h2 id=\"([^\"]+)\">([^<]+)</h2>", rendered)
    sections.append(("skills", "技能目录"))
    toc = "".join(f'<a href="#{anchor}">{label}</a>' for anchor, label in sections)
    groups = []
    for pack, rows in entries.items():
        body = "".join(f"<tr><td><code>{escape(name)}</code></td><td>{escape(description.replace(chr(96), '').replace('**', ''))}</td></tr>"
                       for name, description in rows.items())
        groups.append(
            f'<section class="skill-group" id="{pack}"><h3>{LABELS[pack]}</h3>'
            '<div class="table-scroll"><table><thead><tr><th scope="col">技能</th><th scope="col">用途</th></tr></thead>'
            f"<tbody>{body}</tbody></table></div></section>"
        )
    return f"""<div class="wrap guide guide-layout">
<nav class="toc" aria-label="手册目录">{toc}</nav>
<article>{rendered}
<section class="catalog" id="skills">
<h2>技能目录</h2>
<p>在对话中报出技能名，即可指定要执行的工作流。</p>
<div class="filter" hidden>
  <label for="skill-search">搜索技能</label>
  <input type="search" id="skill-search" placeholder="例如 PPT、文献或实验">
  <span id="skill-count" role="status"></span>
</div>
{"".join(groups)}
</section>
</article>
</div>"""


class PageLinks(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.ids = set()
        self.links = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        if tag == "style" or (tag == "script" and not dict(attrs).get("src")):
            raise ValueError(f"inline {tag} is blocked by the site's content security policy")
        for key, value in attrs:
            if key == "style" or key.startswith("on"):
                raise ValueError(f"inline attribute {key} is blocked by the site's content security policy")
            if key == "id":
                if value in self.ids:
                    raise ValueError(f"duplicate anchor {value}")
                self.ids.add(value)
            elif key in {"href", "src"} and value:
                self.links.append(value)


def check():
    files = {path.relative_to(DIST).as_posix() for path in DIST.rglob("*") if path.is_file()}
    if files != COMPILED | ASSETS:
        raise ValueError(f"unexpected site files: {sorted(files ^ (COMPILED | ASSETS))}")
    pages = {name: PageLinks((DIST / name).read_text(encoding="utf-8")) for name in COMPILED}
    for name, page_data in pages.items():
        for target in page_data.links:
            url = urlsplit(target)
            if url.netloc or url.scheme:
                continue
            path = url.path.lstrip("/")
            linked = (path + "index.html" if url.path.endswith("/") else path) if url.path else name
            if linked not in files or (url.fragment and unquote(url.fragment) not in pages[linked].ids):
                raise ValueError(f"{name}: invalid internal target {target}")


def main():
    entries = catalog()
    (DIST / "guide").mkdir(parents=True, exist_ok=True)
    for asset in ASSETS:
        shutil.copyfile(SITE / "assets" / asset, DIST / asset)
    home = (SITE / "index.html").read_text(encoding="utf-8")
    home = home.replace("{{COUNT}}", str(sum(map(len, entries.values())))).replace("{{PACKS}}", str(len(entries)))
    (DIST / "index.html").write_text(page("ResearchBox · 从实验证据写到论文", home, "home"), encoding="utf-8")
    (DIST / "guide/index.html").write_text(page("使用手册 · ResearchBox", guide_page(entries), "guide"), encoding="utf-8")
    (DIST / "404.html").write_text(page("页面未找到 · ResearchBox",
        '<div class="wrap guide"><h1>页面未找到</h1><a href="/">回到首页</a></div>'), encoding="utf-8")
    check()
    print(f"Site built and verified at {DIST} ({sum(map(len, entries.values()))} skills)")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Site build failed: {exc}")
