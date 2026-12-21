#!/bin/bash
# LEGADO WEB - Solo shell, sin .html, sin .md, sin .txt, sin docs
# Sirve HTTP con puro bash + nc, responde text/plain, no HTML.
# NIVEL 0: / y /verificar solo leen. NIVEL 3: /preservar escribe, pide autor humano.
# Uso: bash ~/LEGADO/legado_web.sh
# Abre en Chrome: http://localhost:8080/
# O con curl: curl http://localhost:8080/verificar
PUERTO=8080
BASE="$HOME/LEGADO"
# Función que responde, sin HTML, solo texto plano
responder() {
  # Lee la primera línea: GET /ruta?x=1 HTTP/1.1
  IFS= read -r linea || return
  ruta=$(echo "$linea" | cut -d' ' -f2)
  # Lee headers hasta línea vacía, sin guardar
  while IFS= read -r h; do [ -z "$h" ] && break; [ "$h" = $'\r' ] && break; done
  # Decodifica %20 a espacio, simple
  ruta_dec=$(printf '%b' "${ruta//%20/ }")
  cuerpo=""
  if [ "$ruta_dec" = "/" ] || [ "$ruta_dec" = "" ]; then
    cuerpo="LEGADO - Solo shell, sin HTML
Repo: ARKHE-ZERO
Regla: Si no dice PASS con hash, no es verdad verificada.

Rutas (solo texto, sin HTML):
/verificar - NIVEL 0, solo lectura, verifica memoria + cadena
/listar - NIVEL 0, lista registros PASS/FAIL
/preservar?titulo=ARKHE&contenido=MEMORIA&autor=Marco - NIVEL 3, solo humano, crea registro
Ejemplo curl:
curl http://localhost:8080/verificar
curl \"http://localhost:8080/preservar?titulo=ARKHE&contenido=MEMORIA&autor=Marco\"
"
  elif [[ "$ruta_dec" == /verificar* ]]; then
    # Reusa tu legado.py opción 2, sin reinventar
    cuerpo=$(echo "2" | python3 "$BASE/legado.py" 2>&1)
    cuerpo="LEGADO VERIFICAR - Solo lectura
$cuerpo
"
  elif [[ "$ruta_dec" == /listar* ]]; then
    cuerpo=$(python3 "$BASE/legado_consulta.py" listar 2>&1)
    cuerpo="LEGADO LISTAR - Solo lectura, IA no escribe
$cuerpo
"
  elif [[ "$ruta_dec" == /preservar* ]]; then
    # Saca titulo, contenido, autor de ?titulo=X&contenido=Y&autor=Z
    query="${ruta_dec#*\?}"
    titulo=""; contenido=""; autor=""
    # Separa por &
    IFS='&' read -ra partes <<< "$query"
    for p in "${partes[@]}"; do
      k="${p%%=*}"; v="${p#*=}"
      [ "$k" = "titulo" ] && titulo="$v"
      [ "$k" = "contenido" ] && contenido="$v"
      [ "$k" = "autor" ] && autor="$v"
    done
    if [ -z "$titulo" ] || [ -z "$contenido" ] || [ -z "$autor" ]; then
      cuerpo="FAIL - Falta titulo, contenido o autor. FAIL-closed.
Uso: /preservar?titulo=ARKHE&contenido=MEMORIA&autor=Marco
"
    else
      # Usa tu legado.py sin menú, con printf para no trabar inputs
      cuerpo=$(printf "%s\n%s\n%s\n" "$titulo" "$contenido" "$autor" | python3 "$BASE/legado.py" 2>&1 | head -n 20)
      cuerpo="LEGADO PRESERVAR - NIVEL 3, humano
$cuerpo
"
    fi
  else
    cuerpo="404 - Ruta no existe. Usa / , /verificar, /listar, /preservar
"
  fi
  # Respuesta HTTP, text/plain, sin HTML
  len=$(printf "%s" "$cuerpo" | wc -c)
  printf "HTTP/1.1 200 OK\r\nContent-Type: text/plain; charset=utf-8\r\nContent-Length: %s\r\nConnection: close\r\n\r\n%s" "$len" "$cuerpo"
}
echo "LEGADO WEB solo shell en http://localhost:$PUERTO/ - Sin HTML, sin MD, sin TXT"
echo "Prueba: curl http://localhost:$PUERTO/verificar"
echo "Para salir: CTRL+C - No borra nada"
# Bucle: nc escucha, responder contesta, cierra. Puro shell.
while true; do
  # Termux nc: -l -p PUERTO -q 1. Si tu nc no tiene -q, quita -q 1.
  responder | nc -l -p $PUERTO -q 1 2>/dev/null || responder | nc -l -p $PUERTO 2>/dev/null || { echo "FAIL: No hay nc. Instala: pkg install netcat-openbsd"; exit 1; }
done
