#!/usr/bin/env bash
# Descarga PDFs/RAR del Codex de la Marca (Git LFS) y extrae texto por página.
# Uso: scripts/fetch-sources.sh fichero1.pdf fichero2.rar ...
set -euo pipefail
RAW="https://raw.githubusercontent.com/diacritica/codexlmde/master/codex/content/es/posts/downloads"
BASE="https://media.githubusercontent.com/media/diacritica/codexlmde/master/codex/content/es/posts/downloads"
ROOT="$(cd "$(dirname "$0")/.." && pwd)/sources"
mkdir -p "$ROOT/raw" "$ROOT/pdf" "$ROOT/text"
for f in "$@"; do
  raw="$ROOT/raw/$f"
  enc="$(printf %s "$f" | sed 's/ /%20/g')"
  # Unos ficheros están en LFS (media.) y otros como blob normal (raw.)
  [[ -s "$raw" ]] || curl -fsSL --retry 3 -o "$raw" "$BASE/$enc" \
    || curl -fsSL --retry 3 -o "$raw" "$RAW/$enc"
  case "$f" in
    *.pdf) [[ -e "$ROOT/pdf/$f" ]] || cp "$raw" "$ROOT/pdf/" ;;
    *.rar|*.zip)
      d="$ROOT/pdf/${f%.*}"; mkdir -p "$d"
      if [[ "$f" == *.rar ]] && command -v unrar >/dev/null; then
        unrar x -o+ -inul "$raw" "$d/" || echo "AVISO: no se pudo extraer $f" >&2
      else
        7z x -y -o"$d" "$raw" >/dev/null || echo "AVISO: no se pudo extraer $f (¿falta unrar?)" >&2
      fi ;;
  esac
done
# Texto por página: sources/text/<pdf>/NNNN.txt
find "$ROOT/pdf" -iname '*.pdf' -print0 | while IFS= read -r -d '' p; do
  name="$(basename "${p%.*}")"; out="$ROOT/text/$name"
  [[ -d "$out" ]] && continue
  mkdir -p "$out"
  n=$(pdfinfo "$p" 2>/dev/null | awk '/^Pages:/{print $2}')
  for ((i=1;i<=${n:-0};i++)); do
    pdftotext -f $i -l $i "$p" "$out/$(printf %04d $i).txt" 2>/dev/null || true
  done
  echo "$name: $n páginas, $(cat "$out"/*.txt | wc -w) palabras"
done
