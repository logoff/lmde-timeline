# Cronología de La Marca del Este
[![Publish page via GitHub Pages](https://github.com/logoff/lmde-timeline/actions/workflows/build.yml/badge.svg)](https://github.com/logoff/lmde-timeline/actions/workflows/build.yml)

https://logoff.github.io/lmde-timeline/

Cronología del mundo de *Aventuras en la Marca del Este*, extraída de los libros publicados en abierto en el
[Codex de la Marca](https://codexdelamarca.com/) ([repo](https://github.com/diacritica/codexlmde)). Cada
acontecimiento cita su fuente y página, con enlace a la ficha del libro en el Codex.

## Datos

- `data/timeline.yaml`: los acontecimientos. **El orden de la lista es el orden cronológico**, también para los que
  no tienen año. Cada uno tiene `date` (año C.V., y a.V. si viene de Xorandor) o `period` (tramo), uno o varios
  `sources` (libro, página impresa y pasaje) y, si hace falta, una `note` que explica una fecha deducida, una posición
  estimada o una contradicción entre fuentes.
- `data/sources.yaml`: los libros, con el desfase entre la página impresa y la del PDF. Los que no están en el Codex
  (D1 *Dioses y clérigos*) no llevan `codex` ni `file`: se citan sin enlace y con pasajes breves.
- Calendarios: C.V. (Calendario de Valion, empieza con la fundación de Esmeril) y a.V. (año de la Venganza, de los
  elfos oscuros). 1 a.V. = −70 C.V. y no hay año 0 (XR1, p. 7).

`npm run check` valida el esquema, que los ids sean únicos, que los libros existan y que los años vayan en orden.

## Extraer texto de los libros

```sh
scripts/fetch-sources.sh gazetteer.pdf G2-alameda.rar   # descarga a sources/ (ignorado por git) y extrae texto por página
scripts/scan-dates.py gazetteer                          # lista menciones con fecha: libro, página del PDF, contexto
```

Los RAR5 necesitan `unrar` (`sudo apt install unrar`).

### Publicaciones nuevas en el Codex

La Action `Vigilar el Codex` (`.github/workflows/codex-watch.yml`) se ejecuta cada día. Compara las fichas del
Codex con `data/codex-posts.txt` y, si hay nuevas, abre una issue con la etiqueta `codex` que incluye título,
categoría, enlace y el comando para descargarlas. También puede lanzarse a mano desde la pestaña Actions.

## Desarrollo

Con [just](https://github.com/casey/just):

```sh
just serve-site          # servidor de desarrollo en http://localhost:4321/lmde-timeline/
just preview-site        # valida, compila y sirve la versión estática
just build-site          # valida y compila en dist/
just docker-serve-site   # lo mismo que serve-site, en Docker (monta data/, src/ y public/ con recarga en vivo)
just docker-build-site   # valida y compila en dist/ con Docker
```

Sin just: `npm install`, `npm run dev`, `npm run check`, `npm run build`.

Cada push a `master` valida, compila y publica en la rama `gh-pages`.
