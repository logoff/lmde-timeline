// Carga y valida data/timeline.yaml y data/sources.yaml. Lo usan la web (build) y scripts/validate.js.
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { parse } from 'yaml';
import { z } from 'zod';

// Rutas relativas a la raíz del repo (astro build y scripts/validate.js se ejecutan desde ahí).
const file = (p) => join(process.cwd(), p);

export const ERAS = [
  'Tiempos inmemoriales',
  'Antes del Calendario de Valion',
  '1-100 C.V.',
  '100-200 C.V.',
  '200-300 C.V.',
  '300-400 C.V.',
  '400-500 C.V.',
  '500-527 C.V.',
  'Era de la Exploración',
];

const Year = z.number().int();
const Source = z.object({
  id: z.string(),
  title: z.string(),
  short: z.string(),
  line: z.string(),
  // codex y file solo existen para los libros publicados en el Codex.
  codex: z.url().optional(),
  file: z.string().optional(),
  pdfPageOffset: z.number().int(),
});
const Passage = z.object({
  book: z.string(),
  page: z.union([Year, z.array(Year).length(2)]),
  text: z.string().min(1),
});
const Event = z
  .object({
    id: z.string().regex(/^[a-z0-9-]+$/),
    titles: z.array(z.string().min(1)).min(1),
    date: z
      .object({
        cv: z.union([Year, z.array(Year).length(2)]),
        av: z.union([Year, z.array(Year).length(2)]).optional(),
        approx: z.boolean().optional(),
      })
      .strict()
      .optional(),
    period: z.enum(ERAS).optional(),
    note: z.string().optional(),
    sources: z.array(Passage).min(1),
  })
  .strict()
  .refine((e) => e.date || e.period, { message: 'cada evento necesita date o period' });

/** Era (tramo) al que pertenece un año C.V. */
export function eraOfYear(cv) {
  if (cv <= 0) return ERAS[1];
  if (cv > 527) return ERAS[8];
  if (cv > 500) return ERAS[7];
  const i = Math.min(Math.ceil(cv / 100), 5); // 1-100 -> 1, 101-200 -> 2 ...
  return ERAS[1 + i];
}

const startYear = (cv) => (Array.isArray(cv) ? cv[0] : cv);

export function loadTimeline() {
  const sources = z.array(Source).parse(parse(readFileSync(file('data/sources.yaml'), 'utf8')));
  const events = z.array(Event).parse(parse(readFileSync(file('data/timeline.yaml'), 'utf8')));
  const books = new Map(sources.map((s) => [s.id, s]));
  const errors = [];
  const seen = new Set();
  let lastYear = -Infinity;
  let lastEra = 0;
  for (const e of events) {
    if (seen.has(e.id)) errors.push(`id repetido: ${e.id}`);
    seen.add(e.id);
    for (const p of e.sources) if (!books.has(p.book)) errors.push(`${e.id}: libro desconocido "${p.book}"`);
    e.era = e.date ? eraOfYear(startYear(e.date.cv)) : e.period;
    const eraIdx = ERAS.indexOf(e.era);
    if (eraIdx < lastEra) errors.push(`${e.id}: era "${e.era}" fuera de orden`);
    lastEra = Math.max(lastEra, eraIdx);
    if (e.date) {
      const y = startYear(e.date.cv);
      if (y < lastYear) errors.push(`${e.id}: año ${y} anterior al evento fechado previo (${lastYear})`);
      lastYear = y;
    }
  }
  if (errors.length) throw new Error('Cronología inválida:\n  ' + errors.join('\n  '));
  return { events, sources, books };
}
