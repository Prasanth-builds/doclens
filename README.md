# DocLens · Receipt totals under uncertainty

**27 correct totals from 34 attempts** using keyword anchors on receipt scans. The baseline got 18 of 84 attempts right. The stricter rule abstained on 61 of 95 scorable receipts, so a human review queue remains essential.

![Interactive benchmark preview](benchmark.png)

**Explore the numbers** · [Download the standalone dashboard](https://github.com/Prasanth-builds/doclens/raw/refs/heads/main/benchmark.html) and open it locally. The packaged snapshot runs offline. No account or API key is required.

## How the benchmark works

Run Tesseract 5.5.0 locally on all 100 CORD v2 test images with English recognition, grayscale conversion, a 1050 × 1450 size cap and page segmentation mode 6. Predictions are computed from pixels before reading the annotations. Five documents lack a usable single string total under this parser and are excluded.

- Baseline picks the last positive numeric token after skipping subtotal and item-count lines.
- The anchored rule requires a unique amount from a line mentioning total, jumlah or amount due. Multiple conflicting values trigger review. Both rules use the same separator heuristic.
- Precision among attempts rose from 21.43% to 79.41%, but coverage fell from 88.42% to 35.79%. Seven accepted totals were wrong. The small benchmark measures normalised digits, with no guarantee of correct currency or decimal placement.

This is a routing study on a fixed test set. Keep human verification before posting expenses. The three-document matching lab is a separate synthetic workflow.

## Data and attribution

Park et al., [CORD v2](https://huggingface.co/datasets/naver-clova-ix/cord-v2), Consolidated Receipt Dataset, NAVER CLOVA, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived counts only. No scans, OCR transcripts or personal fields are published.

[Source URLs and SHA-256 checksums](dataset.py) · [Benchmark code](benchmark.py) · [Aggregate results](report.json) · [Benchmark tests](test_benchmark.py)

## Reproduce

Install Tesseract with English data and DejaVu Sans Mono first. On Ubuntu, run `sudo apt install tesseract-ocr fonts-dejavu-core`. Use Python 3.12 in a clean virtual environment. The demo and tests use checked-in summaries and local examples.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open the [dashboard](http://127.0.0.1:8000/), [JSON results](http://127.0.0.1:8000/api/benchmark), [interactive lab](http://127.0.0.1:8000/lab) or [API reference](http://127.0.0.1:8000/docs). The results endpoint serves a historical evaluation. It has no live production feed.

To rebuild the real-data report after reviewing the data terms, run `python benchmark.py`. It downloads the source to `~/.cache/portfolio-data` or your `DATA_HOME` directory, checks the file hash and writes `report.json`. Refresh the local server page for new results. The standalone HTML and screenshot preserve the published run. Keep the cache outside the repository.

For a containerised demo, run `docker build -t doclens .` then `docker run --rm -p 127.0.0.1:8000:8000 doclens`. The container serves the saved report and lab. Run the full benchmark in the Python environment above.

<details>
<summary>Original lab · separate illustrative example</summary>

### DocLens · Three documents, one disputed quantity

An invoice says 12 units. The receipt says 17. The demo creates three images, runs Tesseract OCR locally and links each disputed quantity to its source text.

| SKU | Order | Invoice | Receipt | Review |
|---|---:|---:|---:|---|
| 7246 | 24 | 24 | 24 | Match |
| 8592 | 12 | 12 | 17 | Conflict |

## Inspect the evidence

Change the received quantity to 12 and run again. Each item shows its original OCR text and line number. The parser rejects duplicate SKUs, mismatched order numbers and unrecognised rows. Missing items are flagged separately. A discrepancy can reflect a partial delivery or an OCR error and requires review.

To try your own compatible images, run `python engine.py order.png invoice.png receipt.png`. Use a document heading, an **Order 47294** line, a **SKU QTY** header and rows of four-digit product codes followed by integer quantities. See `render()` for the exact fixture layout.

The demo uses a constrained template and generated images. It has no general invoice accuracy claim. Identical OCR errors across documents can pass comparison. Keep customer records out of the repository.


</details>

AI-assisted portfolio project. Reported measurements are offline results on the specified data.
