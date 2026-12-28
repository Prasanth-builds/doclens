from pathlib import Path
from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse
import engine

app = FastAPI(title='DocLens')


@app.get('/', response_class=HTMLResponse)
def home():
    return Path(__file__).with_name('index.html').read_text()


@app.get('/api/run')
def run(quantity: int = Query(17, ge=10, le=29)):
    try:
        return engine.demo(quantity)
    except ValueError as error:
        return {'review': str(error)}
