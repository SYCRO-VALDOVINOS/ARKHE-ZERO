# LEGADO V2 - Protocolo de preservación - Termux only - Fail-closed - Sin IA con escritura
# NIVEL 0 lectura, NIVEL 1 escritura pruebas, NIVEL 2 reversible, NIVEL 3 originales, NIVEL 4 personas - NIVEL 3/4 piden aprobación humana
import os, json, hashlib, sys
from datetime import datetime, timezone
BASE = os.path.dirname(os.path.abspath(__file__))
MEM = os.path.join(BASE, "memoria", "conocimiento")
ORIG = os.path.join(BASE, "memoria", "originales")
AUD = os.path.join(BASE, "registros", "auditoria")
CHAIN = os.path.join(AUD, "cadena.jsonl")
os.makedirs(MEM, exist_ok=True); os.makedirs(ORIG, exist_ok=True); os.makedirs(AUD, exist_ok=True)
def sha256_b(b):
    return hashlib.sha256(b).hexdigest()
def sha256_s(s):
    return sha256_b(s.encode("utf-8"))
def jcs(v):
    # RFC 8785 simplificado: claves ordenadas, sin espacios, para cadena verificable
    return json.dumps(v, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
def ultimo_hash():
    if not os.path.exists(CHAIN): return "0"*64
    last = "0"*64
    with open(CHAIN, encoding="utf-8") as f:
        for line in f:
            line=line.strip()
            if not line: continue
            try:
                e=json.loads(line); last=e.get("hash_cadena", last)
            except: continue
    return last
def append_cadena(tipo, ref, detalle):
    prev = ultimo_hash()
    entrada = {"tipo": tipo, "ref": ref, "detalle": detalle, "fecha": datetime.now(timezone.utc).isoformat(), "prev_hash": prev}
    entrada["hash_cadena"] = sha256_s(jcs(entrada))
    # Escritura append-only, nunca sobrescribe cadena
    with open(CHAIN, "a", encoding="utf-8") as f:
        f.write(jcs(entrada)+"\n")
    return entrada
def guardar():
    titulo=input("Título: ").strip()
    contenido=input("Conocimiento: ").strip()
    fuente=input("Fuente o procedencia: ").strip()
    autor=input("Autor humano (obligatorio): ").strip()
    if not titulo or not contenido or not autor:
        print("FAIL: Título, contenido y autor humano son obligatorios. No se guardó nada.")
        return
    fecha=datetime.now(timezone.utc).isoformat()
    h_cont=sha256_s(contenido)
    # NIVEL 3: Originales nunca se sobrescriben. Si ya existe este hash, no se duplica, se referencia.
    nombre=f"{h_cont}.json"
    ruta=os.path.join(MEM, nombre)
    if os.path.exists(ruta):
        print(f"Ya existe este contenido exacto: {nombre}. No se sobrescribe. Se registra referencia.")
        append_cadena("referencia_duplicada", nombre, {"titulo": titulo, "fuente": fuente, "autor": autor})
        return
    registro={"titulo": titulo, "contenido": contenido, "fuente": fuente, "autor": autor, "fecha": fecha, "hash_contenido": h_cont, "prev_hash_cadena": ultimo_hash()}
    # Escritura atómica: .tmp -> verificar -> renombrar
    tmp=ruta+".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(registro, f, ensure_ascii=False, indent=2)
    with open(tmp, encoding="utf-8") as f:
        check=json.load(f)
    if sha256_s(check["contenido"]) != h_cont:
        os.remove(tmp); print("FAIL: Verificación post-escritura falló. No se guardó."); return
    os.rename(tmp, ruta)
    e=append_cadena("preservar", nombre, {"titulo": titulo, "hash_contenido": h_cont, "autor": autor, "fuente": fuente})
    print(f"Preservado: {nombre}")
    print(f"SHA256 contenido: {h_cont}")
    print(f"SHA256 cadena: {e['hash_cadena']}")
    print("Regla: Este archivo NUNCA se borra ni se sobrescribe. Solo se puede marcar como retirado con motivo humano.")
def verificar():
    total=0; mal=0; prev="0"*64
    # 1. Verifica cadena append-only
    if os.path.exists(CHAIN):
        with open(CHAIN, encoding="utf-8") as f:
            for i, line in enumerate(f, 1):
                line=line.strip()
                if not line: continue
                try:
                    e=json.loads(line)
                    # Recomputa hash_cadena sin el campo hash_cadena
                    copia={k:v for k,v in e.items() if k!="hash_cadena"}
                    if sha256_s(jcs(copia)) != e.get("hash_cadena"):
                        print(f"ALERTA cadena línea {i}: hash_cadena roto"); mal+=1
                    if e.get("prev_hash") != prev:
                        print(f"ALERTA cadena línea {i}: prev_hash roto - posible borrado/reorden"); mal+=1
                    prev=e.get("hash_cadena", prev)
                except Exception as ex:
                    print(f"ARCHIVO INVÁLIDO cadena línea {i}: {ex}"); mal+=1
    # 2. Verifica cada conocimiento
    for arch in sorted(os.listdir(MEM)):
        if not arch.endswith(".json"): continue
        ruta=os.path.join(MEM, arch)
        try:
            with open(ruta, encoding="utf-8") as f: reg=json.load(f)
            total+=1
            if sha256_s(reg["contenido"]) != reg["hash_contenido"]:
                print(f"ALERTA: {arch} contenido alterado"); mal+=1
            if arch != f"{reg['hash_contenido']}.json":
                print(f"ALERTA: {arch} nombre no coincide con hash"); mal+=1
            if not reg.get("autor"):
                print(f"ALERTA: {arch} sin autor humano"); mal+=1
        except Exception as ex:
            print(f"ARCHIVO INVÁLIDO: {arch} {ex}"); mal+=1
    # PARCHE FASE 3: Si hay archivos en memoria pero cadena vacía o incompleta, es FAIL - Alguien borró historia
    n_cadena = 0
    if os.path.exists(CHAIN):
        with open(CHAIN, encoding="utf-8") as f:
            n_cadena = sum(1 for line in f if line.strip())
    if total > 0 and n_cadena == 0:
        print(f"ALERTA: Hay {total} archivos en memoria pero cadena vacía (0 líneas) - Historia borrada")
        mal += 1
    if total > 0 and n_cadena < total:
        print(f"ALERTA: Hay {total} archivos pero solo {n_cadena} entradas en cadena - Falta historia, posible borrado")
        mal += 1
    print(f"Total verificados: {total} | Entradas cadena: {n_cadena}")
    print(f"Problemas: {mal}")
    print("PASS" if mal==0 else "FAIL - No usar como verdad hasta reparar. No borrar originales.")
def menu():
    while True:
        print("\n=== PROYECTO LEGADO V2 ===")
        print("1. Preservar conocimiento (NIVEL 3 - pide autor humano)")
        print("2. Verificar memoria + cadena (NIVEL 0 - solo lectura)")
        print("3. Salir")
        try:
            op=input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSaliendo limpio - Sin borrar, sin modificar. LEGADO intacto.")
            break
        if op=="1": guardar()
        elif op=="2": verificar()
        elif op=="3": break
        else: print("Opción inválida - FAIL-closed, no hace nada.")
if __name__=="__main__":
    menu()
