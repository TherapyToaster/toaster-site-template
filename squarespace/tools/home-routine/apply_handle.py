#!/usr/bin/env python3
"""Idempotent Home patch: rename Coty's X handle to @InsiderThreadsX.

Replaces these handles in visible text, alt text, and x.com / twitter.com
profile URLs (any path suffix is kept):

  InsiderNoThreat, noInsiderThreat,
  InsiderTreads, InisderTreads,          # earlier typo targets
  InisderThreadsX                        # typo of the real handle

The canonical replacement is always InsiderThreadsX (the live account).

Does NOT change:
  - the crew-card tagline "No insider threat."
  - SHA-pinned jsDelivr pfp filenames (.../insidernothreat.jpg etc.)
    unless you pass --pfp-url NEWURL, so the image keeps loading until
    the renamed file is pushed to tt-live and a new pin is available.

Usage:
  python3 apply_handle.py IN OUT
  python3 apply_handle.py IN OUT --pfp-url https://cdn.jsdelivr.net/gh/TherapyToaster/tt-live@SHA/crew/pfp-20261111/insiderthreadsx.jpg

IN may equal OUT. Safe to re-run on any Home version.

Standing chain: run after find-me-links/apply_discord.py and before
bgm/apply_home_bgm.py (apply_home_bgm.py is last in the chain). A
ticker-hours / spcx+cmg rebuild can land in any version; this script
only rewrites handle tokens, so it is safe on top of that.
"""
from __future__ import annotations

import argparse
import re
import sys

NEW = "InsiderThreadsX"

# Longest first so a typo that contains a shorter token is still one match.
# InsiderThreadsX is included so already-renamed text stays canonical.
OLD = (
    "InisderThreadsX",
    "InsiderThreadsX",
    "noInsiderThreat",
    "InsiderNoThreat",
    "InisderTreads",
    "InsiderTreads",
)
OLD_RE = "|".join(re.escape(h) for h in OLD)

# Profile URLs: x.com / twitter.com, optional www, optional @, then handle.
URL_RE = re.compile(
    r"(https?://(?:www\.)?(?:x|twitter)\.com/)(@?)(" + OLD_RE + r")(?![A-Za-z0-9_])",
    re.I,
)

# @handle or bare handle as a username token.
TOKEN_RE = re.compile(
    r"(@?)(" + OLD_RE + r")(?![A-Za-z0-9_])",
    re.I,
)

# Asset filename in a URL/path, e.g. .../insidernothreat.jpg
PFP_NAME_RE = re.compile(
    r"(?i)(?<=/)("
    + "|".join(
        re.escape(x)
        for x in (
            "insidernothreat",
            "noinsiderthreat",
            "insidertreads",
            "inisdertreads",
            "inisderthreadssx",  # typo safety; real typo is InisderThreadsX
            "inisderthreadsx",
        )
    )
    + r")(\.(?:jpg|jpeg|png|webp|gif))\b"
)

# Full img src whose path ends in one of those pfp filenames.
IMG_SRC_RE = re.compile(
    r'(src=")(https?://[^"]+/(?:insidernothreat|noinsiderthreat|insidertreads|inisdertreads|inisderthreadsx)\.(?:jpg|jpeg|png|webp|gif))(")',
    re.I,
)


def _is_filename_token(text: str, start: int, end: int) -> bool:
    """True if this handle is the basename of an image (or other) path."""
    if start > 0 and text[start - 1] == "/":
        rest = text[end : end + 8]
        if re.match(r"\.(?:jpg|jpeg|png|webp|gif|svg)\b", rest, re.I):
            return True
    return False


def apply(text: str, pfp_url: str | None = None) -> str:
    if pfp_url:
        text, n = IMG_SRC_RE.subn(r"\1" + pfp_url + r"\3", text)
        # If a src didn't match (unusual quoting), still rewrite the basename.
        if n == 0:
            text = PFP_NAME_RE.sub(r"insiderthreadsx\2", text)

    def url_sub(m: re.Match) -> str:
        return m.group(1) + m.group(2) + NEW

    text = URL_RE.sub(url_sub, text)

    def token_sub(m: re.Match) -> str:
        if _is_filename_token(text, m.start(2), m.end(2)):
            return m.group(0)
        return m.group(1) + NEW

    text = TOKEN_RE.sub(token_sub, text)
    return text


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("Usage:")[0].strip())
    p.add_argument("src")
    p.add_argument("dst")
    p.add_argument(
        "--pfp-url",
        default=None,
        help="Replace the crew pfp img src with this URL (after the new file is pushed and pinned).",
    )
    args = p.parse_args(argv)
    raw = open(args.src, encoding="utf-8").read()
    out = apply(raw, pfp_url=args.pfp_url)
    open(args.dst, "w", encoding="utf-8").write(out)
    old_hits = len(re.findall(r"(?i)InsiderNoThreat|noInsiderThreat|InsiderTreads|InisderTreads|InisderThreadsX", out))
    # Filename leftovers are expected without --pfp-url
    file_hits = len(PFP_NAME_RE.findall(out))
    print(
        f"patched {args.dst} chars={len(out)} remaining_old_tokens={old_hits} pfp_filename_hits={file_hits}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
