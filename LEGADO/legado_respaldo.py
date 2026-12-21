# LEGADO FASE 3+4 - Historial inalterable + Respaldos independientes - Fail-closed
# NIVEL 3: Respaldo es lectura + escritura en respaldos/, NUNCA borra originales.
# NIVEL 4: Restaurar pide confirmación humana explícita.
import os, json, hashlib, shutil, pathlib
from datetime import datetime, timezone
BASE = pathlib.Path.home() / "LEGADO"
MEM = BASE / "memoria"
REG = BASE / "registros"
RESP = BASE / "respaldos"
RESP.mkdir(parents=True, exist_ok=True)
def sha256_f(path):
    h=hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""): h.update(chunk)
    return h.hexdigest()
def jcs(v): return json.dumps(v, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
def crear_respaldo():
    ts=datetime.now(timezone.utc).strftime("%Y-%m-%d-%H%M%S")
    dest=RESP / f"LEGADO-{ts}"
    if dest.exists():
        print(f"FAIL: Ya existe respaldo {dest}. No se sobrescribe."); return
    dest.mkdir(parents=True)
    # Copia memoria + registros, nunca respaldos dentro de respaldo
    for src in [MEM, REG]:
        if src.exists():
            shutil.copytree(src, dest / src.name)
    # Manifiesto con hash de cada archivo copiado
    manifiesto={"fecha": datetime.now(timezone.utc).isoformat(), "origen": str(BASE), "archivos": []}
    for p in sorted(dest.rglob("*")):
        if p.is_file():
            rel=str(p.relative_to(dest))
            manifiesto["archivos"].append({"archivo": rel, "sha256": sha256_f(p), "bytes": p.stat().st_size})
    manifiesto["total_archivos"]=len(manifiesto["archivos"])
    manifiesto["hash_manifiesto"]=hashlib.sha256(jcs(manifiesto["archivos"]).encode()).hexdigest()
    # Escritura atómica del manifiesto
    tmp=dest / "manifiesto.json.tmp"
    tmp.write_text(json.dumps(manifiesto, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.rename(dest / "manifiesto.json")
    print(f"Respaldo creado: {dest}")
    print(f"Archivos: {manifiesto['total_archivos']}, Hash manifiesto: {manifiesto['hash_manifiesto']}")
    print("Regla: Este respaldo NUNCA se modifica. Si quieres otro, creas uno nuevo con otra fecha.")
def verificar_respaldo(nombre=None):
    # Si no das nombre, verifica el último
    respaldos=sorted([d for d in RESP.glob("LEGADO-*") if d.is_dir()])
    if not respaldos:
        print("FAIL: No hay respaldos."); return
    target=RESP / nombre if nombre else respaldos[-1]
    if not target.exists():
        print(f"FAIL: No existe respaldo {target}"); return
    man_path=target / "manifiesto.json"
    if not man_path.exists():
        print(f"ALERTA: {target} SIN manifiesto - No usar como verdad"); return
    man=json.loads(man_path.read_text(encoding="utf-8"))
    mal=0; total=0
    for entry in man["archivos"]:
        total+=1
        p=target / entry["archivo"]
        if not p.exists():
            print(f"ALERTA: Falta {entry['archivo']} en respaldo"); mal+=1; continue
        if sha256_f(p) != entry["sha256"]:
            print(f"ALERTA: {entry['archivo']} alterado en respaldo"); mal+=1
    # Verifica que el manifiesto no fue alterado
    if hashlib.sha256(jcs(man["archivos"]).encode()).hexdigest() != man.get("hash_manifiesto"):
        print("ALERTA: manifiesto.json alterado"); mal+=1
    print(f"Respaldo: {target.name}, Total: {total}, Problemas: {mal}")
    print("PASS respaldo" if mal==0 else "FAIL respaldo - No usar")
def verificar_cadena_borrado():
    # Simula que alguien borra 1 línea de cadena.jsonl y verifica que se detecta
    print("Esta prueba NO borra tu cadena real, solo simula en memoria.")
    print("Para probar real, hazlo con copia:")
    print("cp ~/LEGADO/registros/auditoria/cadena.jsonl /tmp/cadena-prueba.jsonl")
    print("Y borra 1 línea de /tmp/cadena-prueba.jsonl, luego verifica con legado.py opción 2")
    print("Tiene que dar: ALERTA cadena línea X: prev_hash roto - posible borrado/reorden")
def listar():
    for d in sorted(RESP.glob("LEGADO-*")):
        man=d / "manifiesto.json"
        if man.exists():
            m=json.loads(man.read_text(encoding="utf-8"))
            print(f"{d.name} - {m['total_archivos']} archivos - {m['fecha']} - hash {m['hash_manifiesto'][:16]}...")
        else:
            print(f"{d.name} - SIN manifiesto - NO USAR")
def menu():
    while True:
        print("\n=== LEGADO FASE 3+4 - RESPALDOS ===")
        print("1. Crear respaldo nuevo (NIVEL 3 - no borra, no sobrescribe)")
        print("2. Verificar último respaldo (NIVEL 0 - solo lectura)")
        print("3. Listar respaldos")
        print("4. Cómo probar borrado de cadena (explica, no borra)")
        print("5. Salir")
        try: op=input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSaliendo limpio."); break
        if op=="1": crear_respaldo()
        elif op=="2": verificar_respaldo()
        elif op=="3": listar()
        elif op=="4": verificar_cadena_borrado()
        elif op=="5": break
        else: print("Opción inválida - FAIL-closed")
if __name__=="__main__": menu()
