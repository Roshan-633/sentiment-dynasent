import sys
import urllib.request
import zipfile
from pathlib import Path

URL = "https://github.com/cgpotts/dynasent/raw/main/dynasent-v1.1.zip"

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT/"data" 
ZIP_PATH = DATA_DIR / "dynasent-v1.1.zip"
RAW_DIR = DATA_DIR / "raw"

EXPECTED_ROWS = {
    "round01-yelp-train": 94_459,
    "round01-yelp-dev": 3_600,
    "round01-yelp-test": 3_600,
    "round02-dynabench-train": 18_535,
    "round02-dynabench-dev": 720,
    "round02-dynabench-test": 720,
    "sst-dev-validated": 1_101
}

def download (url: str, dest: Path):
    if dest.exists():
        print(f"[skip] {dest.name} is already downloaded")
        return
    dest.parent.mkdir(parents = True,exist_ok=True)
    tmp = dest.with_suffix(".part") 
    print(f"[download] {url}")
    urllib.request.urlretrieve(url,tmp)
    tmp.replace(dest)
    print(f"[done] {dest.stat().st_size / 1e6:.1f} MB")

# .part is just a filename. It isn't a file format or a conversion, so it works for any file type: zip, mp4, mkv, jpg, anything.
# it renames tmp to dest. If dest already exists, it's silently overwritten.

def is_junk(name: str) -> bool:
    """macOS metadata files added when the zip was made on a Mac."""
    return "__MACOSX" in name or Path(name).name.startswith("._")

# this is a helper function added to filter out possible duplicate data coming from mac folders.

def extract(zip_path: Path, out_dir: Path) -> None:
    marker = out_dir / ".extracted"
    if marker.exists():
        print(f"[skip] already extracted to {out_dir}")
        return
    with zipfile.ZipFile(zip_path) as zf:
        members = [m for m in zf.namelist() if not is_junk(m)]
        zf.extractall(out_dir, members=members)
    marker.touch()
    print(f"[done] extracted to {out_dir}")

# The marker(a '.extracted' file) is only created after extractall succeeds, so it means "finished", not just "started".
# members= tells extractall to extract only those entries.

def count_rows(path: Path) -> int:
    with path.open(encoding="utf-8") as f:
        return sum(1 for line in f if line.strip())

# encoding="utf-8": important on Windows. Without it, Windows reads files using its old default encoding (cp1252), and a review containing an emoji or "é" can crash with UnicodeDecodeError.
# .strip() removes whitespace, and an empty string counts as False.


def check_counts(raw_dir: Path) -> bool:
    files = sorted(
        p for p in raw_dir.rglob("*.jsonl")
        if not is_junk(str(p))
    )
    all_ok = True
    found = set()
    for path in files:
        n = count_rows(path)
        key = next((k for k in EXPECTED_ROWS if k in path.name), None)
        if key is None:
            print(f"  {path.name:<45} {n:>7,}  (not in expected list)")
            continue
        found.add(key)
        expected = EXPECTED_ROWS[key]
        if n == expected:
            status = "OK"
        else:
            status = f"MISMATCH (expected {expected:,})"
            all_ok = False
        print(f"  {path.name:<45} {n:>7,}  {status}")
    for key in sorted(set(EXPECTED_ROWS) - found):
        print(f"  {key:<45} {'':>7}  MISSING")
        all_ok = False
    return all_ok

# rglob("*.jsonl"): a recursive glob that finds .jsonl files at any depth inside raw/. That's why we don't need to know the zip's folder structure.
# The __MACOSX / ._ filter: zips created on a Mac sometimes contain hidden copies named ._something.jsonl inside a __MACOSX/ folder. Those aren't data. If this zip has none, the filter simply does nothing.
# next((k for k in EXPECTED_ROWS if k in path.name), None): "give me the first key that appears inside this filename, or None if none does". "round01-yelp-train" is contained in "dynasent-v1.1-round01-yelp-train.jsonl", so it matches.


def main() -> None:
    download(URL, ZIP_PATH)
    extract(ZIP_PATH, RAW_DIR)
    print("\nRows per file:")
    if not check_counts(RAW_DIR):
        print("\nSome counts do not match the expected table.")
        sys.exit(1)
    print("\nAll split sizes match.")


if __name__ == "__main__":
    main()

# if __name__ == "__main__":: Python sets __name__ to "__main__" only when you run the file directly. If another file does import download_data (say, to reuse count_rows), main() won't fire and start downloading. Every script in src/ will end this way.
        