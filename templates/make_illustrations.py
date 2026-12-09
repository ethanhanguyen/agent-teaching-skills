"""make_illustrations.py — the illustration lane orchestrator (spec v1.3).

Illustrations are no-dataset graphics: annotated conceptual schematics, visual
analogies, icon/stack diagrams, mechanism build-up stills. They are neither
data figures (no experiment backs them) nor flowcharts (Mermaid's territory,
still inline in the .md). Their honesty contract differs from data figures:
the PROVENANCE is the version-controlled source file, the QA is the shared
contact sheet, and they carry canon TERMS verbatim but NO numbers (there is
no dataset to verify a number against).

Source contract (every output must trace to a source, or the build fails):

    figures/src/illustrations/<stem>.excalidraw  -> Excalidraw JSON (default lane)
    figures/src/illustrations/<stem>.d2          -> D2 (architecture, icons)
    figures/src/illustrations/<stem>.py          -> Manim scene (math/geometry)
    figures/src/illustrations/<stem>.html        -> HTML/CSS card (typography/icons)

Outputs land next to the data figures — `figures/<stem>.svg` (+ `.png`) — and
register on the SAME QA ledger, so `make figures` ends with one contact sheet
covering everything. Stems are project-unique: a stem that collides with a
`figures/data/<stem>.csv` is a build error, never a silent overwrite.

Exporter commands + version pins live in figure_config.json → `illustration`
(never hardcoded). A missing exporter binary only fails the build when an
actual source needs that lane (lint-your-lanes for free, no forced installs).

Called from make_figures.py (`ill.render_all(cfg)`) so the contact sheet
includes both runs; also runs standalone (`python make_illustrations.py`).
"""
from __future__ import annotations

import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import figure_kit as fk

SRC_DIR = Path(__file__).resolve().parent
ILL_DIR = SRC_DIR / "illustrations"
FIG_DIR = SRC_DIR.parent
MANIM_MEDIA = FIG_DIR / ".manim_media"
# a .py file here is a Manim scene (one Scene subclass — the contract below)
LANE_BY_EXT = {".excalidraw": "excalidraw", ".d2": "d2",
               ".py": "manim", ".html": "html"}
MANIM_QUALITY = "l"  # stills iterate at low quality; ship with -qh upgrades


# ------------------------------------------------------------------ helpers
def _cfg_ill(cfg: dict, key: str):
    """Read illustration.<key> from the config — fails loudly on a typo."""
    section = cfg.get("illustration") or {}
    if not section:
        fk.error("figure_config.json has no 'illustration' section — add it "
                 "(copy templates/figure_config.json); never hardcode")
        return {}
    if key not in section:
        fk.error(f"figure_config.json: illustration.{key} missing — add it, "
                 "never hardcode")
        return {}
    return section[key]


def _run(cmd: list[str]) -> str:
    """Run an exporter; failure is a build error carrying the tool's own
    stderr tail (agent-debuggable — never a silent skip)."""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    except FileNotFoundError:
        fk.error(f"exporter not found: {cmd[0]!r} — is it installed? "
                 "(commands + version pins live in figure_config.json)")
        return ""
    except subprocess.TimeoutExpired:
        fk.error(f"exporter timed out after 300s: {shlex.join(cmd)}")
        return ""
    if r.returncode != 0:
        detail = (r.stderr or r.stdout or "").strip().splitlines()
        tail = " | ".join(detail[-3:]) if detail else "no output captured"
        fk.error(f"exporter failed (exit {r.returncode}): {shlex.join(cmd)} "
                 f"— {tail}")
    return r.stderr or ""


def _exporter_cmd(cfg: dict, lane: str) -> list[str]:
    exp = _cfg_ill(cfg, "exporters") or {}
    entry = exp.get(lane) or {}
    cmd = entry.get("cmd")
    if not cmd:
        fk.error(f"illustration lane {lane!r} has no illustration.exporters."
                 f"{lane}.cmd in figure_config.json — add it (pinned), "
                 "never hardcode")
        return []
    return shlex.split(cmd)


