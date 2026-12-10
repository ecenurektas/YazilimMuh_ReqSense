"""ReqSense Bölüm 1-7 Markdown dokümanlarını kapak, içindekiler ve UML diyagramlarıyla PDF'e dönüştürür."""

from __future__ import annotations

import html
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

DOCS_DIR = Path(__file__).resolve().parent
OUTPUT_PDF = DOCS_DIR / "ReqSense-Proje-Raporu.pdf"

CHAPTER_FILES = [
    "01-proje-tanitimi.md",
    "02-gereksinim-analizi.md",
    "03-sistem-tasarimi.md",
    "04-gelistirme-sureci.md",
    "05-test-ve-dogrulama-raporu.md",
    "06-sonuc-ve-gelecek-calismalar.md",
    "07-kaynakca.md",
]

BROWSER_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


def _slugify_id(text: str, index: int) -> str:
    ascii_map = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")
    slug = re.sub(r"[^a-z0-9]+", "-", text.translate(ascii_map).lower()).strip("-")
    return f"sec-{index}-{slug[:40]}" if slug else f"sec-{index}"


def _format_inline(text: str) -> str:
    """Satır içi Markdown ifadelerini (kod, bağlantı, kalın, italik) HTML'e çevirir."""
    tokens: list[str] = []

    def _stash(raw_html: str) -> str:
        placeholder = f"\x00T{len(tokens)}\x00"
        tokens.append(raw_html)
        return placeholder

    # 1. Satır içi kod (`...`)
    def _code_repl(match: re.Match[str]) -> str:
        return _stash(f"<code>{html.escape(match.group(1))}</code>")

    text = re.sub(r"`([^`]+)`", _code_repl, text)

    # 2. Markdown bağlantıları [etiket](hedef)
    def _link_repl(match: re.Match[str]) -> str:
        label = match.group(1)
        url = match.group(2)
        if url.startswith("file:///"):
            return _stash(f"<code>{html.escape(label)}</code>")
        return _stash(
            f'<a href="{html.escape(url, quote=True)}">{html.escape(label)}</a>'
        )

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _link_repl, text)

    # 3. Kalan düz metni HTML kaçışla
    escaped = html.escape(text)

    # 4. Kalın ve italik
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"<em>\1</em>", escaped)
    escaped = re.sub(r"(?<!\w)_([^_]+?)_(?!\w)", r"<em>\1</em>", escaped)

    for idx, tok in enumerate(tokens):
        escaped = escaped.replace(f"\x00T{idx}\x00", tok)
    return escaped


def _split_table_row(line: str) -> list[str]:
    """Kaçışlı (\\|) hücre ayraçlarını koruyarak Markdown tablo satırını böler."""
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|") and not stripped.endswith("\\|"):
        stripped = stripped[:-1]
    placeholder = "\x00PIPE\x00"
    cells = stripped.replace("\\|", placeholder).split("|")
    return [cell.replace(placeholder, "|").strip() for cell in cells]


def _is_table_separator(line: str) -> bool:
    stripped = line.strip()
    if "|" not in stripped:
        return False
    cells = _split_table_row(stripped)
    return all(bool(re.fullmatch(r":?-{3,}:?", c)) for c in cells if c or len(cells) > 1)


