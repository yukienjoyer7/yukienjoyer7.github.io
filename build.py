#!/usr/bin/env python3
"""Zero-dependency Markdown -> static HTML compiler for content/projects/*.md."""

import html
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT_DIR = ROOT / "content" / "projects"
OUT_PROJECTS_DIR = ROOT / "projects"
PROJECTS_INDEX = ROOT / "projects.html"

FONTS_LINK = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,600;1,400&family=Zen+Maru+Gothic:wght@400;500&display=swap">'
)

PREPAINT_SCRIPT = '<script>(function(){try{if(localStorage.getItem("dion-theme")==="dark")document.documentElement.setAttribute("data-theme","dark");if(localStorage.getItem("dion-petals")==="off")document.documentElement.setAttribute("data-petals","off")}catch(_){}})();</script>'


def parse_frontmatter(text):
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    raw_meta = text[4:end]
    body = text[end + 5 :]
    meta = {}
    for line in raw_meta.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, val = line.split(":", 1)
        meta[key.strip()] = val.strip()
    return meta, body


def render_inline(text):
    # Escape raw HTML first, then restore supported Markdown inline syntax
    s = html.escape(text, quote=False)

    # Inline code: `code`
    code_slots = []

    def _code_sub(m):
        code_slots.append(f"<code>{m.group(1)}</code>")
        return f"\x00CODE{len(code_slots) - 1}\x00"

    s = re.sub(r"`([^`]+)`", _code_sub, s)

    # Links: [label](url)
    def _link_sub(m):
        label, url = m.group(1), m.group(2)
        ext = ' target="_blank" rel="noopener"' if url.startswith("http") else ""
        return f'<a href="{html.escape(url, quote=True)}"{ext}>{label}</a>'

    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _link_sub, s)

    # Bold and italic
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", s)

    for i, slot in enumerate(code_slots):
        s = s.replace(f"\x00CODE{i}\x00", slot)
    return s


def render_markdown(md):
    lines = md.splitlines()
    out = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            code_lines = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(html.escape(lines[i]))
                i += 1
            i += 1
            out.append("<pre><code>" + "\n".join(code_lines) + "</code></pre>")
            continue

        # Headings
        m_h = re.match(r"^(#{2,3})\s+(.*)$", stripped)
        if m_h:
            level = len(m_h.group(1))
            out.append(f"<h{level}>{render_inline(m_h.group(2))}</h{level}>")
            i += 1
            continue

        # Pipeline callout: > pipeline: ...
        if stripped.startswith("> pipeline:"):
            pipe_text = stripped[len("> pipeline:") :].strip()
            out.append(f'<div class="pipeline">{render_inline(pipe_text)}</div>')
            i += 1
            continue

        # Blockquote
        if stripped.startswith("> "):
            bq = []
            while i < n and lines[i].strip().startswith("> "):
                bq.append(render_inline(lines[i].strip()[2:]))
                i += 1
            out.append("<blockquote><p>" + " ".join(bq) + "</p></blockquote>")
            continue

        # Markdown pipe table
        if (
            stripped.startswith("|")
            and i + 1 < n
            and re.match(r"^\|[\s:\-|]+\|$", lines[i + 1].strip())
        ):
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                rows.append(cells)
                i += 1
            th_html = "".join(f"<th>{render_inline(h)}</th>" for h in headers)
            tr_html = "".join(
                "<tr>" + "".join(f"<td>{render_inline(c)}</td>" for c in r) + "</tr>"
                for r in rows
            )
            out.append(
                f"<table><thead><tr>{th_html}</tr></thead><tbody>{tr_html}</tbody></table>"
            )
            continue

        # Unordered list
        if stripped.startswith("- "):
            items = []
            while i < n and lines[i].strip().startswith("- "):
                items.append(f"<li>{render_inline(lines[i].strip()[2:])}</li>")
                i += 1
            out.append("<ul>\n" + "\n".join(items) + "\n</ul>")
            continue

        # Paragraph
        para = []
        while i < n:
            cur = lines[i].strip()
            if (
                not cur
                or cur.startswith("#")
                or cur.startswith("```")
                or cur.startswith("> ")
                or cur.startswith("- ")
                or (
                    cur.startswith("|")
                    and i + 1 < n
                    and re.match(r"^\|[\s:\-|]+\|$", lines[i + 1].strip())
                )
            ):
                break
            para.append(render_inline(cur))
            i += 1
        out.append("<p>" + " ".join(para) + "</p>")

    return "\n\n".join(out)


