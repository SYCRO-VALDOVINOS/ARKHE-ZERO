LEGADO PROTOCOLO V2 - Especificación mínima
Versión: 2.0 - 2026-12-21
Autor: Marco Valdovinos

1. Registro
{
  "titulo": "ARKHE ZERO",
  "contenido": "MEMORIA",
  "hash_contenido": "sha256(contenido)",
  "autor": "Marco Valdovinos",
  "fecha": "ISO8601 UTC",
  "fuente": "0_o"
}

Archivo: memoria/conocimiento/<hash_contenido>.json
Regla: Nombre = hash. Si contenido cambia, nombre cambia. No hay edición, solo nuevo registro.

2. Cadena
Archivo: registros/auditoria/cadena.jsonl, append-only, 1 JSON por línea.
hash_cadena = sha256(prev_hash + JCS(detalle))
prev_hash primera = 000...0 (64 ceros)
Si prev_hash no coincide, FAIL borrado/reorden. Si cadena vacía pero hay memoria, FAIL historia borrada. Si entradas < archivos, FAIL falta historia.

3. Firma
Dominio: LEGADO-V2-ATTESTOR
Mensaje: dominio + "\n" + JCS({titulo, contenido, hash_contenido, autor, fecha})
Algoritmo: Ed25519, firma 64 B, hex en registros/firmas/<hash>.firma.json
Llave privada: attestor_private_key.pem, 600, nunca sale de dispositivo, nunca se sube.
Llave pública: attestor_public_key.pem, 113 B, se puede compartir.
Firma aparte, nunca dentro del original, para no invalidar original.

4. Respaldo
Carpeta: respaldos/LEGADO-YYYY-MM-DD-HHMMSS/
Contiene: copia de memoria/ + registros/ + manifiesto.json
manifiesto.json: lista de archivos con sha256 + hash_manifiesto = sha256(JCS(archivos))
Regla: Respaldo nunca se modifica. Nuevo respaldo = nueva fecha.

5. Sync
Bundle: LEGADO-sync-YYYY-MM-DD-HHMMSS.zip con manifiesto-sync.json
Import: Verifica bundle completo antes de guardar. Si FAIL, rechaza todo, no guarda nada.
Nunca sobrescribe. Si mismo nombre, distinto contenido, guarda como .CONFLICTO.json para humano.
Sin confirmación humana SI, no importa.

6. IA
Archivo: legado_consulta.py, solo lectura.
Prohibido: write, open(w), leer privada, escribir en memoria/.
Antes de responder: verifica hash + firma. Si FAIL o SIN_VERIFICAR, no usa como verdad.
Respuesta debe citar hash_contenido para que cualquiera verifique.

7. Niveles
NIVEL 0: Solo lectura, verificar, consultar. IA puede.
NIVEL 2: Reversible, exportar, respaldo. Humano.
NIVEL 3: Escribir, firmar, respaldo nuevo. Humano, con confirmación.
NIVEL 4: Importar de otro dispositivo, borrar, restaurar. Humano, con SI explícito, nunca automático.
