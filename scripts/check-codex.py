#!/usr/bin/env python3
"""Detecta publicaciones nuevas en el Codex de la Marca (github.com/diacritica/codexlmde).

Compara las fichas codex/content/es/posts/*.md del repo del Codex con data/codex-posts.txt.
Si hay nuevas, actualiza ese fichero y escribe en stdout un resumen en Markdown (cuerpo de la issue).
Sin novedades no escribe nada. Solo usa la biblioteca estándar; GITHUB_TOKEN (opcional) evita el
límite de peticiones anónimas de la API.

Uso: scripts/check-codex.py [--init]   (--init solo guarda el listado actual, sin informar)
"""
import json, os, re, sys, urllib.parse, urllib.request
from pathlib import Path

REPO = 'diacritica/codexlmde'
BRANCH = 'master'
PREFIX = 'codex/content/es/posts/'
STATE = Path(__file__).resolve().parent.parent / 'data' / 'codex-posts.txt'


def get(url, raw=False):
    headers = {'User-Agent': 'lmde-timeline-codex-watch'}
    if not raw:
        headers['Accept'] = 'application/vnd.github+json'
        if os.environ.get('GITHUB_TOKEN'):
            headers['Authorization'] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
        data = r.read().decode('utf-8-sig')
    return data if raw else json.loads(data)


def front_matter(md):
    """Lee los campos que interesan del front matter YAML sin depender de PyYAML."""
    md = md.replace('\r\n', '\n')  # las fichas del Codex usan CRLF
    m = re.match(r'\s*---\n(.*?)\n---', md, re.S)
    fm = m.group(1) if m else ''
    field = lambda k: (re.search(rf'^{k}:\s*"?(.*?)"?\s*$', fm, re.M) or [None, ''])[1]
    cats = re.search(r'^categories:\s*\n((?:\s*-\s*.*\n?)+)', fm, re.M)
    categories = [c.strip() for c in re.findall(r'-\s*(.*)', cats.group(1))] if cats else []
    return {
        'title': field('title'),
        'download': field('download').removeprefix('download:').strip(),
        'draft': field('draft').lower() == 'true',
        'categories': [c for c in categories if c],
    }


def main():
    tree = get(f'https://api.github.com/repos/{REPO}/git/trees/{BRANCH}?recursive=1')
    if tree.get('truncated'):
        sys.exit('El árbol del Codex viene truncado: hay que paginar por directorios.')
    posts = sorted(
        e['path'][len(PREFIX):] for e in tree['tree']
        if e['type'] == 'blob' and e['path'].startswith(PREFIX)
        and e['path'].endswith('.md') and '/' not in e['path'][len(PREFIX):]
        and not e['path'].endswith('_index.md')
    )
    known = set(STATE.read_text().splitlines()) if STATE.exists() else set()
    new = [p for p in posts if p not in known]
    save = lambda: STATE.write_text('\n'.join(posts) + '\n')
    if '--init' in sys.argv or not new:
        save()
        return

    lines = [f'{len(new)} publicación(es) nueva(s) en el [Codex de la Marca](https://codexdelamarca.com/):', '']
    for p in new:
        info = front_matter(get(f'https://raw.githubusercontent.com/{REPO}/{BRANCH}/{urllib.parse.quote(PREFIX + p)}', raw=True))
        slug = p.removesuffix('.md')  # Hugo usa el nombre del fichero como ruta
        cats = ', '.join(info['categories']) or 'sin categoría'
        lines.append(f"- **{info['title'] or slug}** ({cats}){' — borrador' if info['draft'] else ''}")
        lines.append(f'  - Ficha: https://codexdelamarca.com/posts/{urllib.parse.quote(slug.lower().replace(" ", "-"))}/')
        if info['download'].startswith('http'):
            lines.append(f"  - Descarga externa: {info['download']}")
        elif info['download']:
            lines.append(f"  - Para procesarlo: `scripts/fetch-sources.sh '{info['download']}'`")
    lines += ['', 'Las categorías «Comunidad» y «La Marca Estelar» no se usan para la cronología.']
    # El estado se guarda solo cuando el informe está completo: si algo falla, mañana se vuelve a avisar.
    save()
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
