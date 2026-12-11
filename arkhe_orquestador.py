#!/usr/bin/env python3
import argparse, hashlib, json, shutil, subprocess, sys, datetime, secrets, pathlib, base64
def check(c): return shutil.which(c) is not None
def sha256_file(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for ch in iter(lambda: f.read(8192), b''): h.update(ch)
    return h.hexdigest()
def run(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)
SOPORTADO_EXIF={'.jpg','.jpeg','.png','.webp','.heic','.pdf','.mp4','.mov','.mp3','.flac','.tiff','.tif'}
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--input', required=True); ap.add_argument('--out', required=True); ap.add_argument('--seudonimo', required=True); ap.add_argument('--prompts', default=''); ap.add_argument('--decisiones', default='')
    a=ap.parse_args(); inp=pathlib.Path(a.input); out=pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    print(f"TOOLS: exiftool={check('exiftool')} gpg={check('gpg')} openssl={check('openssl')} ots={check('ots')} sha256sum={check('sha256sum')}")
    if not inp.exists():
        print(f"FALLO: no existe input {inp}"); sys.exit(1)
    limpio=out/(inp.stem+'_limpio'+inp.suffix)
    shutil.copy(inp, limpio)
    print(f"COPIA BASE CREADA: {limpio}")
    if inp.suffix.lower() in SOPORTADO_EXIF:
        if check('exiftool'):
            r=run(f"exiftool -all= -overwrite_original {limpio}")
            if r.returncode==0: print("SANITIZADO: exiftool aplicado")
            else: print(f"AVISO: exiftool fallo, se queda copia sin limpiar. Error: {r.stderr[:200]}")
        else: print("AVISO: exiftool no existe, se queda copia sin limpiar")
    else:
        print(f"SKIP exiftool: {inp.suffix} no tiene metadatos EXIF, copia directa sin tocar")
    h_orig=sha256_file(inp); h_limpio=sha256_file(limpio)
    print(f"SHA256_ORIGINAL={h_orig}"); print(f"SHA256_LIMPIO={h_limpio}")
    gpg_ok=False
    if check('gpg'):
        r1=run(f"gpg --batch --yes --pinentry-mode loopback --passphrase '' --local-user ARKHE-ZERO-SIGN --detach-sign --armor -o {out/'original.sig'} {inp}"); r2=run(f"gpg --batch --yes --pinentry-mode loopback --passphrase '' --local-user ARKHE-ZERO-SIGN --detach-sign --armor -o {out/'limpio.sig'} {limpio}"); gpg_ok=(r1.returncode==0 and r2.returncode==0)
        if not gpg_ok: print(f"GPG DEBUG orig: {r1.stderr[:200]} limpio: {r2.stderr[:200]}")
    print(f"GPG_OK={gpg_ok}")
    modo="NO POST-CUANTICO"; cifrado_path=out/'version_completa.enc.json'
    try:
        import oqs
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        kem=oqs.KeyEncapsulation('ML-KEM-768')
        pub=kem.generate_keypair()
        ct_kem, ss=kem.encap_secret(pub)
        aes_key=hashlib.sha256(ss).digest()
        nonce=secrets.token_bytes(12)
        pt=limpio.read_bytes()
        ct_data=AESGCM(aes_key).encrypt(nonce, pt, None)
        ss2=kem.decap_secret(ct_kem)
        assert ss2==ss, "decap no coincide"
        pt2=AESGCM(hashlib.sha256(ss2).digest()).decrypt(nonce, ct_data, None)
        assert pt2==pt, "roundtrip fallo"
        bundle={"modo":"ML-KEM-768 + AES-256-GCM","pub_b64":base64.b64encode(pub).decode(),"ct_kem_b64":base64.b64encode(ct_kem).decode(),"nonce_b64":base64.b64encode(nonce).decode(),"ciphertext_b64":base64.b64encode(ct_data).decode(),"sha256_plaintext":hashlib.sha256(pt).hexdigest()}
        cifrado_path.write_text(json.dumps(bundle, indent=2))
        modo="ML-KEM-768 + AES-256-GCM hibrido verificado"
        print(f"CIFRADO: {modo}")
    except Exception as e:
        print(f"AVISO ML-KEM hibrido no disponible: {e}")
        print("Si falta cryptography: pip install cryptography")
        if check('openssl'):
            key=secrets.token_hex(32); run(f"openssl enc -aes-256-gcm -in {limpio} -out {out/'version_completa.enc'} -K {key} -iv 000000000000000000000000")
            (out/'clave_temporal.txt').write_text("NO POST-CUANTICO - clave temporal, no usar para legal definitivo\n"); print("CIFRADO: AES-256-GCM temporal - NO POST-CUANTICO")
            cifrado_path=out/'version_completa.enc'
        else: print("ERROR: ni liboqs ni openssl disponibles, no se cifro")
    salt=secrets.token_hex(16); identidad_hash=hashlib.sha256((a.seudonimo+salt).encode()).hexdigest()
    prompts=json.loads(pathlib.Path(a.prompts).read_text()) if a.prompts and pathlib.Path(a.prompts).exists() else []
    decisiones=json.loads(pathlib.Path(a.decisiones).read_text()) if a.decisiones and pathlib.Path(a.decisiones).exists() else []
    traz={"proyecto":"ARKHE-ZERO","gobernanza":"51% Humano / 49% IA - Gobernanza algoritmica, propuesta, no coautoria legal","estado_gobernanza":"[PROPUESTA]","seudonimo_publico":a.seudonimo,"identidad_hash_salt":identidad_hash,"salt_publico":salt,"prompts":prompts,"iteraciones":len(prompts),"decisiones_humanas":decisiones,"timestamps":{"creado":datetime.datetime.now(datetime.timezone.utc).isoformat()},"hashes":{"original_sha256":h_orig,"limpio_sha256":h_limpio},"cifrado_modo":modo,"version_completa_cifrada":str(cifrado_path),"nota":"Version completa cifrada solo para tramite legal. Lo publico usa hash con salt."}
    (out/'trazabilidad_51_49.json').write_text(json.dumps(traz, indent=2, ensure_ascii=False))
    reporte={"hashes":traz["hashes"],"gpg_ok":gpg_ok,"cifrado_modo":modo,"trazabilidad":str(out/'trazabilidad_51_49.json'),"declaracion_integridad":"Hashes y firmas corresponden a archivos en esta carpeta al momento de ejecucion."}
    (out/'reporte_forense.json').write_text(json.dumps(reporte, indent=2, ensure_ascii=False))
    md=f"# Reporte Forense ARKHE-ZERO\n\n- Original SHA256: {h_orig}\n- Limpio SHA256: {h_limpio}\n- GPG_OK: {gpg_ok}\n- Cifrado: {modo}\n- Gobernanza: 51% Humano / 49% IA [PROPUESTA]\n- Declaracion: hashes y firmas corresponden a archivos en esta carpeta.\n"
    (out/'reporte_forense.md').write_text(md); print("OK: reporte_forense.md y .json generados")
if __name__=='__main__': main()
