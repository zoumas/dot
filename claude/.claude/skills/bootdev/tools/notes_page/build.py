"""Build a course notes page from notes/chNN.md for the Artifact tool.

Usage:
  python3 -I build.py NOTES_DIR TEMPLATE OUT \
    --title "Learn Go Field Notes" --title-html 'Learn <span class="go">Go</span> Field Notes' \
    --course "Learn Go" --course-url https://www.boot.dev/courses/learn-golang \
    --eyebrow "boot.dev · Learn Go · go1.27.3 linux/amd64" --go-version 1.27 \
    [--cert-url URL] [--footer TEXT] [--standalone]

Without --standalone the output is a fragment for the Artifact tool, which adds
the document skeleton itself. With --standalone it is a complete HTML document
for static hosting such as GitHub Pages.

Notes format: "# Chapter N: Title", "## N.M Lesson Title", markdown bullets,
fenced code, pipe tables, `code`, **bold**, [links](https://...).
"""

import argparse
import html
import pathlib
import re

ITEM_RE = re.compile(r"^( *)([-*]|\d+\.) +(.*)$")
FENCE_RE = re.compile(r"^( *)```")
URL_RE = re.compile(r"(https?://[^\s<>()]+[^\s<>().,;:!?'\"])")
LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")
BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
MEASURED_RE = re.compile(r"\b(Measured)\b")
PROD_RE = re.compile(r"\b(Production notes?)(:)")


# The Artifact tool wraps a page in this skeleton at publish time; a standalone
# build adds the same pieces itself. The parser keeps the template's <title>,
# <meta>, <link> and <style> in <head> and opens <body> at the first <div>.
STANDALONE_HEAD = (
    '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
    "<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}"
    "body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>\n"
)


def indent_of(line):
    return len(line) - len(line.lstrip(" "))


def render_text(text):
    """Inline markdown for text outside code spans."""
    links = []

    def keep_link(m):
        links.append((m.group(1), m.group(2)))
        return f"\x00{len(links) - 1}\x00"

    text = LINK_RE.sub(keep_link, text)
    out = html.escape(text, quote=False)
    out = URL_RE.sub(r'<a href="\1" target="_blank" rel="noopener">\1</a>', out)
    out = MEASURED_RE.sub(r'<span class="tag-m">\1</span>', out)
    out = PROD_RE.sub(r'<span class="tag-p">\1</span>\2', out)

    def put_link(m):
        label, url = links[int(m.group(1))]
        return (
            f'<a href="{html.escape(url)}" target="_blank" rel="noopener">'
            f"{html.escape(label, quote=False)}</a>"
        )

    return re.sub(r"\x00(\d+)\x00", put_link, out)


def inline(text):
    """Split on CommonMark-style backtick runs, render code spans literally."""
    out = []
    i = 0
    plain_start = 0
    n = len(text)
    while i < n:
        if text[i] == "`":
            j = i
            while j < n and text[j] == "`":
                j += 1
            run = j - i
            k = j
            close = -1
            while k < n:
                if text[k] == "`":
                    m = k
                    while m < n and text[m] == "`":
                        m += 1
                    if m - k == run:
                        close = k
                        break
                    k = m
                else:
                    k += 1
            if close == -1:
                i = j
                continue
            out.append(render_text(text[plain_start:i]))
            code = text[j:close]
            if len(code) >= 2 and code[0] == " " and code[-1] == " " and code.strip():
                code = code[1:-1]
            out.append("<code>" + html.escape(code, quote=False).replace("*", "&#42;") + "</code>")
            i = close + run
            plain_start = i
        else:
            i += 1
    out.append(render_text(text[plain_start:]))
    return BOLD_RE.sub(r"<strong>\1</strong>", "".join(out))


def split_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def is_block_start(line):
    s = line.lstrip(" ")
    return (
        bool(ITEM_RE.match(line))
        or s.startswith("```")
        or s.startswith("#")
        or s.startswith("|")
    )


