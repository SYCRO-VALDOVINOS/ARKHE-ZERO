#!/usr/bin/env python3
import argparse, pathlib
HEADER="""# ARKHE-ZERO - Doble licencia: PolyForm Noncommercial 1.0.0 + Licencia Comercial Propietaria [PROPUESTA]\n# 51% Humano / 49% IA - Gobernanza algoritmica, propuesta, no coautoria legal [PROPUESTA]\n# Autor humano: {seudonimo} - Seudonimo publico, identidad real en sobre cerrado INDAUTOR\n# CC BY-NC-ND 4.0 solo para documentacion, no para codigo\n"""
SKIP_DIRS={'.git','node_modules','__pycache__','.venv','venv','.github'}
SKIP_EXT={'.png','.jpg','.jpeg','.gif','.ico','.pdf','.zip','.mp3','.mp4','.woff','.woff2','.ttf','.pyc'}
CODE_EXT={'.py','.js','.ts','.sh','.html','.css','.json','.md','.txt','.yaml','.yml'}
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--repo', required=True); ap.add_argument('--seudonimo', required=True); a=ap.parse_args()
    header=HEADER.format(seudonimo=a.seudonimo); root=pathlib.Path(a.repo)
    for p in root.rglob('*'):
        if any(part in SKIP_DIRS for part in p.parts): continue
        if not p.is_file(): continue
        if p.suffix.lower() in SKIP_EXT: continue
        if p.suffix.lower() not in CODE_EXT and p.name not in {'Dockerfile','Makefile'}: continue
        try: txt=p.read_text(encoding='utf-8')
        except: print(f"SKIP binario: {p}"); continue
        if 'ARKHE-ZERO' in txt and '51% Humano' in txt: print(f"SKIP ya tiene header: {p}"); continue
        if p.suffix.lower() in {'.html','.css'}: h="<!-- ARKHE-ZERO - 51% Humano / 49% IA - Gobernanza algoritmica, propuesta, no coautoria legal [PROPUESTA] -->\n"
        elif p.suffix.lower() in {'.js','.ts'}: h=header.replace('# ','// ')
        else: h=header
        p.write_text(h+txt, encoding='utf-8'); print(f"OK sello: {p}")
if __name__=='__main__': main()
