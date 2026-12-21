# LEGADO FASE 5 - Sincronización - NIVEL 2 reversible, NIVEL 3 con aprobación humana
# Exporta un bundle verificable, importa un bundle solo si PASS, nunca sobrescribe, nunca borra.
import os, json, hashlib, shutil, pathlib, zipfile
from datetime import datetime, timezone
BASE = pathlib.Path.home() / "LEGADO"
MEM = BASE / "memoria" / "conocimiento"
AUD = BASE / "registros" / "auditoria"
SYNC = BASE / "respaldos" / "sync"
SYNC.mkdir(parents=True, exist_ok=True)
def sha256_f(p):
    h=hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(8192), b""): h.update(c)
    return h.hexdigest()
def jcs(v): return json.dumps(v, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
def exportar():
    ts=datetime.now(timezone.utc).strftime("%Y-%m-%d-%H%M%S")
    bundle=SYNC / f"LEGADO-sync-{ts}.zip"
    # Solo exporta memoria + cadena + firmas, nunca llaves, nunca .env
    archivos=[]
    for src in [MEM, AUD, BASE / "registros" / "firmas"]:
        if src.exists():
            for p in sorted(src.rglob("*")):
                if p.is_file(): archivos.append(p)
    with zipfile.ZipFile(bundle, "w", zipfile.ZIP_DEFLATED) as z:
        for p in archivos:
            z.write(p, p.relative_to(BASE))
        # Manifiesto del bundle
        man={"fecha": datetime.now(timezone.utc).isoformat(), "archivos": [{"archivo": str(p.relative_to(BASE)), "sha256": sha256_f(p)} for p in archivos]}
        man["hash_manifiesto"]=hashlib.sha256(jcs(man["archivos"]).encode()).hexdigest()
        z.writestr("manifiesto-sync.json", json.dumps(man, ensure_ascii=False, indent=2))
    print(f"Bundle exportado: {bundle}")
    print(f"Archivos: {len(archivos)}, Hash: {man['hash_manifiesto']}")
    print("Pásalo al otro dispositivo por USB, Bluetooth, o copia manual. Nunca por chat sin verificar hash.")
def importar(ruta_str):
    ruta=pathlib.Path(ruta_str).expanduser()
    if not ruta.exists():
        print(f"FAIL: No existe bundle {ruta}"); return
    tmp=SYNC / "tmp-import"
    if tmp.exists(): shutil.rmtree(tmp)
    tmp.mkdir(parents=True)
    with zipfile.ZipFile(ruta) as z: z.extractall(tmp)
    man_path=tmp / "manifiesto-sync.json"
    if not man_path.exists():
        print("FAIL: Bundle sin manifiesto - Se rechaza, no se guarda nada."); shutil.rmtree(tmp); return
    man=json.loads(man_path.read_text(encoding="utf-8"))
    mal=0
    for e in man["archivos"]:
        p=tmp / e["archivo"]
        if not p.exists() or sha256_f(p) != e["sha256"]:
            print(f"ALERTA: {e['archivo']} alterado en bundle - Se rechaza todo"); mal+=1
    if hashlib.sha256(jcs(man["archivos"]).encode()).hexdigest() != man.get("hash_manifiesto"):
        print("ALERTA: manifiesto-sync alterado"); mal+=1
    if mal>0:
        print("FAIL bundle - No se importó nada. Tu LEGADO queda intacto."); shutil.rmtree(tmp); return
    # Importa solo lo nuevo, nunca sobrescribe, nunca borra
    nuevos=0; duplicados=0; conflictos=0
    for e in man["archivos"]:
        src=tmp / e["archivo"]
        dest=BASE / e["archivo"]
        if dest.exists():
            if sha256_f(dest)==e["sha256"]:
                duplicados+=1
            else:
                # Conflicto: mismo nombre, distinto contenido - Guarda los 2, marca CONFLICTO, no elige solo
                conf=dest.with_suffix(".CONFLICTO.json")
                shutil.copy2(src, conf)
                print(f"CONFLICTO: {e['archivo']} mismo nombre, distinto contenido. Guardado como {conf.name} para revisión humana. No se sobrescribió.")
                conflictos+=1
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest); nuevos+=1
    shutil.rmtree(tmp)
    print(f"Import OK: Nuevos {nuevos}, Duplicados {duplicados}, Conflictos {conflictos}")
    print("Ahora corre verificar: echo '2' | python3 ~/LEGADO/legado.py")
def menu():
    while True:
        print("\n=== LEGADO FASE 5 - SYNC ===")
        print("1. Exportar bundle para otro dispositivo")
        print("2. Importar bundle (pide ruta, verifica antes de guardar)")
        print("3. Salir")
        try: op=input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSaliendo limpio."); break
        if op=="1": exportar()
        elif op=="2":
            ruta=input("Ruta del bundle .zip: ").strip()
            # NIVEL 4: Importar de otro dispositivo pide confirmación humana
            conf=input(f"¿Importar {ruta}? Escribe SI para confirmar, cualquier otra cosa cancela: ").strip()
            if conf=="SI": importar(ruta)
            else: print("Cancelado por humano - No se importó nada.")
        elif op=="3": break
        else: print("Opción inválida - FAIL-closed")
if __name__=="__main__":
    import sys
    # Uso: python3 legado_sync.py importar <ruta.zip> SI
    # Uso: python3 legado_sync.py exportar
    # Sin esto, el menú con 2 input() seguidos se traba cuando pegas en Termux
    if len(sys.argv) >= 2 and sys.argv[1] == "exportar":
        exportar()
    elif len(sys.argv) >= 4 and sys.argv[1] == "importar" and sys.argv[3] == "SI":
        importar(sys.argv[2])
    elif len(sys.argv) >= 2 and sys.argv[1] == "importar":
        print("Para importar, usa: python3 ~/LEGADO/legado_sync.py importar <ruta.zip> SI")
        print("Sin SI, no se importa nada. FAIL-closed.")
    else:
        menu()