def parse_blocks(lines, tight=False):
    out = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        fm = FENCE_RE.match(line)
        if fm:
            base = len(fm.group(1))
            lang = line.strip()[3:].strip()
            i += 1
            body = []
            while i < n and not FENCE_RE.match(lines[i]):
                body.append(lines[i][base:] if lines[i][:base].strip() == "" else lines[i])
                i += 1
            i += 1
            cls = f' class="lang-{html.escape(lang)}"' if lang else ""
            code = html.escape("\n".join(body), quote=False)
            out.append(f'<div class="code"><pre><code{cls}>{code}</code></pre></div>')
            continue
        s = line.strip()
        if s.startswith("|"):
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            head, body = rows[0], [r for r in rows[1:] if not all(re.fullmatch(r":?-+:?", c) for c in r)]
            th = "".join(f"<th>{inline(c)}</th>" for c in head)
            trs = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
            out.append(f'<div class="table"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')
            continue
        if s.startswith("### "):
            out.append(f"<h4>{inline(s[4:])}</h4>")
            i += 1
            continue
        im = ITEM_RE.match(line)
        if im:
            base = len(im.group(1))
            ordered = im.group(2)[0].isdigit()
            start = int(im.group(2)[:-1]) if ordered else 1
            items = []
            while i < n:
                j = i
                while j < n and not lines[j].strip():
                    j += 1
                m = ITEM_RE.match(lines[j]) if j < n else None
                if not m or len(m.group(1)) != base or m.group(2)[0].isdigit() != ordered:
                    break
                i = j
                first = m.group(3)
                i += 1
                rest = []
                while i < n:
                    l2 = lines[i]
                    if not l2.strip():
                        j = i
                        while j < n and not lines[j].strip():
                            j += 1
                        if j < n and indent_of(lines[j]) > base:
                            rest.extend(lines[i:j])
                            i = j
                            continue
                        break
                    if indent_of(l2) > base:
                        rest.append(l2)
                        i += 1
                        continue
                    break
                nonblank = [indent_of(r) for r in rest if r.strip()]
                cut = min(nonblank) if nonblank else 0
                body = [first] + [r[cut:] if r.strip() else "" for r in rest]
                # continuation lines that are not block starts join the first paragraph
                para = [body[0]]
                k = 1
                while k < len(body) and body[k].strip() and not is_block_start(body[k]):
                    para.append(body[k].strip())
                    k += 1
                html_item = inline(" ".join(para))
                if k < len(body):
                    html_item += parse_blocks(body[k:])
                items.append(f"<li>{html_item}</li>")
            tag = "ol" if ordered else "ul"
            st = f' start="{start}"' if ordered and start != 1 else ""
            out.append(f"<{tag}{st}>" + "".join(items) + f"</{tag}>")
            continue
        para = []
        while i < n and lines[i].strip() and not is_block_start(lines[i]):
            para.append(lines[i].strip())
            i += 1
        if not para:
            para.append(lines[i].strip())
            i += 1
        text = inline(" ".join(para))
        cls = ' class="label"' if re.fullmatch(r"(Quiz|Notes)(\s*\(.*\))?:", " ".join(para)) else ""
        out.append(f"<p{cls}>{text}</p>")
    return "".join(out)