def render_stack(stack_str, prefix=""):
    if not stack_str:
        return ""
    items = []
    for raw in stack_str.split(","):
        raw = raw.strip()
        if not raw:
            continue
        if ":" in raw:
            name, icon = raw.split(":", 1)
            icon_html = (
                f'<img class="stack-icon" src="{prefix}assets/icons/{icon.strip()}.svg" '
                f'alt="" width="13" height="13">'
            )
            items.append(f"<li>{icon_html}{html.escape(name.strip())}</li>")
        else:
            items.append(f"<li>{html.escape(raw)}</li>")
    return '<ul class="stack-list">\n        ' + "\n        ".join(items) + "\n      </ul>"


def build_post_html(post, prev_post, next_post):
    meta = post["meta"]
    slug = meta["slug"]
    title = meta["title"]
    num = meta.get("num", "")
    scene = f'{num} / {meta.get("meta", "")}' if num else meta.get("meta", "")
    question = meta.get("question", "")
    desc = meta.get("summary", question or title)

    actions_html = ""
    if meta.get("repo"):
        label = meta.get("repo_label", "github repo ↗")
        actions_html = (
            '\n      <div class="actions">\n'
            f'        <a href="{html.escape(meta["repo"], quote=True)}" target="_blank" rel="noopener">[{html.escape(label)}]</a>\n'
            "      </div>"
        )

    figure_html = ""
    if meta.get("thumb"):
        thumb_path = "../../" + meta["thumb"].lstrip("/")
        thumb_alt = html.escape(meta.get("thumb_alt", title), quote=True)
        figure_html = (
            '\n      <figure class="post-figure">\n'
            f'        <img src="{thumb_path}" alt="{thumb_alt}">\n'
            "      </figure>"
        )

    q_html = f'\n      <p class="project-q">{render_inline(question)}</p>' if question else ""
    stack_html = render_stack(meta.get("stack", ""), prefix="../../")

    if prev_post:
        pm = prev_post["meta"]
        prev_link = f'<a href="../{pm["slug"]}/">&larr; prev: {html.escape(pm.get("short_title", pm["title"]))}</a>'
    else:
        prev_link = '<a href="../../projects.html">&larr; all projects</a>'

    if next_post:
        nm = next_post["meta"]
        next_link = f'<a href="../{nm["slug"]}/">next: {html.escape(nm.get("short_title", nm["title"]))} &rarr;</a>'
    else:
        next_link = '<a href="../../projects.html">all projects &rarr;</a>'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)} / Dionisius Seraf Saputra</title>
  <meta name="description" content="{html.escape(desc, quote=True)}">
  <link rel="icon" type="image/svg+xml" href="../../favicon.svg">
  {FONTS_LINK}
  <link rel="stylesheet" href="../../style.css">
  {PREPAINT_SCRIPT}
  <script src="../../theme.js" defer></script>
</head>
<body>
  <div class="wrap">
    <header class="topbar">
      <nav aria-label="Main navigation">
        <ul class="nav">
          <li><a href="../../index.html">index</a></li>
          <li><a href="../../cv.html">cv</a></li>
          <li><a href="../../projects.html" aria-current="page">projects</a></li>
        </ul>
      </nav>
      <div class="top-controls">
        <button id="petals-toggle" class="theme-btn" type="button">[petals: on]</button>
        <button id="theme-toggle" class="theme-btn" type="button">[dark]</button>
      </div>
    </header>

    <main>
      <p class="back-link"><a href="../../projects.html">&larr; back to projects</a></p>
      <p class="scene-label">{html.escape(scene)}</p>
      <h1>{html.escape(title)}</h1>{q_html}{actions_html}

      {stack_html}{figure_html}

      <div class="post-body">
{post["body_html"]}
      </div>

      <nav class="post-nav" aria-label="Project navigation">
        {prev_link}
        {next_link}
      </nav>
    </main>

    <footer>
      <span>Dionisius Seraf Saputra</span>
      <span>projects / {html.escape(slug)}</span>
    </footer>
  </div>
