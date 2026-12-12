"""Content hash of the site stylesheet, appended to its link as ?v=<hash>.

Cloudflare caches /static/style.css for 4 hours (Cache-Control max-age=14400).
Hashing the file at startup gives every CSS change a new URL, so a deploy is
never served a stale stylesheet. Nothing to bump by hand.
"""

import hashlib
from pathlib import Path

_CSS = Path(__file__).parent / "static" / "style.css"

CSS_VERSION = hashlib.sha256(_CSS.read_bytes()).hexdigest()[:12]
