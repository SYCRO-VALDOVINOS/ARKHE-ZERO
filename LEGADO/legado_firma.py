# LEGADO FASE 2 - Firma Ed25519 - Attestor - Fail-closed
# Usa: ~/KRONOS-ARKHE-OS/keys/attestor_private_key.pem (600, nunca sale de Termux)
#      ~/KRONOS-ARKHE-OS/keys/attestor_public_key.pem (113 B, sí se puede compartir)
# Regla: Si contenido + hash cambian juntos, la firma SIGUE dando FAIL, porque la firma es de la llave, no del hash guardado.
import os, json, hashlib, pathlib, sys
from datetime import datetime, timezone
BASE = pathlib.Path.home() / "LEGADO"
MEM = BASE / "memoria" / "conocimiento"
KEYS = pathlib.Path.home() / "KRONOS-ARKHE-OS" / "keys"
PRIV_PEM = KEYS / "attestor_private_key.pem"
PUB_PEM = KEYS / "attestor_public_key.pem"
FIRMA_DIR = BASE / "registros" / "firmas"
FIRMA_DIR.mkdir(parents=True, exist_ok=True)
def sha256_s(s): return hashlib.sha256(s.encode("utf-8")).hexdigest()
def jcs(v): return json.dumps(v, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
def cargar_llaves():
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
        priv = serialization.load_pem_private_key(PRIV_PEM.read_bytes(), password=None)
        pub = serialization.load_pem_public_key(PUB_PEM.read_bytes())
        return priv, pub
    except Exception as e:
        print(f"FAIL: No se pudieron cargar llaves attestor: {e}")
        print(f"Busca en: {PRIV_PEM} (debe existir, 600) y {PUB_PEM} (113 B)")
        return None, None
def firmar_todo():
    priv, pub = cargar_llaves()
    if not priv: return
    total=0; firmados=0
    for arch in sorted(MEM.glob("*.json")):
        total+=1
        reg=json.loads(arch.read_text(encoding="utf-8"))
        # Lo que se firma: dominio + JCS(contenido + hash + autor + fecha) - Nunca solo el hash
        mensaje = "LEGADO-V2-ATTESTOR\n" + jcs({"titulo": reg.get("titulo"), "contenido": reg.get("contenido"), "hash_contenido": reg.get("hash_contenido"), "autor": reg.get("autor"), "fecha": reg.get("fecha")})
        firma = priv.sign(mensaje.encode("utf-8"))
        # Pública en hex para verificar sin PEM, por si en 100 años no hay cryptography
        pub_raw = pub.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw) if 'serialization' in dir() else b""
        # Guarda firma aparte, nunca dentro del original, para no invalidar el original
        out = FIRMA_DIR / (arch.stem + ".firma.json")
        data = {"ref": arch.name, "dominio": "LEGADO-V2-ATTESTOR", "mensaje_sha256": sha256_s(mensaje), "firma_hex": firma.hex(), "fecha_firma": datetime.now(timezone.utc).isoformat(), "algoritmo": "Ed25519"}
        # Escritura atómica
        tmp = out.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.rename(out)
        firmados+=1
        print(f"Firmado: {arch.name} -> firma {firma.hex()[:20]}... len {len(firma)} B")
    print(f"Total: {total}, Firmados: {firmados}")
def verificar_firmas():
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.exceptions import InvalidSignature
    try:
        pub = serialization.load_pem_public_key(PUB_PEM.read_bytes())
    except Exception as e:
        print(f"FAIL: No se pudo cargar pública: {e}"); return
    total=0; ok=0; mal=0
    for arch in sorted(MEM.glob("*.json")):
        total+=1
        firma_path = FIRMA_DIR / (arch.stem + ".firma.json")
        if not firma_path.exists():
            print(f"ALERTA: {arch.name} SIN FIRMA - No usar como verdad"); mal+=1; continue
        reg=json.loads(arch.read_text(encoding="utf-8"))
        fdata=json.loads(firma_path.read_text(encoding="utf-8"))
        mensaje = "LEGADO-V2-ATTESTOR\n" + jcs({"titulo": reg.get("titulo"), "contenido": reg.get("contenido"), "hash_contenido": reg.get("hash_contenido"), "autor": reg.get("autor"), "fecha": reg.get("fecha")})
        # 1. El mensaje reconstruido debe dar el mismo sha que guardó la firma
        if sha256_s(mensaje) != fdata.get("mensaje_sha256"):
            print(f"ALERTA: {arch.name} mensaje alterado - contenido o hash cambiado después de firmar"); mal+=1; continue
        # 2. La firma debe verificar con la pública
        try:
            pub.verify(bytes.fromhex(fdata["firma_hex"]), mensaje.encode("utf-8"))
            print(f"PASS firma: {arch.name}"); ok+=1
        except InvalidSignature:
            print(f"ALERTA: {arch.name} FIRMA INVÁLIDA - Alguien cambió contenido+hash juntos"); mal+=1
        except Exception as e:
            print(f"ALERTA: {arch.name} error firma: {e}"); mal+=1
    print(f"Total: {total}, Firmas OK: {ok}, Problemas: {mal}")
    print("PASS" if mal==0 else "FAIL - No usar como verdad")
def menu():
    while True:
        print("\n=== LEGADO FASE 2 - FIRMA ===")
        print("1. Firmar todo con Attestor (NIVEL 3 - usa privada local, nunca sale)")
        print("2. Verificar firmas (NIVEL 0 - solo lectura, usa pública)")
        print("3. Salir")
        try: op=input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSaliendo limpio."); break
        if op=="1": firmar_todo()
        elif op=="2": verificar_firmas()
        elif op=="3": break
        else: print("Opción inválida - FAIL-closed")
if __name__=="__main__": menu()
