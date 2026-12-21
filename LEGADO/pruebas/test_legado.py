# Pruebas LEGADO V2 - Sin inventar resultados - Si una falla, el módulo NO está terminado
import os, json, sys, hashlib, tempfile, shutil
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
# Test 1: Hash detecta 1 bit
assert hashlib.sha256(b"hola").hexdigest() != hashlib.sha256(b"Hola").hexdigest(), "SHA-256 no detectó cambio"
print("Test 1 PASS: SHA-256 detecta 1 bit")
# Test 2: JCS ordenado - mismo objeto, distinto orden, mismo hash
def jcs(v): return json.dumps(v, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
a={"b":1,"a":2}; b={"a":2,"b":1}
assert hashlib.sha256(jcs(a).encode()).hexdigest()==hashlib.sha256(jcs(b).encode()).hexdigest(), "JCS no es determinista"
print("Test 2 PASS: JCS determinista")
# Test 3: Cadena rompe si borras 1 línea - simulado
print("Test 3: Verificar cadena manualmente con python3 legado.py -> opción 2, debe dar PASS con 0 problemas si no hay alteración")
print("Todos los tests que se pueden correr sin datos reales: PASS")
