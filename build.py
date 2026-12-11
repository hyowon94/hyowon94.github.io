#!/usr/bin/env python3
"""
build.py — content/*.md + content/publications.bib  →  index.html, cv.html, publications_orcid.bib

Usage:  python build.py
Needs only the Python standard library (3.9+).
"""
import datetime
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
TEMPLATES = ROOT / "templates"
sys.stdout.reconfigure(encoding="utf-8")


# ----------------------------------------------------------------------------
# Minimal Markdown
# ----------------------------------------------------------------------------
def md_inline(s: str) -> str:
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s


def md_to_html(text: str) -> str:
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    out, para, items = [], [], []

    def flush_para():
        if para:
            out.append("<p>" + "<br>".join(md_inline(l) for l in para) + "</p>")
            para.clear()

    def flush_list():
        if items:
            out.append("<ul>" + "".join("<li>" + "<br>".join(md_inline(l) for l in i) + "</li>" for i in items) + "</ul>")
            items.clear()

    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip():
            flush_para(); flush_list(); continue
        if line.startswith("<"):                       # raw HTML block (e.g. injected publications)
            flush_para(); flush_list(); out.append(line); continue
        m = re.match(r"^(#{1,3})\s+(.*)", line)
        if m:
            flush_para(); flush_list()
            n = len(m.group(1)); out.append(f"<h{n}>{md_inline(m.group(2))}</h{n}>"); continue
        if line.strip() == "---":
            flush_para(); flush_list(); out.append("<hr>"); continue
        if re.match(r"^\s*[-*]\s+", line):
            flush_para(); items.append([re.sub(r"^\s*[-*]\s+", "", line)]); continue
        if items and line.startswith("  "):            # continuation line inside a list item
            items[-1].append(line.strip()); continue
        flush_list(); para.append(line)
    flush_para(); flush_list()
    return "\n".join(out)


# ----------------------------------------------------------------------------
# profile.md
# ----------------------------------------------------------------------------
def parse_photo_line(rest: str) -> dict:
    """'file.jpg | 2024.09 | en: caption | ko: caption | focus: 0.5,0.4' -> dict"""
    parts = [p.strip() for p in rest.split("|")]
    item = {"file": parts[0], "date": "", "en": "", "ko": "", "focus": (0.5, 0.45)}
    for p in parts[1:]:
        k, sep, v = p.partition(":")
        k = k.strip().lower()
        if sep and k in ("en", "ko"):
            item[k] = v.strip()
        elif sep and k == "focus":
            x, _, y = v.partition(",")
            item["focus"] = (float(x), float(y))
        elif p:
            item["date"] = p
    return item


def album_layout(n: int) -> list:
    """Which gallery slots are wide (span two columns): the first, and the last when
    that leaves an even number of normal slots so the two-column grid has no gap."""
    return [i == 0 or (i == n - 1 and n >= 4 and n % 2 == 0) for i in range(n)]


def parse_profile(text: str) -> dict:
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    prof = {"kv": {}, "intro": {}, "now": {"kv": {}, "en": "", "ko": ""}, "research": [], "timeline": [],
            "photos": {"hero": None, "footer": None, "album": []}}
    section, sub, kv = None, None, prof["kv"]
    for raw in text.splitlines():
        line = raw.rstrip()
        if line.startswith("## "):
            section = line[3:].strip().lower(); sub = None
            kv = prof["now"]["kv"] if section == "now" else prof["kv"]
            continue
        if line.startswith("### "):
            sub = line[4:].strip()
            if section == "research":
                en, _, ko = sub.partition("|")
                prof["research"].append({"title_en": en.strip(), "title_ko": (ko or en).strip(), "en": "", "ko": ""})
            continue
        if not line.strip() or line.startswith("# "):
            continue
        if section == "research" and prof["research"] and re.match(r"^\s*-\s*(en|ko):", line):
            m = re.match(r"^\s*-\s*(en|ko):\s*(.*)", line); prof["research"][-1][m.group(1)] = m.group(2).strip(); continue
        if section == "photos":
            m = re.match(r"^(hero|footer):\s*(.*)$", line.strip())
            if m:
                prof["photos"][m.group(1)] = parse_photo_line(m.group(2)); continue
            if line.lstrip().startswith("- "):
                prof["photos"]["album"].append(parse_photo_line(line.lstrip()[2:])); continue
        if section == "timeline" and line.lstrip().startswith("- "):
            parts = [p.strip() for p in line.lstrip()[2:].split("|")]
            item = {"period": parts[0], "en": "", "ko": ""}
            for p in parts[1:]:
                k, _, v = p.partition(":"); item[k.strip()] = v.strip()
            prof["timeline"].append(item); continue
        if sub in ("en", "ko") and section in ("intro", "now"):
            target = prof["intro"] if section == "intro" else prof["now"]
            target[sub] = (target.get(sub, "") + " " + line.strip()).strip(); continue
        m = re.match(r"^([\w.]+):\s*(.*)$", line)
        if m:
            kv[m.group(1)] = m.group(2).strip()
    return prof