def _markdown_to_html(
    md_text: str,
    toc_entries: list[tuple[int, str, str]],
    heading_counter: list[int],
) -> str:
    """Markdown içeriğini yapılandırılmış HTML'e dönüştürür."""
    lines = md_text.splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Kod veya Mermaid bloğu
        if stripped.startswith("```"):
            lang = stripped[3:].strip().lower()
            i += 1
            code_lines: list[str] = []
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            block_text = "\n".join(code_lines)
            if lang == "mermaid":
                out.append(f'<div class="mermaid-wrap"><div class="mermaid">{html.escape(block_text)}</div></div>')
            else:
                out.append(
                    f'<pre class="code-block"><code>{html.escape(block_text)}</code></pre>'
                )
            continue

        # Yatay çizgi
        if re.fullmatch(r"-{3,}|\*{3,}", stripped):
            out.append("<hr />")
            i += 1
            continue

        # Başlıklar
        h_match = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if h_match:
            level = len(h_match.group(1))
            title_raw = h_match.group(2).strip()
            heading_counter[0] += 1
            sec_id = _slugify_id(title_raw, heading_counter[0])
            if level in (1, 2):
                toc_entries.append((level, sec_id, title_raw))
            out.append(f'<h{level} id="{sec_id}">{_format_inline(title_raw)}</h{level}>')
            i += 1
            continue

        # Blok alıntı
        if stripped.startswith(">"):
            quote_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                quote_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append(f"<blockquote><p>{_format_inline(' '.join(quote_lines))}</p></blockquote>")
            continue

        # Tablo
        if "|" in stripped and i + 1 < n and _is_table_separator(lines[i + 1]):
            headers = _split_table_row(lines[i])
            i += 2
            rows: list[list[str]] = []
            while i < n and "|" in lines[i] and lines[i].strip():
                rows.append(_split_table_row(lines[i]))
                i += 1
            th_html = "".join(f"<th>{_format_inline(cell)}</th>" for cell in headers)
            body_rows = []
            for row in rows:
                padded = row + [""] * (len(headers) - len(row))
                tds = "".join(f"<td>{_format_inline(cell)}</td>" for cell in padded[: len(headers)])
                body_rows.append(f"<tr>{tds}</tr>")
            out.append(
                f'<table><thead><tr>{th_html}</tr></thead><tbody>{"".join(body_rows)}</tbody></table>'
            )
            continue

        # Madde / Numaralı liste (iç içe destekli)
        list_match = re.match(r"^(\s*)(?:[-*]|(\d+)\.)\s+(.+)$", line)
        if list_match:
            is_ordered = list_match.group(2) is not None
            tag = "ol" if is_ordered else "ul"
            items_html: list[str] = []
            base_indent = len(list_match.group(1))
            while i < n:
                cur = lines[i]
                cur_stripped = cur.strip()
                if not cur_stripped:
                    break
                cur_match = re.match(r"^(\s*)(?:[-*]|(\d+)\.)\s+(.+)$", cur)
                if cur_match:
                    indent = len(cur_match.group(1))
                    item_ordered = cur_match.group(2) is not None
                    if indent > base_indent:
                        sub_items: list[str] = []
                        sub_tag = "ol" if item_ordered else "ul"
                        while i < n:
                            sub_match = re.match(r"^(\s*)(?:[-*]|(\d+)\.)\s+(.+)$", lines[i])
                            if not sub_match or len(sub_match.group(1)) <= base_indent:
                                break
                            sub_items.append(f"<li>{_format_inline(sub_match.group(3))}</li>")
                            i += 1
                        if items_html:
                            items_html[-1] = items_html[-1].replace(
                                "</li>", f"<{sub_tag}>{''.join(sub_items)}</{sub_tag}></li>"
                            )
                        else:
                            items_html.append(f"<li><{sub_tag}>{''.join(sub_items)}</{sub_tag}></li>")
                        continue
                    if item_ordered != is_ordered:
                        break
                    items_html.append(f"<li>{_format_inline(cur_match.group(3))}</li>")
                    i += 1
                elif cur.startswith("  ") and items_html:
                    items_html[-1] = items_html[-1].replace(
                        "</li>", f" {_format_inline(cur_stripped)}</li>"
                    )
                    i += 1
                else:
                    break
            out.append(f"<{tag}>{''.join(items_html)}</{tag}>")
            continue

        # Paragraf
        para_lines: list[str] = []
        while i < n:
            cur = lines[i]
            cur_s = cur.strip()
            if (
                not cur_s
                or cur_s.startswith("#")
                or cur_s.startswith("```")
                or cur_s.startswith(">")
                or re.fullmatch(r"-{3,}|\*{3,}", cur_s)
                or re.match(r"^(\s*)(?:[-*]|(\d+)\.)\s+(.+)$", cur)
                or ("|" in cur_s and i + 1 < n and _is_table_separator(lines[i + 1]))
            ):
                break
            para_lines.append(cur_s)
            i += 1
        out.append(f"<p>{_format_inline(' '.join(para_lines))}</p>")

    return "\n".join(out)


