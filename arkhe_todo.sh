# ARKHE-ZERO - Doble licencia: PolyForm Noncommercial 1.0.0 + Licencia Comercial Propietaria [PROPUESTA]
# 51% Humano / 49% IA - Gobernanza algoritmica, propuesta, no coautoria legal [PROPUESTA]
# Autor humano: ARKHE-ZERO - Seudonimo publico, identidad real en sobre cerrado INDAUTOR
# CC BY-NC-ND 4.0 solo para documentacion, no para codigo
#!/bin/bash
set -e
echo "TOOLS:"
for c in python3 openssl gpg sha256sum git; do command -v $c >/dev/null 2>&1 && echo "OK $c" || echo "FALTA $c - fallback, no falla en silencio"; done
python3 ~/arkhe-zero/arkhe_orquestador.py --input ~/arkhe-zero/ejemplo/obra.txt --out ~/arkhe-zero/salida --seudonimo ARKHE-ZERO --prompts ~/arkhe-zero/ejemplo/prompts.json --decisiones ~/arkhe-zero/ejemplo/decisiones.json
python3 ~/arkhe-zero/arkhe_sello.py --repo ~/arkhe-zero/ejemplo --seudonimo ARKHE-ZERO
echo "--- REPORTE ---"
cat ~/arkhe-zero/salida/reporte_forense.md
echo "--- ARCHIVOS ---"
ls -R ~/arkhe-zero
