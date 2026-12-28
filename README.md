# DocLens · Three documents, one disputed quantity

An invoice says 12 units. The receipt says 17. The demo creates three images, runs Tesseract OCR locally and links each disputed quantity to its source text.

| SKU | Order | Invoice | Receipt | Review |
|---|---:|---:|---:|---|
| 7246 | 24 | 24 | 24 | Match |
| 8592 | 12 | 12 | 17 | Conflict |

## Inspect the evidence

Change the received quantity to 12 and run again. Each item shows its original OCR text and line number. The parser rejects duplicate SKUs, mismatched order numbers and unrecognised rows. Missing items are flagged separately. A discrepancy can reflect a partial delivery or an OCR error and requires review.

To try your own compatible images, run `python engine.py order.png invoice.png receipt.png`. Use a document heading, an **Order 47294** line, a **SKU QTY** header and rows of four-digit product codes followed by integer quantities. See `render()` for the exact fixture layout.

The demo uses a constrained template and generated images. It has no general invoice accuracy claim. Identical OCR errors across documents can pass comparison. Keep customer records out of the repository.

## Run the experiment

Use Python 3.12 in a fresh virtual environment. Install Tesseract with English data and the DejaVu Sans Mono font first. On Ubuntu use `sudo apt install tesseract-ocr fonts-dejavu-core`.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python engine.py
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open [the demo](http://127.0.0.1:8000/) or [interactive API docs](http://127.0.0.1:8000/docs). Try this request in a second terminal.

```sh
curl 'http://127.0.0.1:8000/api/run?quantity=12'
```

For a containerised run, build with `docker build -t doclens .` and start with `docker run --rm -p 127.0.0.1:8000:8000 doclens`.

[Default API output](results.json) · [Implementation](engine.py) · [Tests](test_engine.py)

This is a local, AI-assisted portfolio experiment. Results describe the included examples only.