def _find_browser() -> str:
    for candidate in BROWSER_CANDIDATES:
        if Path(candidate).exists():
            return candidate
    for name in ("chrome", "msedge"):
        found = shutil.which(name)
        if found:
            return found
    raise FileNotFoundError("PDF üretimi için Chrome veya Edge tarayıcısı bulunamadı.")


def build_pdf() -> Path:
    toc_entries: list[tuple[int, str, str]] = []
    heading_counter = [0]
    chapters_html: list[str] = []

    for idx, filename in enumerate(CHAPTER_FILES):
        md_path = DOCS_DIR / filename
        md_content = md_path.read_text(encoding="utf-8")
        body_html = _markdown_to_html(md_content, toc_entries, heading_counter)
        cls = "chapter first-chapter" if idx == 0 else "chapter"
        chapters_html.append(f'<section class="{cls}">{body_html}</section>')

    toc_rows = []
    for level, sec_id, title in toc_entries:
        cls = "toc-h1" if level == 1 else "toc-h2"
        toc_rows.append(
            f'<li class="{cls}"><a href="#{sec_id}">{html.escape(title)}</a></li>'
        )

    full_html = f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <title>ReqSense — Yazılım Mühendisliği Proje Raporu</title>
  <style>
    @page {{
      size: A4;
      margin: 20mm 16mm 20mm 16mm;
    }}
    * {{
      box-sizing: border-box;
    }}
    body {{
      font-family: "Segoe UI", "Liberation Sans", Arial, sans-serif;
      color: #1e293b;
      font-size: 10.2pt;
      line-height: 1.58;
      margin: 0;
      padding: 0;
    }}
    .cover {{
      min-height: 245mm;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      padding: 24mm 12mm 16mm 12mm;
      border: 1.5pt solid #e2e8f0;
      border-top: 6pt solid #4f46e5;
      border-radius: 6pt;
      background: #f8fafc;
      page-break-after: always;
    }}
    .cover-badge {{
      display: inline-block;
      background: #eef2ff;
      color: #3730a3;
      font-weight: 700;
      font-size: 9pt;
      padding: 4pt 10pt;
      border-radius: 4pt;
      letter-spacing: 0.04em;
      text-transform: uppercase;
    }}
    .cover h1 {{
      font-size: 28pt;
      line-height: 1.18;
      color: #0f172a;
      margin: 14pt 0 8pt 0;
      border: none;
      padding: 0;
    }}
    .cover-sub {{
      font-size: 13pt;
      color: #475569;
      margin: 0 0 18pt 0;
    }}
    .cover-meta {{
      width: 100%;
      border-collapse: collapse;
      margin-top: 20pt;
      background: #ffffff;
    }}
    .cover-meta td {{
      padding: 8pt 12pt;
      border: 1pt solid #cbd5e1;
      font-size: 10pt;
    }}
    .cover-meta td:first-child {{
      width: 34%;
      font-weight: 700;
      color: #334155;
      background: #f1f5f9;
    }}
    .toc-page {{
      page-break-after: always;
    }}
    .toc-title {{
      font-size: 18pt;
      color: #0f172a;
      border-bottom: 2pt solid #4f46e5;
      padding-bottom: 6pt;
      margin-bottom: 14pt;
    }}
    .toc-list {{
      list-style: none;
      padding: 0;
      margin: 0;
    }}
    .toc-list li {{
      margin: 4pt 0;
    }}
    .toc-list a {{
      color: #1e293b;
      text-decoration: none;
    }}
    .toc-h1 {{
      font-weight: 700;
      font-size: 10.8pt;
      margin-top: 10pt !important;
      color: #312e81;
    }}
    .toc-h2 {{
      padding-left: 16pt;
      font-size: 9.8pt;
      color: #475569;
    }}
    .chapter {{
      page-break-before: always;
    }}
    .first-chapter {{
      page-break-before: auto;
    }}
    h1 {{
      font-size: 18pt;
      color: #0f172a;
      border-bottom: 2pt solid #4f46e5;
      padding-bottom: 5pt;
      margin: 0 0 12pt 0;
      page-break-after: avoid;
    }}
    h2 {{
      font-size: 13pt;
      color: #1e3a8a;
      margin: 16pt 0 7pt 0;
      page-break-after: avoid;
      break-after: avoid;
    }}
    h3 {{
      font-size: 11pt;
      color: #0f172a;
      margin: 12pt 0 5pt 0;
      page-break-after: avoid;
      break-after: avoid;
    }}
    h4 {{
      font-size: 10.2pt;
      color: #334155;
      margin: 10pt 0 4pt 0;
      page-break-after: avoid;
    }}
    p {{
      margin: 0 0 8pt 0;
      text-align: left;
    }}
    p:has(+ .mermaid-wrap) {{
      page-break-after: avoid;
      break-after: avoid;
    }}
    ul, ol {{
      margin: 4pt 0 10pt 0;
      padding-left: 18pt;
    }}
    li {{
      margin: 3pt 0;
    }}
    hr {{
      border: none;
      border-top: 1pt solid #e2e8f0;
      margin: 12pt 0;
    }}
    blockquote {{
      margin: 8pt 0 10pt 0;
      padding: 8pt 12pt;
      border-left: 3.5pt solid #4f46e5;
      background: #f8fafc;
      color: #334155;
      break-inside: avoid;
    }}
    blockquote p {{
      margin: 0;
    }}
    code {{
      font-family: Consolas, "Courier New", monospace;
      font-size: 8.8pt;
      background: #f1f5f9;
      color: #0f172a;
      padding: 1pt 3.5pt;
      border-radius: 3pt;
    }}
    pre.code-block {{
      background: #0f172a;
      color: #f8fafc;
      padding: 10pt 12pt;
      border-radius: 5pt;
      font-size: 8.5pt;
      line-height: 1.45;
      white-space: pre-wrap;
      word-break: break-word;
      break-inside: avoid;
      margin: 8pt 0 12pt 0;
    }}
    pre.code-block code {{
      background: transparent;
      color: inherit;
      padding: 0;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      margin: 8pt 0 14pt 0;
      font-size: 8.9pt;
      break-inside: auto;
    }}
    thead {{
      display: table-header-group;
    }}
    tr {{
      break-inside: avoid;
    }}
    th, td {{
      border: 0.75pt solid #cbd5e1;
      padding: 5.5pt 7pt;
      text-align: left;
      vertical-align: top;
    }}
    th {{
      background: #f1f5f9;
      color: #0f172a;
      font-weight: 700;
    }}
    .mermaid-wrap {{
      margin: 10pt 0 14pt 0;
      padding: 10pt;
      border: 0.75pt solid #e2e8f0;
      border-radius: 5pt;
      background: #ffffff;
      text-align: center;
      break-inside: avoid;
      page-break-inside: avoid;
      overflow: hidden;
    }}
    .mermaid {{
      display: block;
      width: 100%;
      overflow: hidden;
    }}
    .mermaid svg {{
      display: block;
      margin: 0 auto;
      max-width: 100% !important;
      height: auto;
    }}
    a {{
      color: #4338ca;
      text-decoration: none;
    }}
  </style>
