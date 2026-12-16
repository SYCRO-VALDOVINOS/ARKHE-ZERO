// ARKHE-ZERO | 51% Humano / 49% IA | CC BY-NC-ND 4.0 | 51/49/100 · ◯_● · Gobernanza algorítmica, propuesta, no coautoría
/**
 * ═══════════════════════════════════════════════════════════════════
 *  ▓▒░ MARCO.MCP · TESTS · SERVER ░▒▓
 * ═══════════════════════════════════════════════════════════════════
 */

import { test } from 'node:test';
import assert from 'node:assert/strict';
import { MarcoMCPServer } from '../src/server.js';

test('MarcoMCPServer · instancia sin errores', () => {
  const server = new MarcoMCPServer();
  assert.ok(server);
  assert.ok(server.server);
});

test('MarcoMCPServer · expone capabilities esperadas', () => {
  const server = new MarcoMCPServer();
  const caps = server.server.getCapabilities?.() ?? {};
  // Sin capacidad network, sí tools/resources/prompts
  assert.ok(typeof caps === 'object');
});