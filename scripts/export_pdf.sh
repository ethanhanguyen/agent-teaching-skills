#!/usr/bin/env bash
# export_pdf.sh — render learner-facing markdown to PDF (chapters, syllabus,
# quickref, one-pager). MD stays the source of truth; PDFs are build artifacts —
# never hand-edit them, always regenerate (same rule as MP3s and exported decks).
#
# Usage: export_pdf.sh <file.md> [more.md ...]   →  pdf/<name>.pdf
# Needs: uv (for md→html), any Chrome/Chromium (set CHROME=/path to override).
set -euo pipefail

OUT_DIR="${PDF_OUT_DIR:-pdf}"

CHROME_BIN="${CHROME:-}"
if [ -z "$CHROME_BIN" ]; then
  for c in \
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
    "/Applications/Chromium.app/Contents/MacOS/Chromium" \
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge" \
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"; do
    [ -x "$c" ] && CHROME_BIN="$c" && break
  done
fi
if [ -z "$CHROME_BIN" ]; then
  CHROME_BIN="$(command -v google-chrome || command -v chromium || true)"
fi
[ -n "$CHROME_BIN" ] || { echo "error: no Chrome/Chromium found (set CHROME=/path)" >&2; exit 1; }

mkdir -p "$OUT_DIR"

md_to_html() {
  # markdown → styled standalone HTML; Chrome prints it with @page margins.
  uv run --quiet --with markdown python - "$1" <<'PY'
import sys, re, html, markdown

text = open(sys.argv[1]).read()
# Stash code spans/fences verbatim (placeholder trick) so the placeholder
# escaping below can't touch them.
stash = []
def _stash(m):
    stash.append(m.group(0)); return f"\x00{len(stash)-1}\x00"
text = re.sub(r"```.*?```", _stash, text, flags=re.S)
text = re.sub(r"`[^`\n]+`", _stash, text)
# Cloze blanks ({{id::answer}}) collapse to write-in blanks on paper — the
# answer must stay in the sheet's own answer-key section. A PDF that prints
# the answer inside the blank is a leaked key (Tier-honesty rule).
text = re.sub(r"\{\{[A-Za-z0-9_]+::[^}]*\}\}", "_______", text)
# Angle-bracket placeholders (<X min>, <Title>) get parsed as raw HTML and
# silently eaten. Escape everything EXCEPT the few allowed raw tags.
parts = re.split(r'(</?(?:details|summary|br)\b[^>]*>)', text, flags=re.I)
text = "".join(p if i % 2 else p.replace("<", "&lt;").replace(">", "&gt;")
               for i, p in enumerate(parts))
body = markdown.markdown(
    text, extensions=["tables", "fenced_code"])
# Restore stashed code, escaped for HTML (fences as <pre><code>, spans as <code>).
for i, s in enumerate(stash):
    if s.startswith("```"):
        inner = re.sub(r"^```\S*[\t ]*\n?|\n?```$", "", s)
        body = body.replace(f"\x00{i}\x00",
                            "<pre><code>" + html.escape(inner) + "</code></pre>")
    else:
        body = body.replace(f"\x00{i}\x00",
                            "<code>" + html.escape(s[1:-1]) + "</code>")
css = """
body{font-family:Georgia,serif;max-width:44em;margin:2em auto;padding:0 1em;
     line-height:1.55;color:#1a1a1a;font-size:11pt}
h1,h2,h3,h4{font-family:-apple-system,'Helvetica Neue',Arial,sans-serif;line-height:1.25}
code,pre{font-family:'SF Mono',Menlo,Consolas,monospace;font-size:.88em}
pre{background:#f5f5f5;padding:.8em;border-radius:6px;white-space:pre-wrap;
    break-inside:avoid;overflow-x:auto}
code{background:#f5f5f5;padding:.1em .3em;border-radius:3px}
table{border-collapse:collapse;width:100%;margin:1em 0;font-size:.92em}
th,td{border:1px solid #bbb;padding:.4em .6em;text-align:left}
th{background:#f0f0f0}
img{max-width:100%}
blockquote{border-left:3px solid #bbb;margin:1em 0;padding:.2em 1em;color:#444}
hr{border:none;border-top:1px solid #ccc;margin:2em 0}
@page{margin:2cm}
"""
print("<!doctype html><html><head><meta charset='utf-8'>"
      f"<style>{css}</style></head><body>{body}"
      "<script>window.addEventListener('load',function(){"
      "document.querySelectorAll('details').forEach(function(d){d.open=true})});"
      "</script></body></html>")
PY
}

status=0
for f in "$@"; do
  if [ ! -f "$f" ]; then echo "error: not a file: $f" >&2; status=1; continue; fi
  name="$(basename "${f%.md}").pdf"
  out="$OUT_DIR/$name"
  if ! html="$(md_to_html "$f")"; then
    echo "error: md→html failed: $f (is uv installed?)" >&2; status=1; continue
  fi
  tmp_dir="$(mktemp -d "${TMPDIR:-/tmp}/export_pdf_XXXXXX")"
  tmp_html="$tmp_dir/page.html"
  printf '%s' "$html" > "$tmp_html"
  out_abs="$(cd "$OUT_DIR" && pwd)/$name"
  # String-only args everywhere; both header flags for old/new Chrome compat.
  "$CHROME_BIN" --headless --disable-gpu --no-pdf-header-footer \
    --print-to-pdf-no-header --print-to-pdf="$out_abs" \
    "file://$tmp_html" >/dev/null 2>&1 || true
  rm -rf "$tmp_dir"
  # Verify: %PDF magic + non-trivial size. A blank/failed export is the classic
  # silent failure — discovered by the learner, never by you.
  if [ -s "$out" ] && [ "$(head -c 4 "$out")" = "%PDF" ] \
     && [ "$(wc -c < "$out")" -gt 5000 ]; then
    echo "ok: $out ($(wc -c < "$out" | tr -d ' ') bytes) — still visually inspect (Phase 4)"
  else
    echo "error: export failed or suspiciously small: $out" >&2
    rm -f "$out"; status=1
  fi
done
exit $status
