# LEGADO - Protocolo abierto para preservar conocimiento verificable
Autor: Marco Valdovinos
Primer registro: ARKHE ZERO - 2026-12-21
Hash primer contenido: 4fb30e756e728c8ba0459b92e7d4844eaa8381c2fab7ab9a4522acf70902846b
Cadena primer registro: 1291a37e122c320402cc571051d8c7f6706ae874c883531b08ca3979fb31d7e2
Repo: https://github.com/SYCRO-VALDOVINOS/ARKHE-ZERO
Estado: Fase 1-6 verificada en Termux, Android, solo con Python, sin servidor costoso.

## Qué es LEGADO
LEGADO no es una app. Es un protocolo para que un conocimiento no se pueda falsificar sin que se detecte, aunque pasen 100 años, aunque cambie la IA, aunque cambie el celular.

Regla central: **Si no dice PASS con hash + firma, no es verdad verificada. FAIL-closed.**

## Fases verificadas con pruebas reales
- **FASE 1 - Memoria:** `legado.py` - Preserva con hash SHA256, cadena hash-linked. Cambiar MEMORIA -> MEMORIX da FAIL.
- **FASE 2 - Firma:** `legado_firma.py` - Firma Ed25519 64 B con attestor_private_key.pem (600, nunca sale). Cambiar contenido + hash juntos da FAIL firma.
- **FASE 3 - Cadena:** `legado.py` - Si borras 1 línea de cadena.jsonl, FAIL prev_hash roto. Si borras toda la cadena, FAIL cadena vacía.
- **FASE 4 - Respaldos:** `legado_respaldo.py` - Respaldo con manifiesto SHA256. Alterar 1 archivo de respaldo da FAIL manifiesto.
- **FASE 5 - Sync:** `legado_sync.py` - Export bundle .zip con hash. Import solo si PASS, nunca sobrescribe, nunca borra, conflicto se guarda como .CONFLICTO.json para humano. Sin SI, no importa.
- **FASE 6 - IA solo consulta:** `legado_consulta.py` - Solo lectura, no escribe, no toca privada. Verifica hash + firma antes de responder. Si FAIL, dice "No usar como verdad", no inventa.

## Cómo verificar en 100 años, sin necesitar al autor ni a la IA
1. Calcula `sha256(contenido)` y compara con `hash_contenido` guardado. Si no coincide, FAIL.
2. Reconstruye mensaje `LEGADO-V2-ATTESTOR + JCS(titulo, contenido, hash_contenido, autor, fecha)` y verifica firma Ed25519 con `attestor_public_key.pem` (113 B, pública). Si no verifica, FAIL.
3. Verifica cadena: cada entrada `hash_cadena = sha256(prev_hash + JCS(detalle))`. Si `prev_hash` no coincide con anterior, FAIL borrado/reorden.
4. Verifica respaldo: cada archivo vs `manifiesto.json`. Si uno no coincide, FAIL.

No necesitas GitHub, no necesitas Termux, no necesitas Python. Solo necesitas SHA256, Ed25519, y JSON. Eso existe en cualquier lenguaje en 100 años.

## Qué NUNCA hace LEGADO
- Nunca borra originales para recuperar. Restaura desde respaldo.
- Nunca sobrescribe un registro. Crea uno nuevo con nuevo hash.
- Nunca sube `attestor_private_key.pem`, `.env`, `*.key`. Solo la pública de 113 B se puede compartir.
- Nunca deja que una IA escriba. IA solo consulta con `legado_consulta.py`.
- Nunca dice PASS cuando hay duda. Dice FAIL y pide humano.

## Uso rápido (Termux)
```bash
python3 ~/LEGADO/legado.py # Preservar / Verificar
python3 ~/LEGADO/legado_firma.py # Firmar / Verificar firmas
python3 ~/LEGADO/legado_respaldo.py # Respaldos
python3 ~/LEGADO/legado_sync.py exportar
python3 ~/LEGADO/legado_sync.py importar <ruta.zip> SI
python3 ~/LEGADO/legado_consulta.py listar
python3 ~/LEGADO/legado_consulta.py buscar ARKHE
Licencia
Abierto para preservar, no para falsificar. Si usas LEGADO, mantén FAIL-closed. Si quitas verificación, no es LEGADO.
