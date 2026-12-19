#!/usr/bin/env python3
"""Build the site: content.md + template.html + static/ -> _site/.

Standard library only. The markdown dialect is a deliberately small subset:

    ---                     front matter: "key: value" lines, substituted into
    subtitle: ...           the template as {{key}}
    ---

    ## Heading {#id}        section; the id is optional (default: a slug)
    ### Heading             subsection
    paragraph text          consecutive lines form one paragraph
    - item / 1. item        lists; indent by four spaces to nest
    ::: name                wraps the enclosed blocks in <div class="name">
    :::
    <div>...</div>          a block starting with "<" is passed through as HTML

    Inline: [text](url), `code`, **strong**, *emphasis*.

Each "##" heading and what follows it, up to the next "##" or ":::" block, is
wrapped in <section id="...">, which is what the stylesheet hooks onto.

Usage:
    python3 build.py                 build once
    python3 build.py --serve [PORT]  build, serve _site/, rebuild on change
"""
import html
import re
import shutil
import sys
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content.md"
TEMPLATE = ROOT / "template.html"
STATIC = ROOT / "static"
OUT = ROOT / "_site"
NOTICE = "Generated from content.md and template.html by build.py. Do not edit."

LIST_ITEM = re.compile(r"^(\s*)([-*]|\d+\.)\s+(.*)$")
HEADING = re.compile(r"^(#{2,3})\s+(.*?)(?:\s+\{#([\w-]+)\})?\s*$")


def inline(text):
    """Convert inline markdown to HTML, escaping everything else."""
    spans = []

    def stash(markup):
        spans.append(markup)
        return f"\x00{len(spans) - 1}\x00"

    def code(m):
        return stash(f"<code>{html.escape(m.group(1), quote=False)}</code>")

    def link(m):
        return stash(f'<a href="{html.escape(m.group(2))}">{inline(m.group(1))}</a>')

    text = re.sub(r"\[((?:[^\]\\]|\\.)*)\]\(([^)\s]*)\)", link, text)
    text = re.sub(r"`([^`]+)`", code, text)
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)
    return re.sub(r"\x00(\d+)\x00", lambda m: spans[int(m.group(1))], text)


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def render_list(lines):
    """Render list lines (already known to be list items or continuations)."""
    items = []  # (indent, ordered, text)
    for line in lines:
        m = LIST_ITEM.match(line)
        if m:
            items.append([len(m.group(1)), m.group(2)[0].isdigit(), m.group(3)])
        else:
            items[-1][2] += " " + line.strip()

    def emit(start, indent):
        tag = "ol" if items[start][1] else "ul"
        out, i = [f"<{tag}>"], start
        while i < len(items) and items[i][0] >= indent:
            body = inline(items[i][2])
            i += 1
            if i < len(items) and items[i][0] > indent:
                nested, i = emit(i, items[i][0])
                body += "\n" + nested
            out.append(f"<li>{body}</li>")
        out.append(f"</{tag}>")
        return "\n".join(out), i

    return emit(0, items[0][0])[0]


def render_blocks(text):
    """Render block-level markdown, without section wrapping.

    Returns a list of (kind, html) so the caller can group by heading.
    """
    blocks, lines, i = [], text.split("\n"), 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith(":::"):
            name = line[3:].strip()
            end = next(j for j in range(i + 1, len(lines)) if lines[j].strip() == ":::")
            inner = "\n".join(h for _, h in render_blocks("\n".join(lines[i + 1:end])))
            blocks.append(("div", f'<div class="{html.escape(name)}">\n{inner}\n</div>'))
            i = end + 1
            continue
        m = HEADING.match(line)
        if m:
            level, title = len(m.group(1)), m.group(2)
            if level == 2:
                blocks.append(("h2", (m.group(3) or slug(title), f"<h2>{inline(title)}</h2>")))
            else:
                ident = f' id="{m.group(3)}"' if m.group(3) else ""
                blocks.append(("block", f"<h3{ident}>{inline(title)}</h3>"))
            i += 1
            continue
        # Gather the lines of this block: up to a blank line or a new block start.
        j = i + 1
        is_list = bool(LIST_ITEM.match(line))
        while j < len(lines) and lines[j].strip():
            nxt = lines[j]
            if nxt.startswith(":::") or HEADING.match(nxt):
                break
            if not is_list and LIST_ITEM.match(nxt):
                break
            j += 1
        chunk = lines[i:j]
        if is_list:
            blocks.append(("block", render_list(chunk)))
        elif line.lstrip().startswith("<"):
            blocks.append(("block", "\n".join(chunk)))
        else:
            blocks.append(("block", f"<p>{inline(' '.join(s.strip() for s in chunk))}</p>"))
        i = j
    return blocks


def render(text):
    """Render markdown to HTML with each "##" group wrapped in a <section>."""
    out, open_section = [], False
    for kind, value in render_blocks(text):
        if kind in ("h2", "div") and open_section:
            out.append("</section>")
            open_section = False
        if kind == "h2":
            ident, heading = value
            out.append(f'<section id="{ident}">\n{heading}')
            open_section = True
        else:
            out.append(value)
    if open_section:
        out.append("</section>")
    return "\n\n".join(out)


def parse(source):
    """Split front matter from the body. Returns (meta dict, body text)."""
    meta = {}
    if source.startswith("---\n"):
        head, _, source = source[4:].partition("\n---\n")
        for line in head.splitlines():
            if line.strip() and not line.lstrip().startswith("#"):
                key, _, value = line.partition(":")
                meta[key.strip()] = value.strip()
    return meta, source


def build():
    meta, body = parse(CONTENT.read_text(encoding="utf-8"))
    page = TEMPLATE.read_text(encoding="utf-8")
    values = {k: html.escape(v) for k, v in meta.items()}
    values.update(content=render(body), notice=NOTICE)
    page = re.sub(r"\{\{(\w+)\}\}", lambda m: values[m.group(1)], page)

    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(STATIC, OUT)
    (OUT / "index.html").write_text(page, encoding="utf-8")


def stamp():
    paths = [CONTENT, TEMPLATE, Path(__file__)] + sorted(STATIC.rglob("*"))
    return tuple((str(p), p.stat().st_mtime_ns) for p in paths if p.exists())


def watch():
    last = stamp()
    while True:
        time.sleep(0.5)
        now = stamp()
        if now != last:
            last = now
            try:
                build()
                print("rebuilt", flush=True)
            except Exception as exc:  # keep serving the last good build
                print(f"build failed: {exc!r}", flush=True)


def serve(port):
    build()
    threading.Thread(target=watch, daemon=True).start()
    handler = partial(SimpleHTTPRequestHandler, directory=str(OUT))
    print(f"serving _site/ on http://0.0.0.0:{port}/ (rebuilds on change)", flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), handler).serve_forever()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--serve":
        serve(int(sys.argv[2]) if len(sys.argv) > 2 else 8000)
    else:
        build()
        print(f"built {OUT.relative_to(ROOT)}/index.html")
