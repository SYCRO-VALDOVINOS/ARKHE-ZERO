# LEGADO FASE 6 - IA solo consulta - NIVEL 0, solo lectura, FAIL-closed
# REGLAS DURAS: Este archivo NO tiene write, NO tiene mkdir que borre, NO abre privada, NO importa legado.py para escribir.
# Solo lee memoria/ + firmas/ y verifica hash + firma antes de responder.
# Si algo da FAIL, no se usa como verdad.
import json, hashlib, pathlib, sys
BASE = pathlib.Path.home() / "LEGADO"
MEM = BASE / "memoria" / "conocimiento"
FIRMA_DIR = BASE / "registros" / "firmas"
PUB_PEM = pathlib.Path.home() / "KRONOS-ARKHE-OS" / "keys" / "attestor_public_key.pem"
def sha256_s(s): return hashlib.sha256(s.encode("utf-8")).hexdigest()
def jcs(v): return json.dumps(v, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
def verificar_uno(arch):
    # Devuelve (PASS/FAIL, registro, motivo). Solo lectura.
    try:
        reg=json.loads(arch.read_text(encoding="utf-8"))
    except Exception as e:
        return ("FAIL", None, f"No es JSON: {e}")
    # 1. Hash del contenido
    if sha256_s(reg.get("contenido","")) != reg.get("hash_contenido"):
        return ("FAIL", reg, "Hash contenido no coincide - No usar como verdad")
    # 2. Firma, si existe. Si no existe firma, es SIN VERIFICAR, no PASS.
    firma_path=FIRMA_DIR / (arch.stem + ".firma.json")
    if not firma_path.exists():
        return ("SIN_VERIFICAR", reg, "Sin firma - No usar como verdad hasta firmar")
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.exceptions import InvalidSignature
        pub=serialization.load_pem_public_key(PUB_PEM.read_bytes())
        fdata=json.loads(firma_path.read_text(encoding="utf-8"))
        mensaje="LEGADO-V2-ATTESTOR\n"+jcs({"titulo": reg.get("titulo"), "contenido": reg.get("contenido"), "hash_contenido": reg.get("hash_contenido"), "autor": reg.get("autor"), "fecha": reg.get("fecha")})
        if sha256_s(mensaje) != fdata.get("mensaje_sha256"):
            return ("FAIL", reg, "Mensaje alterado después de firmar - No usar")
        pub.verify(bytes.fromhex(fdata["firma_hex"]), mensaje.encode("utf-8"))
        return ("PASS", reg, "Hash + Firma OK")
    except InvalidSignature:
        return ("FAIL", reg, "Firma inválida - No usar como verdad")
    except Exception as e:
        return ("FAIL", reg, f"Error firma: {e}")
def consultar(termino):
    # Uso: python3 legado_consulta.py <termino>
    # Solo busca en registros PASS. Los FAIL y SIN_VERIFICAR se listan aparte, nunca se usan como respuesta.
    encontrados=[]; rechazados=[]
    for arch in sorted(MEM.glob("*.json")):
        estado, reg, motivo = verificar_uno(arch)
        if estado != "PASS":
            rechazados.append((arch.name, estado, motivo)); continue
        texto = (reg.get("titulo","") + " " + reg.get("contenido","") + " " + reg.get("autor","")).lower()
        if termino.lower() in texto:
            encontrados.append(reg)
    print(f"=== LEGADO CONSULTA (NIVEL 0 - Solo lectura, IA no escribe) ===")
    print(f"Consulta: {termino}")
    if encontrados:
        for reg in encontrados:
            print(f"\n[PASS] {reg.get('titulo')}")
            print(f"Autor: {reg.get('autor')} | Fecha: {reg.get('fecha')}")
            print(f"Contenido: {reg.get('contenido')}")
            print(f"Hash contenido: {reg.get('hash_contenido')}")
            print(f"Cita para verificar: sha256(contenido) == {reg.get('hash_contenido')}")
    else:
        print("\nSin resultados PASS para esa consulta.")
    if rechazados:
        print(f"\n--- Rechazados, NO usar como verdad ({len(rechazados)}): ---")
        for nombre, estado, motivo in rechazados:
            print(f"{estado}: {nombre} - {motivo}")
    print("\nRegla: Si no dice [PASS] con hash + firma, no es verdad verificada.")
def listar():
    total=0; ok=0
    for arch in sorted(MEM.glob("*.json")):
        total+=1
        estado, reg, motivo = verificar_uno(arch)
        print(f"{estado}: {reg.get('titulo') if reg else arch.name} - {motivo} - hash {reg.get('hash_contenido','')[:16] if reg else ''}...")
        if estado=="PASS": ok+=1
    print(f"Total: {total}, PASS: {ok}")
if __name__=="__main__":
    if len(sys.argv) >= 3 and sys.argv[1]=="buscar":
        consultar(" ".join(sys.argv[2:]))
    elif len(sys.argv) >= 2 and sys.argv[1]=="listar":
        listar()
    else:
        print("Uso IA (solo lectura, nunca escribe):")
        print("  python3 ~/LEGADO/legado_consulta.py listar")
        print("  python3 ~/LEGADO/legado_consulta.py buscar ARKHE")
        print("Prohibido: escribir, firmar, borrar, tocar privada. Eso lo hace solo humano con legado.py")