# ----------------------------------------------------------------------------
# publications.bib
# ----------------------------------------------------------------------------
def parse_bib(text: str) -> list:
    text = re.sub(r"^%.*$", "", text, flags=re.M)
    entries = []
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,(.*?)\n\}", text, flags=re.S):
        e = {"type": m.group(1).lower(), "key": m.group(2)}
        for fm in re.finditer(r"(\w+)\s*=\s*\{((?:[^{}]|\{[^{}]*\})*)\}", m.group(3), flags=re.S):
            e[fm.group(1).lower()] = " ".join(fm.group(2).split())
        entries.append(e)
    return entries


def short_authors(author_field: str) -> str:
    """'An, Hyowon and Ha, Kyoochul' -> 'An H, Ha K';  'Kim, Hyoung Chan' -> 'Kim HC';  'Ko, Kyung-Seok' -> 'Ko K-S'"""
    out = []
    for a in re.split(r"\s+and\s+", author_field):
        if "," in a:
            fam, given = [x.strip() for x in a.split(",", 1)]
        else:
            parts = a.split(); fam, given = parts[-1], " ".join(parts[:-1])
        ini = " ".join("-".join(p[0] for p in g.split("-")) for g in given.split())
        out.append(f"{fam} {ini.replace(' ', '')}" if ini else fam)
    return ", ".join(out)


def highlight(s: str, patterns: str) -> str:
    for p in [p.strip() for p in patterns.split("|") if p.strip()]:
        s = re.sub(r"(?<![\w-])" + re.escape(p) + r"(?![\w-])", f"<b>{p}</b>", s)
    return s


def pub_cite(e: dict, lang: str, match: str) -> str:
    authors = e.get("author_ko") if (lang == "ko" and e.get("author_ko")) else short_authors(e.get("author", ""))
    journal = e.get("journal_ko") if (lang == "ko" and e.get("journal_ko")) else (e.get("journal") or e.get("booktitle", ""))
    vol = e.get("volume", "")
    if e.get("number"): vol += f"({e['number']})"
    pages = e.get("pages", "").replace("--", "–")
    bits = [f"<i>{html.escape(journal)}</i>"]
    if vol: bits.append(html.escape(vol))
    if pages: bits.append(html.escape(pages))
    if e.get("note"): bits.append(html.escape(e["note"]))
    cite = f"{highlight(html.escape(authors), match)}, {e.get('year','')} · " + ", ".join(bits)
    if e.get("doi"):
        cite += f' · <a href="https://doi.org/{e["doi"]}">doi: {e["doi"]}</a>'
    return cite


def pub_title(e: dict, lang: str) -> str:
    return html.escape(e.get("title_ko") if (lang == "ko" and e.get("title_ko")) else e.get("title", ""))


CATS = [("scie", "SCIE", "SCIE"), ("kci", "KCI", "KCI"), ("conference", "Conference", "학회 발표")]


def group_pubs(entries):
    groups = {}
    for e in entries:
        groups.setdefault(e.get("category", "other"), []).append(e)
    for g in groups.values():
        g.sort(key=lambda e: int(e.get("year", 0)), reverse=True)
    return groups


