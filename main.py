"""Drama Queen Houseplant — make.fun entry (round 3 rebuild, final round).

Writes a single dramatic, funny one-line complaint, in the voice of a
houseplant nobody has watered, to entry.txt in the output directory.
Stdlib only.
"""

import os
import stat

LINE = "You never watered me, so I ordered water on Uber Eats 11 days ago. The driver is still looking for my pot."


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTPUT_DIR")
    if not out_dir:
        raise SystemExit("error: neither MAKEFUN_OUTPUT_DIR nor OUTPUT_DIR is set")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        raise SystemExit("error: cannot create output dir %r: %s" % (out_dir, exc))
    if not os.path.isdir(out_dir):
        raise SystemExit("error: output path %r is not a directory" % out_dir)
    if not os.access(out_dir, os.W_OK):
        raise SystemExit("error: output dir %r is not writable" % out_dir)
    path = os.path.join(out_dir, "entry.txt")

    data = LINE.encode("utf-8")
    # Explicit gate validation: fail loudly with SystemExit (not assert,
    # which `python -O` strips) if the line busts the 140-char gate.
    # Check the UTF-8 byte length too — the tie-break scores raw bytes, so
    # a line of <=140 chars could still bust the byte budget with
    # multi-byte characters. Checked before any write, so a bad LINE can
    # never produce a bad entry.txt.
    if len(LINE) < 1:
        raise SystemExit("error: line is empty")
    if len(LINE) > 140:
        raise SystemExit(
            "error: line is %d characters, over the 140-char gate" % len(LINE)
        )
    if len(data) > 140:
        raise SystemExit(
            "error: line is %d bytes, over the 140-byte gate" % len(data)
        )
    assert LINE.strip(), "line must not be whitespace only"
    assert "\n" not in LINE and "\r" not in LINE, "line must be single-line"
    assert LINE == LINE.strip(), "line must not start or end with whitespace"
    assert all(ord(ch) >= 32 and ord(ch) != 127 for ch in LINE), "line must not contain control characters"
    assert data.decode("utf-8") == LINE, "line must survive a UTF-8 round-trip"
    assert not LINE.endswith((" ", "\t")), "trailing space would waste a byte on the tie-break"

    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        os.write(fd, data)
    finally:
        os.close(fd)
    os.chmod(path, 0o644)

    # Read-back verify: bytes, mode, and single-line content must match.
    with open(path, "rb") as f:
        back = f.read()
    assert back == data, "read-back bytes differ from LINE"
    assert len(back) == len(data), "read-back length %d != expected %d" % (len(back), len(data))
    assert len(back) == 106, "entry.txt must be exactly 106 bytes, got %d" % len(back)
    assert not back.endswith(b"\n") and not back.endswith(b"\r"), "entry.txt must not end with a newline"
    assert back == back.strip(), "entry.txt must not start or end with whitespace"
    mode = stat.S_IMODE(os.stat(path).st_mode)
    assert mode == 0o644, "entry.txt mode must be 0644, got %o" % mode
    text = back.decode("utf-8")
    assert text == LINE, "read-back text differs from LINE"
    assert text.count("\n") == 0, "entry.txt must be a single line"
    print("wrote %s (%d bytes, mode %o)" % (path, len(back), mode))


if __name__ == "__main__":
    main()