def _gate_lane(cfg: dict, lane: str, stem: str) -> bool:
    """A source config can't serve is a build error; a configured lane no
    source uses costs nothing (no forced installs)."""
    enabled = _cfg_ill(cfg, "enabled") or []
    if lane not in enabled:
        fk.error(f"illustration {stem!r} uses lane {lane!r} — not in "
                 "illustration.enabled; enable it or change the source")
        return False
    cmd = _exporter_cmd(cfg, lane)
    if not cmd:
        return False
    if shutil.which(cmd[0]) is None:
        print(f"figure-kit | warn | {stem} | lane {lane!r} binary "
              f"{cmd[0]!r} not on PATH — the run will fail if this lane "
              "is used", file=sys.stderr)
    return True


# ----------------------------------------------------------------- exporters
def _svg_to_png(svg: Path, png: Path, scale: float):
    """SVG → PNG rasterization for the contact sheet. Priority: resvg
    (deterministic, pixel-identical) → rsvg-convert → playwright (waits for
    fonts) → cairosvg. Returns (ok, warn|None); a missing rasterizer is a
    build error, never a silent svg-only output — data figures always emit
    PNG, the sheet must stay one look."""
    for tool, cmd in (
            ("resvg", ["resvg", "--zoom", str(scale), str(svg), str(png)]),
            ("rsvg-convert", ["rsvg-convert", "-z", str(scale),
                              str(svg), "-o", str(png)])):
        if shutil.which(tool):
            _run(cmd)
            return png.is_file(), None
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        try:
            import cairosvg  # type: ignore
        except ImportError:
            fk.error(f"no SVG rasterizer available for {svg.name} — install "
                     "resvg (brew install resvg), or playwright, or cairosvg")
            return False, None
        _run([sys.executable, "-c",
              f"import cairosvg; cairosvg.svg2png(url={str(svg)!r}, "
              f"write_to={str(png)!r}, scale={float(scale)!r})"])
        return png.is_file(), ("rasterized with cairosvg — install resvg for "
                               "deterministic pixel-identical output")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1400, "height": 1000},
                                device_scale_factor=float(scale))
        page.goto(svg.resolve().as_uri())
        page.evaluate("document.fonts.ready.then(() => true)")
        page.screenshot(path=str(png), full_page=True)
        browser.close()
    return png.is_file(), ("rasterized with playwright — install resvg for "
                           "deterministic pixel-identical output")


def _stderr_warn(stderr: str) -> list[str]:
    s = stderr.strip().splitlines()
    return [f"exporter stderr: {s[-1]}"] if s else []


def _export_excalidraw(src: Path, stem: str, cfg: dict):
    scale = int(_cfg_ill(cfg, "scale") or 2)
    cmd = _exporter_cmd(cfg, "excalidraw")
    svg, png = FIG_DIR / f"{stem}.svg", FIG_DIR / f"{stem}.png"
    warns: list[str] = []
    err = _run(cmd + [str(src), "--svg", "-o", str(svg)])
    warns += _stderr_warn(err)
    err = _run(cmd + [str(src), "-o", str(png), "--scale", str(scale)])
    warns += _stderr_warn(err)
    return svg, png, warns


def _export_d2(src: Path, stem: str, cfg: dict):
    scale = float(_cfg_ill(cfg, "scale") or 2)
    cmd = _exporter_cmd(cfg, "d2")
    svg, png = FIG_DIR / f"{stem}.svg", FIG_DIR / f"{stem}.png"
    _run(cmd + [str(src), "-o", str(svg)])
    ok, warn = _svg_to_png(svg, png, scale)
    return svg, png, ([warn] if warn else [])


