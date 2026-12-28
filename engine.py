"""Reconcile quantity by order and SKU. Keep OCR lines as evidence."""
import re
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

DOCS = ('Order','Invoice','Receipt')


def render(path, kind, qty):
    image = Image.new('RGB',(1120,420),'white')
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype('DejaVuSansMono.ttf',44)
    lines = [kind.upper(), 'Order  47294', 'SKU       QTY', '7246       24', f'8592       {qty}']
    for n,line in enumerate(lines):
        draw.text((60,35+70*n),line,font=font,fill='#13273d')
    image.save(path)


def ocr(path):
    return subprocess.run(['tesseract',str(path),'stdout','--psm','6'],check=True,
                          timeout=15,capture_output=True,text=True).stdout


def parse(text):
    order, lines = None, {}
    for i,line in enumerate(text.splitlines(),1):
        match = re.fullmatch(r'Order\s+(\d+)',line.strip(),re.I)
        if match:
            if order is not None:
                raise ValueError('Ambiguous order number')
            order = match.group(1)
        item = re.fullmatch(r'(\d{4})\s+(\d+)',line.strip())
        if item:
            sku, qty = item.groups()
            if sku in lines:
                raise ValueError('Repeated SKU needs review')
            lines[sku] = dict(quantity=int(qty),line=i,source=line)
        elif line.strip() and not match and not re.fullmatch(
                r'(ORDER|INVOICE|RECEIPT|SKU\s+QTY)',line.strip(),re.I):
            raise ValueError(f'Unreadable line {i}: {line}')
    if not order or not lines:
        raise ValueError('Missing order number or line items')
    return order, lines


def reconcile(texts):
    if set(texts)!=set(DOCS):
        raise ValueError('Three documents required')
    parsed = {name:parse(texts[name]) for name in DOCS}
    orders = {order for order,_ in parsed.values()}
    if len(orders)!=1:
        raise ValueError('Order numbers disagree')
    result = []
    for sku in sorted(set.union(*(set(rows) for _,rows in parsed.values()))):
        evidence = {name:rows.get(sku) for name,(_,rows) in parsed.items()}
        values = [v['quantity'] for v in evidence.values() if v]
        state = 'Missing' if len(values)<3 else 'Conflict' if len(set(values))>1 else 'Match'
        result.append(dict(sku=sku,status=state,evidence=evidence))
    return dict(order=orders.pop(),items=result)


def demo(quantity=17):
    with tempfile.TemporaryDirectory() as tmp:
        texts = {}
        for name in DOCS:
            path = Path(tmp)/(name+'.png')
            render(path,name,quantity if name=='Receipt' else 12)
            texts[name] = ocr(path)
        return reconcile(texts)


if __name__ == '__main__':
    import argparse
    import json
    parser = argparse.ArgumentParser()
    parser.add_argument('files',nargs='*',help='Order, invoice and receipt images in that order')
    files = parser.parse_args().files
    if files and len(files)!=3:
        parser.error('Supply all three images')
    result = reconcile({k:ocr(v) for k,v in zip(DOCS,files)}) if files else demo()
    print(json.dumps(result,indent=2))