def pubs_site_html(entries, match) -> str:
    groups, out = group_pubs(entries), []
    for cat, en, ko in CATS:
        if cat not in groups: continue
        out.append(f'<h3><span lang="en">{en}</span><span lang="ko">{ko}</span></h3>')
        n = len(groups[cat])
        for e in groups[cat]:
            out.append(
                f'<article class="pub"><span class="num">[{n}]</span><div>'
                f'<div class="title"><span lang="en">{pub_title(e,"en")}</span><span lang="ko">{pub_title(e,"ko")}</span></div>'
                f'<div class="cite"><span lang="en">{pub_cite(e,"en",match)}</span><span lang="ko">{pub_cite(e,"ko",match)}</span></div>'
                f"</div></article>")
            n -= 1
    return "\n".join(out)


def pubs_cv_html(entries, lang, match) -> str:
    groups, out = group_pubs(entries), []
    out.append("<h2>" + ("Publications" if lang == "en" else "논문") + "</h2>")
    for cat, en, ko in CATS:
        if cat not in groups: continue
        out.append(f"<h3>{en if lang == 'en' else ko}</h3><ol reversed>")
        for e in groups[cat]:
            out.append(f'<li><span class="pt">{pub_title(e,lang)}</span><br><span class="pc">{pub_cite(e,lang,match)}</span></li>')
        out.append("</ol>")
    return "\n".join(out)


ORCID_FIELDS = ("author", "title", "journal", "booktitle", "year", "volume", "number", "pages", "doi", "note", "publisher", "url")


def orcid_bib(entries) -> str:
    out = ["% Generated by build.py — import this file at ORCID: Works > Add > Import BibTeX"]
    for e in entries:
        out.append(f"@{e['type']}{{{e['key']},")
        out += [f"  {k} = {{{e[k]}}}," for k in ORCID_FIELDS if e.get(k)]
        out[-1] = out[-1].rstrip(",")
        out.append("}\n")
    return "\n".join(out)


# ----------------------------------------------------------------------------
# Rendering
# ----------------------------------------------------------------------------
def bi(en: str, ko: str) -> str:
    return f'<span lang="en">{en}</span><span lang="ko">{ko}</span>'


def fill(template: str, ctx: dict) -> str:
    return re.sub(r"\{\{\s*([\w.:]+)\s*\}\}", lambda m: str(ctx.get(m.group(1), m.group(0))), template)


ICONS = {
    "orcid":    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M9 8v8M9 6v.5M12.5 8h2.2a4 4 0 0 1 0 8h-2.2z"/></svg>',
    "scholar":  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M2 10 12 4l10 6-10 6z"/><path d="M6 12.5V17c0 1.5 2.7 3 6 3s6-1.5 6-3v-4.5"/></svg>',
    "github":   '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M9 19c-4 1.5-4-2.5-6-3m12 5v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.2 4.2 0 0 0-.1-3.2s-1-.3-3.4 1.3a11.7 11.7 0 0 0-6 0C6.5 2.8 5.5 3.1 5.5 3.1a4.2 4.2 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21"/></svg>',
    "linkedin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M8 10v7M8 7v.5M12 17v-4a2 2 0 0 1 4 0v4M12 10v7"/></svg>',
    "email":    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>',
}


def cap(ph: dict, lang: str) -> str:
    """Gallery caption: 'caption · 2024.09' (either part may be missing)."""
    return " · ".join(x for x in (ph.get(lang), ph.get("date")) if x)


def social_html(kv: dict) -> str:
    links = []
    if kv.get("orcid"):    links.append(("ORCID", f"https://orcid.org/{kv['orcid']}", ICONS["orcid"]))
    if kv.get("scholar"):  links.append(("Google Scholar", kv["scholar"], ICONS["scholar"]))
    if kv.get("github"):   links.append(("GitHub", kv["github"], ICONS["github"]))
    if kv.get("linkedin"): links.append(("LinkedIn", kv["linkedin"], ICONS["linkedin"]))
    out = [f'<a href="{u}" aria-label="{n}" title="{n}" target="_blank" rel="noopener">{i}</a>' for n, u, i in links]
    if kv.get("email"):
        out.append(f'<button type="button" id="copy-email" data-email="{kv["email"]}" aria-label="Copy email address" title="{kv["email"]}">{ICONS["email"]}</button>')
    return "\n      ".join(out)


