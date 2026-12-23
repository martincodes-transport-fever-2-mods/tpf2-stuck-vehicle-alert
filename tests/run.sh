#!/bin/bash
# Startet alle Tests gleichzeitig. LUPA_PATH: optional Ordner mit dem Python-Paket lupa.
cd "$(dirname "$0")" || exit 1
failed=$(mktemp)
for t in test_*.py; do
	( out=$(timeout 60 python3 -I "$t" 2>&1) && echo "ok     $t: $(echo "$out" | tail -1)" || { echo "FEHLER $t"; echo "$out" | tail -8; echo x >> "$failed"; } ) &
done
wait
[ ! -s "$failed" ]; code=$?; rm -f "$failed"; exit $code
