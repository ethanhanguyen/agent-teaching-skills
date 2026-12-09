"""figure_kit.py — the figure factory contract, single shared implementation.

Repo-owned copy (doctor.sh refreshes it). The creating-training-figures
skill's contract, enforced mechanically here:

  - figures come from REAL data: `save()` refuses a figure whose data file
    (`figures/data/<name>.csv`, written by experiments.py) does not exist —
    figures from imagination are a build error, not a style choice
  - every setting lives in `figure_config.json` (same directory) — no magic
    numbers in code; a missing/invalid config or key fails loudly
  - every save logs one line; warnings print and are badged on the contact
    sheet — nothing is silent
  - `finish()` renders the QA contact sheet to
    `verify/qa_figures_contact_sheet.png` (one look covers all figures) and
    returns the process exit code (1 if any error was recorded)
  - illustrations (no-dataset graphics — Excalidraw/D2/Manim/HTML sources under
    `figures/src/illustrations/`) join the SAME ledger via `register()`: same
    contact sheet, same warnings, no CSV requirement (their provenance is the
    source file, enforced by make_illustrations.py)

Authoring pattern (see make_figures.py):

    import figure_kit as fk
    cfg = fk.init()                                   # config + shared style
    header, rows = fk.read_data("m01_chunk_recall")   # cached CSVs only
    fig, ax = fk.new_figure("m01_chunk_recall", figsize=(6.0, 3.2))
    ...plot real columns...
    fk.save(fig, "m01_chunk_recall")                  # svg+png + QA + log
    raise SystemExit(fk.finish())                     # sheet + summary + exit
"""
from __future__ import annotations

import csv
import json
import math
import re
import struct
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless — figures build under make/CI/agents
import matplotlib.pyplot as plt
from cycler import cycler

SRC_DIR = Path(__file__).resolve().parent
FIG_DIR = SRC_DIR.parent
DATA_DIR = FIG_DIR / "data"
SHEET_PATH = FIG_DIR.parent / "verify" / "qa_figures_contact_sheet.png"
CONFIG_PATH = SRC_DIR / "figure_config.json"
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")

_config: dict | None = None
_registry: list[dict] = []  # saved figures: {name, png, svg, warns}
_errors: list[str] = []


class FigureKitError(RuntimeError):
    """A figure-contract violation that must stop the build."""


def _fail(msg: str) -> None:
    raise FigureKitError(msg)


def error(msg: str) -> None:
    """Record + print a build error (finish() exits 1)."""
    _errors.append(msg)
    print(f"figure-kit | error | {msg}", file=sys.stderr)


def error_count() -> int:
    """Public error counter — sibling orchestrators (make_illustrations.py)
    track per-stem health without reaching into private state."""
    return len(_errors)


def _cfg(section: str, key: str):
    assert _config is not None, "init() must run first"
    try:
        return _config[section][key]
    except (KeyError, TypeError):
        _fail(f"{CONFIG_PATH}: missing required setting {section}.{key} — "
              "add it (see templates/figure_config.json), never hardcode")


def _check_name(name: str) -> None:
    if not NAME_RE.match(name):
        _fail(f"bad figure/data name {name!r} — use [A-Za-z0-9_-] only "
              "(the stem keys the .csv/.svg/.png/.params.json family)")


def check_name(name: str) -> None:
    """Public alias — make_illustrations.py enforces the same stem rules
    for illustration sources without reaching into private kit state."""
    _check_name(name)


# ---------------------------------------------------------------- config/setup
def init() -> dict:
    """Load figure_config.json, apply the shared style, log the config.

    Call once at the top of make_figures.py. Idempotent.
    """
    global _config
    if not CONFIG_PATH.is_file():
        _fail(f"{CONFIG_PATH} missing — every setting lives there "
              "(re-scaffold or copy templates/figure_config.json)")
    try:
        cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        _fail(f"{CONFIG_PATH} is not valid JSON: {e}")
    for section in ("style", "render", "qa"):
        if not isinstance(cfg.get(section), dict) or not cfg[section]:
            _fail(f"{CONFIG_PATH}: missing or empty '{section}' section")
    style, render = cfg["style"], cfg["render"]
    for required in ("font_size", "title_weight", "spines_off", "palette"):
        if required not in style:
            _fail(f"{CONFIG_PATH}: style.{required} missing — every setting "
                  "lives in the config, never as a code default")
    if not isinstance(style["palette"], list) or not style["palette"]:
        _fail(f"{CONFIG_PATH}: style.palette must be a non-empty color list")
    if "dpi" not in render or "formats" not in render:
        _fail(f"{CONFIG_PATH}: render needs at least dpi + formats")
    if render["formats"] not in (["svg", "png"], ["png", "svg"], ["svg"], ["png"]):
        _fail(f"{CONFIG_PATH}: render.formats must be a subset of "
              f"[svg, png], got {render['formats']!r}")
    # unknown keys warn — a typo'd setting must never silently no-op
    known = {"style": {"font_size", "title_weight", "spines_off", "palette"},
             "render": {"dpi", "formats", "default_figsize"},
             "qa": {"min_width_in", "min_height_in", "contact_sheet_columns",
                    "contact_sheet_cell_in", "contact_sheet_color",
                    "contact_sheet_warn_color", "contact_sheet_label_size"},
             "illustration": {"enabled", "scale", "exporters"}}
    for section, keys in known.items():
        for k in cfg.get(section, {}):
            if k not in keys:
                print(f"figure-kit | warn | config | {CONFIG_PATH}: "
                      f"unknown setting {section}.{k} — ignored (typo?)",
                      file=sys.stderr)
    _config = cfg
    # shared style — the coherent-set look comes from here, not per-figure code
    plt.rcParams.update({
        "font.size": style["font_size"],
        "axes.titleweight": style["title_weight"],
        "axes.spines.top": not style["spines_off"],
        "axes.spines.right": not style["spines_off"],
        "axes.prop_cycle": cycler(color=style["palette"]),
        "savefig.facecolor": "white",   # dark slides mount white figure cards
        "figure.facecolor": "white",
    })
    print(f"figure-kit | config | {CONFIG_PATH.name} | "
          f"{len(style)} style, {len(render)} render, {len(cfg['qa'])} qa keys")
    return cfg


