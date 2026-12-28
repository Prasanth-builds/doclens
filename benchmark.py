"""Run OCR on receipt pixels before opening the corresponding label."""

import io, json, re, subprocess
from collections import Counter
from PIL import Image, ImageOps
import pyarrow.parquet as pq
from dataset import source, save


def amount(value):
    # CORD uses several thousands separators. Compare digit strings in a common format.
    token = re.sub(r"[.,]00$", "", str(value).strip())
    digits = re.sub("[^0-9]", "", token)
    return int(digits) if digits else None


def extract(text):
    baseline = None
    candidates = []
    for line in text.splitlines():
        if re.search(r"sub\s*total|subtotal|total\s*(qty|item)", line, re.I):
            continue
        nums = re.findall(r"\d[\d.,]*", line)
        if not nums:
            continue
        value = amount(nums[-1])
        if not value:
            continue
        baseline = value
        if re.search(r"\b(grand\s*)?t[o0]tal\b|jumlah|amount due", line, re.I):
            candidates.append(value)
    return baseline, candidates[0] if len(set(candidates)) == 1 else None


def read(raw):
    with Image.open(io.BytesIO(raw)) as img:
        img = ImageOps.grayscale(ImageOps.exif_transpose(img))
        img.thumbnail((1050, 1450))
        buf = io.BytesIO()
        img.save(buf, "PNG")
    return subprocess.run(
        ["tesseract", "stdin", "stdout", "--psm", "6"],
        input=buf.getvalue(),
        capture_output=True,
        timeout=35,
        check=True,
    ).stdout.decode()


def main():
    stats = [Counter(), Counter()]
    skipped = 0
    file = pq.ParquetFile(source("receipts"))
    for i, batch in enumerate(file.iter_batches(batch_size=1)):
        row = batch.to_pylist()[0]
        predictions = extract(read(row["image"]["bytes"]))
        total = json.loads(row["ground_truth"])["gt_parse"].get("total", {})
        label = total.get("total_price") if isinstance(total, dict) else None
        if not isinstance(label, str) or amount(label) is None:
            skipped += 1
            continue
        for counts, prediction in zip(stats, predictions):
            counts[
                "review"
                if prediction is None
                else "correct"
                if prediction == amount(label)
                else "wrong"
            ] += 1
    results = {}
    for name, counts in zip(["Last number", "Total anchor"], stats):
        n = counts["correct"] + counts["wrong"]
        results[name] = dict(
            correct=counts["correct"],
            wrong=counts["wrong"],
            review=counts["review"],
            coverage=round(100 * n / sum(counts.values()), 2),
            precision=round(100 * counts["correct"] / n, 2) if n else None,
        )
    save(dict(rows=file.metadata.num_rows, unscorable=skipped, models=results))


if __name__ == "__main__":
    main()
