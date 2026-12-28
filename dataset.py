"""Download only when explicitly running a benchmark. Never commit raw data."""

from pathlib import Path
import os, json, hashlib, shutil, urllib.request

HOME = Path(os.getenv("DATA_HOME", Path.home() / ".cache" / "portfolio-data"))
ROOT = Path(__file__).resolve().parent


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def source(key):
    url, checksum = SOURCES[key]
    HOME.mkdir(parents=True, exist_ok=True)
    path = HOME / key
    if not path.exists():
        temp = path.with_suffix(".part")
        with urllib.request.urlopen(url, timeout=180) as stream, temp.open("wb") as f:
            shutil.copyfileobj(stream, f)
        if digest(temp) != checksum:
            raise ValueError(
                "Source changed. Review the new release before updating the checksum."
            )
        temp.replace(path)
    if digest(path) != checksum:
        raise ValueError("Unexpected data file. Verify its SHA-256 checksum.")
    return path


def save(report):
    body = json.dumps(report, indent=2, allow_nan=False)
    (ROOT / "report.json").write_text(body + "\n")
    print(body[:800])


SOURCES = {
    "receipts": [
        "https://huggingface.co/datasets/naver-clova-ix/cord-v2/resolve/main/data/test-00000-of-00001-9c204eb3f4e11791.parquet",
        "51c65f1788faff392abe2a0b55b023eb23e9be551c509138eaa3a832514224e7",
    ]
}