# ---------------------------------------------------------------- data layer
def write_data(name: str, header: list[str], rows) -> Path:
    """Write figures/data/<name>.csv — the published figure.data contract
    (spec v1.2: CSV, header row = column names, params knobs address these).

    Called by experiments.py (make data); make_figures.py only reads.
    """
    _check_name(name)
    if not header or len(set(header)) != len(header):
        _fail(f"write_data({name!r}): header must be non-empty with unique "
              "column names")
    out_rows = [list(r) for r in rows]
    widths = {len(r) for r in out_rows}
    if widths and widths != {len(header)}:
        _fail(f"write_data({name!r}): row widths {sorted(widths)} != header "
              f"width {len(header)}")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    out = DATA_DIR / f"{name}.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(out_rows)
    print(f"figure-kit | data | {name}.csv | {len(out_rows)} rows × "
          f"{len(header)} cols")
    return out


def read_data(name: str) -> tuple[list[str], list[list]]:
    """Read figures/data/<name>.csv → (header, rows). Cells become floats
    when they parse, strings otherwise. This is the ONLY data source for
    figures — experiments never re-run inside make_figures.py."""
    path = DATA_DIR / f"{name}.csv"
    if not path.is_file():
        _fail(f"read_data({name!r}): {path} missing — run `make data` first "
              "(figures read cached data only; the experiment lives in "
              "experiments.py)")
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if not header:
            _fail(f"{path}: empty file (no header)")
        rows = [[_num(c) for c in row] for row in reader]
    if not rows:
        print(f"figure-kit | warn | {name}.csv | zero data rows — the "
              "figure will be empty", file=sys.stderr)
    return header, rows


def _num(cell: str):
    try:
        return float(cell)
    except ValueError:
        return cell


# ---------------------------------------------------------------- rendering
def new_figure(name: str, figsize=None):
    """Create (fig, ax) — figsize from the caller or render.default_figsize."""
    _check_name(name)
    size = tuple(figsize) if figsize is not None else tuple(_cfg("render", "default_figsize"))
    if len(size) != 2:
        _fail(f"new_figure({name!r}): figsize must be (width_in, height_in)")
    fig, ax = plt.subplots(figsize=size)
    return fig, ax


def save(fig, name: str, *, data: str | None = None) -> None:
    """Save the figure (config formats, tight bbox, white bg), run the
    mechanical QA checks, log one line per figure.

    `data` names the backing CSV stem (default: the figure name). A missing
    data file is a hard error — the figure cannot claim data it doesn't have.
    """
    _check_name(name)
    src = data if data is not None else name
    _check_name(src)
    csv_path = DATA_DIR / f"{src}.csv"
    if not csv_path.is_file():
        _fail(f"save({name!r}): data file {csv_path} missing — every figure "
              "plots real experiment data. Run `make data`, fix the name, or "
              "pass data=<stem> when the source CSV differs from the figure")
    dpi = _cfg("render", "dpi")
    formats = _cfg("render", "formats")
    written: list[str] = []
    paths: dict[str, Path] = {}
    for fmt in formats:
        p = FIG_DIR / f"{name}.{fmt}"
        fig.savefig(p, format=fmt, dpi=dpi, bbox_inches="tight")
        written.append(fmt)
        paths[fmt] = p
    warns = _qa_checks(fig)
    for w in warns:
        print(f"figure-kit | warn | {name} | {w}", file=sys.stderr)
    _registry.append({"name": name, "paths": paths, "warns": warns})
    status = "OK" if not warns else f"{len(warns)} warning(s)"
    print(f"figure-kit | figure | {name} | {'+'.join(written)} | "
          f"data={src}.csv | {status}")


