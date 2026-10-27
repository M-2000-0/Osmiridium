#!/usr/bin/env python3
"""Offline smoke check: assert the web dashboards reference no external resources.

Fails when any dashboard HTML file:
  - loads a remote script/stylesheet/image/media/frame (src/href with http(s):// or //)
  - mentions a known CDN host anywhere (catches JS-injected <script src=...> too)
  - pulls CSS from the network (@import / url(http...))
  - references a local asset (src/href) that does not exist on disk

External <a href> navigation links are allowed (users click those deliberately);
the check targets resources a page loads by itself, which is what breaks offline /
air-gapped deployments. Exits 0 when clean, 1 with a detailed report otherwise.

Usage: python3 scripts/check_offline_dashboards.py [file.html ...]
       (no args = scan dashboard/**/*.html)
"""
import re
import sys
from pathlib import Path

# Hosts that indicate CDN/webfont/network pull — checked against the whole file so
# JS-injected loaders (e.g. `document.write('<script src="https://cdn…")`) are caught too.
CDN_HOSTS = [
    "cdn.tailwindcss.com",
    "unpkg.com",
    "cdn.jsdelivr.net",
    "cdnjs.cloudflare.com",
    "ajax.googleapis.com",
    "fonts.googleapis.com",
    "fonts.gstatic.com",
    "use.fontawesome.com",
    "ka-f.fontawesome.com",
    "esm.sh",
    "esm.run",
    "skypack.dev",
    "cdn.skypack.dev",
    "d3js.org",
    "code.jquery.com",
    "stackpath.bootstrapcdn.com",
    "maxcdn.bootstrapcdn.com",
    "raw.githack.com",
    "gitcdn.xyz",
    "cdn.staticfile.org",
    "cdnjs.com",
]

# Resource-loading attributes (NOT <a href>): anything a browser fetches on its own.
RESOURCE_TAG = re.compile(
    r"<(?:script|link|img|image|source|iframe|frame|video|audio|embed|track|object)\b[^>]*>",
    re.I,
)
URL_SCHEME = re.compile(r"""(?:src|href|poster|data)\s*=\s*(["'])\s*((?:https?:)?//[^"'\s]+)\1""", re.I)
CSS_REMOTE = re.compile(r"(@import\s+(?:url\s?\()?['\"]?\s*(?:https?:)?//)|(url\s?\(\s*['\"]?\s*(?:https?:)?//)", re.I)
# Local (non-scheme) src/href pointing at a file we should be able to find on disk.
LOCAL_REF = re.compile(
    r"""<(?:script|link|img|image|source|embed|track)\b[^>]*?\b(?:src|href)\s*=\s*["']([^"'#?][^"']*)["']""",
    re.I,
)
ALLOWED_LOCAL_PREFIXES = ("data:", "mailto:", "tel:", "#", "javascript:", "http://", "https://", "//")
# CSS url() references — e.g. self-hosted fonts via @font-face src:url(...).
CSS_URL = re.compile(r"url\(\s*['\"]?([^'\")]+)['\"]?\s*\)", re.I)
META_REFRESH_REMOTE = re.compile(r"""<meta[^>]+http-equiv\s*=\s*["']refresh["'][^>]+url=(https?://[^"'>]+)""", re.I)


def check_file(path: Path) -> list[str]:
    problems: list[str] = []
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return [f"{path}: not UTF-8 text; skipping"]

    # 1. Whole-file CDN host mentions (comments count — keep them out of the repo).
    for host in CDN_HOSTS:
        for i, line in enumerate(text.splitlines(), 1):
            if host in line:
                problems.append(f"{path}:{i}: references CDN host '{host}': {line.strip()[:120]}")

    # 2. Resource tags with remote URLs (src/href/poster/data = http(s):// or //).
    for m in RESOURCE_TAG.finditer(text):
        tag = m.group(0)
        line_no = text.count("\n", 0, m.start()) + 1
        for um in URL_SCHEME.finditer(tag):
            url = um.group(2)
            problems.append(f"{path}:{line_no}: remote resource URL '{url}' in tag: {tag[:120]}")

    # 3. CSS pulled over the network.
    for i, line in enumerate(text.splitlines(), 1):
        if CSS_REMOTE.search(line):
            problems.append(f"{path}:{i}: remote CSS import/url(): {line.strip()[:120]}")

    # 3b. Local CSS url() references must exist on disk (remote ones are caught above).
    for i, line in enumerate(text.splitlines(), 1):
        for m in CSS_URL.finditer(line):
            ref = m.group(1).strip()
            if ref.startswith(ALLOWED_LOCAL_PREFIXES):
                continue
            if ref.startswith(("http://", "https://", "//")):
                continue  # already flagged by the CSS_REMOTE rule
            asset = (path.parent / ref.split("?")[0].split("#")[0]).resolve()
            if not asset.is_file():
                problems.append(f"{path}:{i}: CSS url() asset not found: '{ref}'")

    # 4. Meta refresh to a remote URL.
    for m in META_REFRESH_REMOTE.finditer(text):
        problems.append(f"{path}: meta refresh to remote URL '{m.group(1)}'")

    # 5. Local asset references must exist on disk (catches renamed/moved files).
    for i, line in enumerate(text.splitlines(), 1):
        for m in LOCAL_REF.finditer(line):
            ref = m.group(1).strip()
            if ref.startswith(ALLOWED_LOCAL_PREFIXES):
                continue
            asset = (path.parent / ref.split("?")[0].split("#")[0]).resolve()
            if not asset.is_file():
                problems.append(f"{path}:{i}: local asset not found: '{ref}'")

    return problems


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    args = sys.argv[1:]
    if args:
        files = [Path(a) for a in args]
    else:
        dash = root / "dashboard"
        files = sorted(dash.glob("**/*.html")) if dash.is_dir() else []

    if not files:
        print("check-offline-dashboards: no HTML files found — nothing to check", file=sys.stderr)
        return 1

    problems: list[str] = []
    for f in files:
        if not f.is_file():
            problems.append(f"{f}: file does not exist")
            continue
        problems.extend(check_file(f))

    if problems:
        print(f"FAIL: offline check FAILED - {len(problems)} external-resource reference(s):", file=sys.stderr)
        for p in problems:
            print("  " + p, file=sys.stderr)
        print("\nDashboards must be fully self-contained: no CDN scripts, webfonts,", file=sys.stderr)
        print("remote images, or network CSS. Vendor assets under dashboard/ instead.", file=sys.stderr)
        return 1

    checked = ", ".join(str(f) for f in files)
    print(f"OK: offline check passed - {len(files)} dashboard(s) have no external references ({checked})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
