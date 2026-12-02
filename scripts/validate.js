#!/usr/bin/env node
// Valida data/*.yaml (esquema, ids únicos, libros existentes y orden cronológico).
import { loadTimeline } from '../src/lib/timeline.mjs';
try {
  const { events, sources } = loadTimeline();
  const passages = events.reduce((n, e) => n + e.sources.length, 0);
  console.log(`OK: ${events.length} eventos, ${passages} pasajes, ${sources.length} libros`);
} catch (err) {
  console.error(err.message);
  process.exit(1);
}