</body>
</html>
"""


def build_index_html(posts):
    rows = []
    for post in posts:
        m = post["meta"]
        slug = m["slug"]
        title = m["title"]
        num = m.get("num", "")
        index_meta = m.get("index_meta", m.get("meta", ""))
        meta_line = f"{num}, {index_meta}" if num else index_meta
        summary = render_inline(m.get("summary", m.get("question", "")))
        stack_html = render_stack(m.get("index_stack", m.get("stack", "")))

        if m.get("thumb"):
            alt = html.escape(m.get("thumb_alt", title), quote=True)
            thumb_html = (
                f'<img class="proj-thumb" src="{m["thumb"]}" alt="{alt}" '
                f'width="148" height="106" loading="lazy">'
            )
        else:
            label = html.escape(m.get("thumb_text", m.get("short_title", title)))
            thumb_html = f'<span class="proj-thumb proj-thumb-text" aria-hidden="true">{label}</span>'

        rows.append(
            f"""        <li class="proj-row">
          <a class="proj-thumb-link" href="projects/{slug}/">
            {thumb_html}
          </a>
          <div class="proj-info">
            <div class="proj-meta">{html.escape(meta_line)}</div>
            <h2 class="proj-title"><a href="projects/{slug}/">{html.escape(title)}</a></h2>
            <p class="proj-desc">{summary}</p>
            {stack_html}
          </div>
        </li>"""
        )

    rows_html = "\n\n".join(rows)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Projects / Dionisius Seraf Saputra</title>
  <meta name="description" content="Selected research and engineering write-ups by Dionisius Seraf Saputra.">
  <link rel="icon" type="image/svg+xml" href="favicon.svg">
  {FONTS_LINK}
  <link rel="stylesheet" href="style.css">
  {PREPAINT_SCRIPT}
  <script src="theme.js" defer></script>
</head>
<body>
  <div class="wrap">
    <header class="topbar">
      <nav aria-label="Main navigation">
        <ul class="nav">
          <li><a href="index.html">index</a></li>
          <li><a href="cv.html">cv</a></li>
          <li><a href="projects.html" aria-current="page">projects</a></li>
        </ul>
      </nav>
      <div class="top-controls">
        <button id="petals-toggle" class="theme-btn" type="button">[petals: on]</button>
        <button id="theme-toggle" class="theme-btn" type="button">[dark]</button>
      </div>
    </header>

    <main>
      <p class="scene-label">Chapter II / Selected Works</p>
      <h1>Projects &amp; Research</h1>
      <p class="muted">
        Write-ups on published work, national research competitions, and applied AI systems.
      </p>

      <div class="actions">
        <a href="assets/Portofolio_Dionisius_Seraf_Saputra.pdf">[download portfolio pdf]</a>
      </div>

      <ol class="proj-list">
{rows_html}
      </ol>
    </main>

    <footer>
      <span>Dionisius Seraf Saputra</span>
      <span>chapter II / projects</span>
    </footer>
  </div>
</body>
</html>
"""


def build_all():
    md_files = sorted(CONTENT_DIR.glob("*.md"))
    if not md_files:
        return []
    posts = []
    for path in md_files:
        raw = path.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(raw)
        if "slug" not in meta:
            meta["slug"] = re.sub(r"^\d+-", "", path.stem)
        posts.append(
            {
                "path": path,
                "meta": meta,
                "body_html": render_markdown(body),
            }
        )

    for idx, post in enumerate(posts):
        prev_post = posts[idx - 1] if idx > 0 else None
        next_post = posts[idx + 1] if idx + 1 < len(posts) else None
        slug = post["meta"]["slug"]
        out_dir = OUT_PROJECTS_DIR / slug
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(
            build_post_html(post, prev_post, next_post), encoding="utf-8"
        )

    PROJECTS_INDEX.write_text(build_index_html(posts), encoding="utf-8")
    return [p["meta"]["slug"] for p in posts]


if __name__ == "__main__":
    built = build_all()
    print(f"Built {len(built)} project pages: {', '.join(built)}")
