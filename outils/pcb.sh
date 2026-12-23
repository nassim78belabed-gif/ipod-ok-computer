#!/bin/bash
# usage : pcb.sh [export]   DRC KiCad des 2 cartes v_final1 ; avec "export", refait les zips gerber si aucune erreur DRC
# Travaille sur une copie temporaire : kicad-cli crée des fichiers .kicad_prl à côté du PCB.
cd "$(dirname "$0")/.." || exit 1
cli="${KICAD_CLI:-/c/Program Files/KiCad/10.0/bin/kicad-cli.exe}"
[ -x "$cli" ] || { echo "kicad-cli introuvable : $cli"; exit 1; }
base=hardware/pcb_v_final1
tmp=$(mktemp -d) || exit 1
trap 'rm -rf "$tmp"' EXIT

carte() {
  local n=$1 d="$tmp/$1" pcb="$tmp/$1/$1_v_final1.kicad_pcb"
  mkdir -p "$d/gerber" && cp "$base/$n/kicad/${n}_v_final1".kicad_{pcb,pro} "$d/" || return 1
  "$cli" pcb drc --format json --severity-all -o "$d/drc.json" "$pcb" > "$d/log" 2>&1 || { cat "$d/log"; return 1; }
  PYTHONIOENCODING=utf-8 python - "$d/drc.json" "$n" <<'PY' || return 1
import collections, json, sys
r = json.load(open(sys.argv[1], encoding='utf-8'))
tout = r['violations'] + r['unconnected_items']
err = [v for v in tout if v['severity'] == 'error']
print(f"== {sys.argv[2]} : {len(err)} erreur(s), {len(tout) - len(err)} avertissement(s)")
for v in err:
    print('  ERREUR', v['type'], ':', v['description'])
    for i in v['items']:
        print('     ', i['description'], '@', i['pos']['x'], i['pos']['y'])
for t, k in collections.Counter(v['type'] for v in tout if v['severity'] != 'error').items():
    print('  avertissement', t, 'x', k)
sys.exit(bool(err))
PY
  [ "$2" = export ] || return 0
  "$cli" pcb export gerbers --no-protel-ext -l F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,Edge.Cuts -o "$d/gerber/" "$pcb" > "$d/log" 2>&1 &&
  "$cli" pcb export drill --excellon-separate-th -o "$d/gerber/" "$pcb" >> "$d/log" 2>&1 &&
  (cd "$d" && python -m zipfile -c "gerbers_$n.zip" gerber/) || { cat "$d/log"; return 1; }
}

carte logic "$1" > "$tmp/logic.txt" 2>&1 & a=$!
carte buttons "$1" > "$tmp/buttons.txt" 2>&1 & b=$!
wait $a; ra=$?; wait $b; rb=$?
cat "$tmp/logic.txt" "$tmp/buttons.txt"
if [ $ra -ne 0 ] || [ $rb -ne 0 ]; then echo "ÉCHEC : aucun gerber modifié"; exit 1; fi
if [ "$1" = export ]; then
  for n in logic buttons; do cp "$tmp/$n/gerbers_$n.zip" "$base/$n/gerber/" || exit 1; done
  echo "Gerbers exportés"
fi