def build(notes_dir):
    chapters = []
    for path in sorted(pathlib.Path(notes_dir).glob("ch[0-9][0-9].md")):
        lines = path.read_text(encoding="utf-8").splitlines()
        m = re.match(r"# Chapter (\d+): (.+)", lines[0])
        num, title = int(m.group(1)), m.group(2).strip()
        lessons = []
        cur = None
        for line in lines[1:]:
            hm = re.match(r"## (\d+)\.(\d+) (.+)", line)
            if hm:
                cur = {"num": f"{hm.group(1)}.{hm.group(2)}", "id": f"l{hm.group(1)}-{hm.group(2)}",
                       "title": hm.group(3).strip(), "lines": []}
                lessons.append(cur)
            elif cur is not None:
                cur["lines"].append(line)
        chapters.append({"num": num, "title": title, "lessons": lessons})
    return chapters


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("notes_dir")
    ap.add_argument("template")
    ap.add_argument("out")
    ap.add_argument("--title", required=True)
    ap.add_argument("--title-html")
    ap.add_argument("--course", required=True)
    ap.add_argument("--course-url", required=True)
    ap.add_argument("--eyebrow", required=True)
    ap.add_argument("--go-version", required=True)
    ap.add_argument("--cert-url")
    ap.add_argument("--footer", default="Notes written lesson by lesson while completing the course.")
    ap.add_argument("--standalone", action="store_true", help="emit a complete HTML document")
    args = ap.parse_args()
    notes_dir, template, out = args.notes_dir, args.template, args.out
    chapters = build(notes_dir)
    total = sum(len(c["lessons"]) for c in chapters)
    measured = 0
    nav = []
    sections = []
    for c in chapters:
        nav.append(
            f'<li><a href="#ch{c["num"]:02d}"><span class="n">{c["num"]:02d}</span>'
            f'<span class="t">{html.escape(c["title"])}</span>'
            f'<span class="c">{len(c["lessons"])}</span></a></li>'
        )
        arts = []
        for l in c["lessons"]:
            raw = "\n".join(l["lines"])
            measured += len(re.findall(r"\bMeasured\b", raw))
            title = l["title"]
            quiz = "(quiz)" in title or re.search(r"^Quiz", raw, re.M) is not None
            title = title.replace(" (quiz)", "")
            body = parse_blocks(l["lines"])
            kind = '<span class="kind">Quiz</span>' if quiz else ""
            arts.append(
                f'<article class="lesson" id="{l["id"]}">'
                f'<h3><a class="num" href="#{l["id"]}">{l["num"]}</a> {inline(title)}{kind}</h3>'
                f'<div class="body">{body}</div></article>'
            )
        sections.append(
            f'<section class="chapter" id="ch{c["num"]:02d}">'
            f'<header class="ch-head"><span class="ch-num">Chapter {c["num"]}</span>'
            f'<h2>{html.escape(c["title"])}</h2>'
            f'<span class="ch-count">{len(c["lessons"])} lessons</span></header>'
            + "".join(arts)
            + "</section>"
        )
    page = pathlib.Path(template).read_text(encoding="utf-8")
    page = (
        page.replace("{{NAV}}", "".join(nav))
        .replace("{{SECTIONS}}", "".join(sections))
        .replace("{{TOTAL}}", str(total))
        .replace("{{CHAPTERS}}", str(len(chapters)))
        .replace("{{MEASURED}}", str(measured))
        .replace("{{TITLE_HTML}}", args.title_html or html.escape(args.title))
        .replace("{{TITLE}}", html.escape(args.title))
        .replace("{{EYEBROW}}", html.escape(args.eyebrow))
        .replace("{{COURSE_URL}}", html.escape(args.course_url))
        .replace("{{COURSE}}", html.escape(args.course))
        .replace("{{GO_VERSION}}", html.escape(args.go_version))
        .replace("{{FOOTER}}", html.escape(args.footer))
        .replace(
            "{{CERT_LINK}}",
            f'\n      <a href="{html.escape(args.cert_url)}" target="_blank" rel="noopener">Certificate</a>'
            if args.cert_url else "",
        )
    )
    page = page.replace("\ufffd", "&#xFFFD;")
    if args.standalone:
        page = STANDALONE_HEAD + page + "\n</html>\n"
    pathlib.Path(out).write_text(page, encoding="utf-8")
    print(f"chapters={len(chapters)} lessons={total} measured={measured} bytes={len(page)}")


if __name__ == "__main__":
    main()