def build():
    prof = parse_profile((CONTENT / "profile.md").read_text(encoding="utf-8"))
    pubs = parse_bib((CONTENT / "publications.bib").read_text(encoding="utf-8"))
    kv, now = prof["kv"], prof["now"]["kv"]
    match = kv.get("author_match", "")
    today = datetime.date.today().isoformat()
    year = today[:4]

    ctx = {"today": today, "year": year}
    for k, v in kv.items():
        ctx[k] = v
    ctx["site_url_short"] = kv.get("site_url", "").replace("https://", "").replace("http://", "").rstrip("/")
    for base in ("name", "title", "role", "department", "institution", "hero_caption"):
        ctx[f"bi:{base}"] = bi(kv.get(f"{base}.en", ""), kv.get(f"{base}.ko", ""))
    ctx["bi:affiliation"] = bi(
        "<br>".join(x for x in (kv.get("role.en"), kv.get("department.en"), kv.get("institution.en")) if x),
        "<br>".join(x for x in (kv.get("role.ko"), kv.get("department.ko"), kv.get("institution.ko")) if x))
    ctx["social"] = social_html(kv)
    ctx["intro"] = bi(md_inline(prof["intro"].get("en", "")), md_inline(prof["intro"].get("ko", "")))
    ctx["now_title"] = bi(now.get("title.en", ""), now.get("title.ko", ""))
    ctx["now_desc"] = bi(md_inline(prof["now"]["en"]), md_inline(prof["now"]["ko"]))
    ctx["now_period"] = now.get("period", "")
    ctx["now_task"] = (f'<p class="task">{bi("<b>My part:</b> " + md_inline(now["task.en"]), "<b>담당:</b> " + md_inline(now["task.ko"]))}</p>'
                       if now.get("task.en") or now.get("task.ko") else "")
    ctx["now_meta"] = bi("<br>".join(x for x in (now.get("role.en"), now.get("funder.en")) if x),
                         "<br>".join(x for x in (now.get("role.ko"), now.get("funder.ko")) if x))
    ctx["research_cards"] = "\n".join(
        f'<article class="card"><h3>{bi(r["title_en"], r["title_ko"])}</h3><p>{bi(md_inline(r["en"]), md_inline(r["ko"]))}</p></article>'
        for r in prof["research"])
    ctx["timeline"] = "\n".join(
        f'<span class="when">{t["period"]}</span><span>{bi(md_inline(t["en"]), md_inline(t["ko"]))}</span>'
        for t in prof["timeline"])
    ctx["publications"] = pubs_site_html(pubs, match)
    album = prof["photos"]["album"]
    ctx["album"] = "\n".join(
        f'<a{" class=\"wide\"" if wide else ""} href="assets/photos/album/full/{i:02d}.jpg"'
        f' data-en="{html.escape(cap(ph, "en"))}" data-ko="{html.escape(cap(ph, "ko"))}">'
        f'<img src="assets/photos/album/{i:02d}.jpg" alt="{html.escape(ph["en"])}" loading="lazy" data-ph="album/{i:02d}.jpg"></a>'
        for i, (ph, wide) in enumerate(zip(album, album_layout(len(album))), 1))

    (ROOT / "index.html").write_text(fill((TEMPLATES / "index.html").read_text(encoding="utf-8"), ctx), encoding="utf-8")

    cv_ctx = dict(ctx)
    for lang in ("en", "ko"):
        md = (CONTENT / f"cv.{lang}.md").read_text(encoding="utf-8")
        md = md.replace("{{publications}}", pubs_cv_html(pubs, lang, match)).replace("{{today}}", today)
        cv_ctx[f"cv_{lang}"] = md_to_html(md)
    (ROOT / "cv.html").write_text(fill((TEMPLATES / "cv.html").read_text(encoding="utf-8"), cv_ctx), encoding="utf-8")

    (ROOT / "qr.html").write_text(fill((TEMPLATES / "qr.html").read_text(encoding="utf-8"), ctx), encoding="utf-8")
    (ROOT / "publications_orcid.bib").write_text(orcid_bib(pubs), encoding="utf-8")

    cats = {c: sum(1 for e in pubs if e.get("category") == c) for c, _, _ in CATS}
    print(f"index.html, cv.html, qr.html, publications_orcid.bib written  ·  publications: {cats}")


if __name__ == "__main__":
    build()
