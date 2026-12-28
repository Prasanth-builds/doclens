from pathlib import Path
from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse
import engine

app = FastAPI(title="DocLens")


@app.get("/", response_class=HTMLResponse)
def dashboard():
    template = Path(__file__).with_name("benchmark.html").read_text()
    from json import loads, dumps

    data = dumps(loads(Path(__file__).with_name("report.json").read_text())).replace(
        "<", chr(92) + "u003c"
    )
    prefix, rest = template.split("const d=", 1)
    html = prefix + "const d=" + data + ", ctrl=" + rest.split(", ctrl=", 1)[1]
    return html.replace(
        "</footer>", '<a href="/lab">Original interactive lab</a></footer>'
    )


@app.get("/api/benchmark")
def benchmark():
    from json import loads

    return loads(Path(__file__).with_name("report.json").read_text())


@app.get("/lab", response_class=HTMLResponse)
def home():
    return Path(__file__).with_name("index.html").read_text()


@app.get("/api/run")
def run(quantity: int = Query(17, ge=10, le=29)):
    try:
        return engine.demo(quantity)
    except ValueError as error:
        return {"review": str(error)}