# ------------------------------------------------------------ illustrations
def _png_dims(path: Path) -> tuple[int, int] | None:
    """PNG IHDR width/height via stdlib only — no new dependency."""
    try:
        with path.open("rb") as f:
            head = f.read(24)
    except OSError:
        return None
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def register(png, svg, name: str, warns: list[str] | None = None) -> None:
    """Register an ILLUSTRATION (no-dataset graphic) on the same QA ledger as
    data figures: it lands on the contact sheet and the summary counts it.

    The source contract is enforced by make_illustrations.py (a source file
    under figures/src/illustrations/ must produce every output); register()
    only checks the rendered assets. Illustrations carry canon TERMS verbatim
    but no numbers — there is no dataset to verify a number against.
    """
    _check_name(name)
    png_p, svg_p = Path(png), Path(svg)
    if not png_p.is_file():
        _fail(f"register({name!r}): {png_p} missing — the exporter did not "
              "write the PNG it promised (see make_illustrations.py logs)")
    warns = list(warns or [])
    px_floor = 100  # conservative px/inch baseline for the 50% shrink test
    dims = _png_dims(png_p)
    if dims:
        w, h = dims
        if (w < float(_cfg("qa", "min_width_in")) * px_floor
                or h < float(_cfg("qa", "min_height_in")) * px_floor):
            warns.append(f"illustration {w}x{h}px below the {px_floor}px/in "
                         "shrink-test floor — labels may not survive 50% zoom")
    else:
        warns.append("PNG header unreadable — could not size-check the render")
    paths: dict[str, Path] = {"png": png_p}
    if svg_p is not None and svg_p.is_file():
        paths["svg"] = svg_p
    elif svg_p is not None:
        warns.append(f"SVG {svg_p} missing though requested — shipping "
                     "PNG-only is the fallback, not the default (spec §3)")
    _registry.append({"name": name, "paths": paths, "warns": warns})
    status = "OK" if not warns else f"{len(warns)} warning(s)"
    print(f"figure-kit | illustration | {name} | "
          f"{'+'.join(sorted(paths))} | {status}")
    for w in warns:
        print(f"figure-kit | warn | {name} | {w}", file=sys.stderr)


def _qa_checks(fig) -> list[str]:
    """Mechanical, honest checks — the visual judgment stays with the
    contact-sheet look (render → look → fix is still mandatory)."""
    warns: list[str] = []
    w_in, h_in = (float(v) for v in fig.get_size_inches())
    min_w = float(_cfg("qa", "min_width_in"))
    min_h = float(_cfg("qa", "min_height_in"))
    if w_in < min_w or h_in < min_h:
        warns.append(f"figure {w_in:g}×{h_in:g}in below qa minimum "
                     f"{min_w:g}×{min_h:g}in — labels may not survive the "
                     "50% shrink test")
    if not any((ax.get_title() or ax.get_xlabel() or ax.get_ylabel())
               for ax in fig.axes):
        warns.append("no title/axis labels on any axes — an untitled figure "
                     "cannot anchor recall")
    if not any(ax.lines or ax.collections or ax.patches or ax.images
               for ax in fig.axes):
        warns.append("no plotted data found (lines/collections/patches/"
                     "images) — empty axes, did the plot call run?")
    return warns


# ---------------------------------------------------------------- close-out
def finish() -> int:
    """Render the QA contact sheet (verify/qa_figures_contact_sheet.png),
    print the summary, return the process exit code. Call as
    `raise SystemExit(fk.finish())` at the end of make_figures.py."""
    n = len(_registry)
    pngs = [r for r in _registry if r["paths"].get("png")]
    if _registry and not pngs:
        print("figure-kit | warn | contact sheet skipped — render.formats "
              "has no png to thumbnail", file=sys.stderr)
    if pngs:
        cols = int(_cfg("qa", "contact_sheet_columns"))
        if cols < 1:
            _fail(f"{CONFIG_PATH}: qa.contact_sheet_columns must be ≥ 1")
        cell_w, cell_h = (float(v) for v in _cfg("qa", "contact_sheet_cell_in"))
        warn_color = str(_cfg("qa", "contact_sheet_warn_color"))
        base_color = str(_cfg("qa", "contact_sheet_color"))
        label_pt = float(_cfg("qa", "contact_sheet_label_size"))
        nrows = math.ceil(len(pngs) / cols)
        sheet, axes = plt.subplots(
            nrows, cols, figsize=(cols * cell_w, nrows * cell_h), squeeze=False)
        for ax in axes.flat:
            ax.axis("off")
        for ax, r in zip(axes.flat, pngs):
            ax.imshow(plt.imread(r["paths"]["png"]))
            label = r["name"] + (f"  ⚠ {'; '.join(r['warns'])}" if r["warns"] else "")
            ax.set_title(label,
                         fontsize=label_pt,
                         color=warn_color if r["warns"] else base_color)
        SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
        sheet.savefig(SHEET_PATH, dpi=110, bbox_inches="tight")
        plt.close(sheet)
    total_warns = sum(len(r["warns"]) for r in _registry)
    print(f"figure-kit | summary | {n} figures | {total_warns} warnings | "
          f"{len(_errors)} errors | contact sheet: {SHEET_PATH}")
    return 1 if _errors else 0