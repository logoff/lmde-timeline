#!/usr/bin/env python3
"""Lista menciones con fecha en sources/text/<libro>/NNNN.txt (página PDF).
Uso: scripts/scan-dates.py [libro ...]  -> TSV: libro, pág_pdf, contexto"""
import re, sys, pathlib
NUM = r'(?:dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|veinte|treinta|cuarenta|cincuenta|cien|ciento?s?|mil|miles|varios|muchos|unos|pocos|[0-9]+)'
PAT = re.compile(r'''(
  \baños?\s+(?:de\s+la\s+(?:Luz|Venganza)\s+)?-?\d{1,4}\b
 |\b-?\d{1,4}\s*(?:C\.\s?V|a\.\s?V|E\.\s?E)\b
 |\bhace\s+(?:(?:unos|unas|más\s+de|casi|apenas|poco\s+más\s+de)\s+)?''' + NUM + r'''(?:\s+''' + NUM + r''')?\s+(?:años|siglos|décadas|generaciones|lunas|inviernos)
 |\bsiglo\s+[IVXL]+\b
 |\b(?:primer|segundo|tercer|cuarto|quinto)\s+siglo\b
 |\bEra\s+de\s+[A-ZÁÉÍÓÚ]\w+
)''', re.I | re.X)
root = pathlib.Path(__file__).resolve().parent.parent / 'sources' / 'text'
books = sys.argv[1:] or sorted(p.name for p in root.iterdir() if p.is_dir())
for b in books:
    for page in sorted((root / b).glob('*.txt')):
        t = re.sub(r'-\n(?=\w)', '', page.read_text(errors='replace'))
        t = re.sub(r'\s+', ' ', t)
        for m in PAT.finditer(t):
            s, e = max(0, m.start() - 160), min(len(t), m.end() + 160)
            print(f'{b}\t{int(page.stem)}\t…{t[s:e]}…')