</head>
<body>
  <section class="cover">
    <div>
      <span class="cover-badge">Yazılım Mühendisliği Dönem Projesi Raporu</span>
      <h1>ReqSense</h1>
      <p class="cover-sub">
        Yapay Zekâ Destekli Yazılım Gereksinim Analizi, Belirsizlik Denetimi ve Agile Çıktı Üretim Sistemi
      </p>
    </div>

    <table class="cover-meta">
      <tr><td>Proje Adı</td><td>ReqSense (v1.0.0)</td></tr>
      <tr><td>Hazırlayan</td><td>Ecenur Ektaş</td></tr>
      <tr><td>Kurum</td><td>Kastamonu Üniversitesi — Bilgisayar / Yazılım Mühendisliği</td></tr>
      <tr><td>Teknoloji Yığını</td><td>Python 3.12, FastAPI, SQLite/SQLAlchemy, Google Gemini Interactions API, React 19, Vite 6, Tailwind CSS v4</td></tr>
      <tr><td>Doğrulama Durumu</td><td>39 / 39 Otomatik Pytest Başarılı · Vite Üretim Derlemesi Başarılı · Canlı Gemini API Doğrulandı</td></tr>
      <tr><td>Tarih</td><td>Aralık 2026</td></tr>
    </table>
  </section>

  <section class="toc-page">
    <h2 class="toc-title">İçindekiler</h2>
    <ul class="toc-list">
      {"".join(toc_rows)}
    </ul>
  </section>

  {"".join(chapters_html)}

  <script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"></script>
  <script>
    (async function renderAndFitMermaid() {{
      if (!window.mermaid) return;
      mermaid.initialize({{
        startOnLoad: false,
        theme: "default",
        securityLevel: "loose",
        er: {{ layoutDirection: "LR", entityPadding: 10, fontSize: 12 }},
        flowchart: {{ useMaxWidth: true }},
        class: {{ useMaxWidth: true }},
        sequence: {{ useMaxWidth: true }},
      }});
      await mermaid.run({{ querySelector: ".mermaid" }});

      const maxW = 630;
      const maxH = 580;
      document.querySelectorAll(".mermaid svg").forEach((svg) => {{
        const vb = svg.viewBox && svg.viewBox.baseVal;
        let w = vb && vb.width ? vb.width : 0;
        let h = vb && vb.height ? vb.height : 0;
        if (!w || !h) {{
          try {{
            const bbox = svg.getBBox();
            w = bbox.width || 600;
            h = bbox.height || 400;
          }} catch (_e) {{
            w = 600;
            h = 400;
          }}
        }}
        const scale = Math.min(1, maxW / w, maxH / h);
        const finalW = Math.round(w * scale);
        const finalH = Math.round(h * scale);
        svg.setAttribute("width", String(finalW));
        svg.setAttribute("height", String(finalH));
        svg.style.width = finalW + "px";
        svg.style.height = finalH + "px";
        svg.style.maxWidth = "100%";
        svg.style.display = "block";
        svg.style.margin = "0 auto";
      }});
      document.body.setAttribute("data-mermaid-ready", "true");
    }})();
  </script>
</body>
</html>
"""

    browser_exe = _find_browser()
    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".html",
        encoding="utf-8",
        delete=False,
        dir=str(DOCS_DIR),
    ) as tmp:
        tmp.write(full_html)
        tmp_html_path = Path(tmp.name)

    try:
        cmd = [
            browser_exe,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            "--virtual-time-budget=12000",
            f"--print-to-pdf={OUTPUT_PDF}",
            tmp_html_path.as_uri(),
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if result.returncode != 0 or not OUTPUT_PDF.exists():
            raise RuntimeError(
                f"PDF oluşturulamadı (kod={result.returncode}): {result.stderr or result.stdout}"
            )
    finally:
        tmp_html_path.unlink(missing_ok=True)

    return OUTPUT_PDF


if __name__ == "__main__":
    pdf_path = build_pdf()
    print(f"PDF olusturuldu: {pdf_path} ({pdf_path.stat().st_size} bayt)")
