#!/usr/bin/env -S python3 -I
"""Save one preview image from a public https address so an asset scout can look at it with Read.

Usage: orchestration/fetch_preview.py <https url>
Saves images only (checked by content, not by name), at most 8 MB, under work/asset_previews/.
"""
import hashlib, ipaddress, socket, sys, urllib.parse, urllib.request
from pathlib import Path

LIMIT = 8 * 1024 * 1024
FOLDER = Path(__file__).resolve().parent.parent / "work" / "asset_previews"


def check(url):
    u = urllib.parse.urlsplit(url)
    if u.scheme != "https" or not u.hostname:
        raise ValueError("only https addresses")
    for info in socket.getaddrinfo(u.hostname, 443):
        if not ipaddress.ip_address(info[4][0]).is_global:
            raise ValueError("only public hosts")


class Checked(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def kind(data):
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if data.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "gif"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    return None


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        check(argv[0])
        req = urllib.request.Request(argv[0], headers={"User-Agent": "asset-preview-fetch/1.0"})
        with urllib.request.build_opener(Checked).open(req, timeout=30) as r:
            data = r.read(LIMIT + 1)
    except (OSError, ValueError) as e:
        print(f"not saved: {e}", file=sys.stderr)
        return 1
    if len(data) > LIMIT or not kind(data):
        print("not saved: not an image, or larger than 8 MB", file=sys.stderr)
        return 1
    FOLDER.mkdir(parents=True, exist_ok=True)
    out = FOLDER / f"{hashlib.sha256(data).hexdigest()[:16]}.{kind(data)}"
    out.write_bytes(data)
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