def _export_manim(src: Path, stem: str, cfg: dict):
    cmd = _exporter_cmd(cfg, "manim")
    scenes = re.findall(r"^class\s+(\w+)\s*\(\s*\w*\.?\w*Scene\s*\)",
                        src.read_text(encoding="utf-8"), re.M)
    if len(scenes) != 1:
        fk.error(f"{src.name}: a Manim illustration file must define exactly "
                 f"ONE Scene subclass (found {len(scenes)}) — stills need an "
                 "unambiguous last frame")
        return None, None, []
    shutil.rmtree(MANIM_MEDIA, ignore_errors=True)
    _run(cmd + [f"-q{MANIM_QUALITY}", "-s", "-o", stem,
                "--media_dir", str(MANIM_MEDIA), str(src), scenes[0]])
    hits = sorted(MANIM_MEDIA.glob(f"**/{stem}.png")) \
        or sorted(MANIM_MEDIA.glob("**/*.png"))
    if not hits:
        fk.error(f"manim produced no PNG for {stem!r} (searched "
                 f"{MANIM_MEDIA}) — check the scene's final frame")
        return None, None, []
    png = FIG_DIR / f"{stem}.png"
    shutil.move(str(hits[-1]), png)
    shutil.rmtree(MANIM_MEDIA, ignore_errors=True)
    return None, png, ["manim shoots raster stills — PNG-only (accepted "
                       "fallback, spec §3); end the scene at the state the "
                       "text claims about"]


def _export_html(src: Path, stem: str, cfg: dict):
    scale = int(_cfg_ill(cfg, "scale") or 2)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        fk.error("html illustration lane needs playwright: "
                 "pip install playwright && playwright install chromium")
        return None, None, []
    png = FIG_DIR / f"{stem}.png"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900},
                                device_scale_factor=scale)
        page.goto(src.resolve().as_uri(), wait_until="networkidle")
        page.evaluate("document.fonts.ready.then(() => true)")
        target = page.locator("#figure")
        if target.count() == 0:
            target = page.locator("body")
        target.screenshot(path=str(png))
        browser.close()
    return None, png, ["html lane is raster (screenshot) — PNG-only; pin "
                       "the Chromium version for byte-stable re-runs"]


EXPORTERS = {"excalidraw": _export_excalidraw, "d2": _export_d2,
             "manim": _export_manim, "html": _export_html}


# ------------------------------------------------------------------ pipeline
def render_all(cfg: dict) -> None:
    """Render every illustration under figures/src/illustrations/ and register
    the results on the shared contact sheet. Idempotent; zero sources costs
    one note and nothing else."""
    if not ILL_DIR.is_dir():
        print("figure-kit | illustrations | no figures/src/illustrations/ — "
              "lane empty (mkdir + drop in a .excalidraw/.d2/.py/.html)")
        return
    # stem inventory — collisions are a build error, never an overwrite
    for src in sorted(ILL_DIR.iterdir()):
        if src.is_file() and (FIG_DIR / "data" / f"{src.stem}.csv").is_file():
            fk.error(f"illustration source stem {src.stem!r} collides with "
                     f"figures/data/{src.stem}.csv — rename one; a stem "
                     "identifies exactly one output family")
    errors_before = fk.error_count()
    sources = sorted(p for p in ILL_DIR.iterdir()
                     if p.is_file() and p.suffix in LANE_BY_EXT)
    for src in sources:
        stem, lane = src.stem, LANE_BY_EXT[src.suffix]
        fk.check_name(stem)
        if fk.error_count() > errors_before:
            continue  # this stem already reported (collision/typo)
        if not _gate_lane(cfg, lane, stem):
            continue
        print(f"figure-kit | illustration run | {stem} | lane={lane}")
        svg, png, warns = EXPORTERS[lane](src, stem, cfg)
        if png is None:
            if fk.error_count() == errors_before:
                fk.error(f"illustration {stem!r}: exporter produced no output")
            continue
        fk.register(png, svg, stem, warns)
        errors_before = fk.error_count()
    # stale outputs breed confusion (PITFALLS) — outputs without sources
    for out in sorted(list(FIG_DIR.glob("*.png")) + list(FIG_DIR.glob("*.svg"))):
        stem = out.stem
        if (FIG_DIR / "data" / f"{stem}.csv").is_file():
            continue  # a data figure — not this lane's business
        if any((ILL_DIR / f"{stem}{ext}").is_file() for ext in LANE_BY_EXT):
            continue
        print(f"figure-kit | warn | {out.name} | stale illustration output "
              "with no source under figures/src/illustrations/ — delete it",
              file=sys.stderr)


if __name__ == "__main__":
    _cfg = fk.init()
    render_all(_cfg)
    raise SystemExit(fk.finish())
