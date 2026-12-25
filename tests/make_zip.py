"""Rebuilds the download files from skills/founder-fundraising-outreach. Same input, same bytes."""
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "founder-fundraising-outreach"
SKILL = os.path.join(ROOT, "skills", NAME)

if __name__ == "__main__":
    files = []
    for base, dirs, names in os.walk(SKILL):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        files += [os.path.join(base, n) for n in sorted(names)]
    for ending in (".zip", ".skill"):
        with zipfile.ZipFile(os.path.join(ROOT, NAME + ending), "w", zipfile.ZIP_DEFLATED) as z:
            for path in sorted(files):
                info = zipfile.ZipInfo(NAME + "/" + os.path.relpath(path, SKILL).replace(os.sep, "/"), (2026, 12, 25, 0, 0, 0))
                info.external_attr = 0o644 << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                with open(path, "rb") as fh:
                    z.writestr(info, fh.read())
        print(NAME + ending, len(files), "files")
