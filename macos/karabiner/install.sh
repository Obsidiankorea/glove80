#!/bin/bash
# Install the "Windows 감각" Karabiner rules for every keyboard.
#  - backs up ~/.config/karabiner/karabiner.json
#  - replaces this repo's rules in the selected profile (other rules are kept)
#  - built-in keyboard: Windows-position simple modifications
#  - removes old hidutil key mappings and LaunchAgents (they fight Karabiner)
# Safe to run again.
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
CFG="$HOME/.config/karabiner/karabiner.json"
STAMP="$(date +%Y%m%d-%H%M%S)"

python3 "$DIR/generate.py"
mkdir -p "$HOME/.config/karabiner/assets/complex_modifications"
cp "$DIR/windows_like.json" "$HOME/.config/karabiner/assets/complex_modifications/windows_like.json"

if [ -f "$CFG" ]; then cp "$CFG" "$CFG.bak.$STAMP"; echo "backup: $CFG.bak.$STAMP"; fi

python3 - "$CFG" "$DIR/windows_like.json" "$DIR/builtin_simple.json" <<'EOF'
import json, os, sys
cfg_path, rules_path, simple_path = sys.argv[1:4]
cfg = json.load(open(cfg_path)) if os.path.exists(cfg_path) else {"profiles": [{"name": "Default profile", "selected": True}]}
new_rules = json.load(open(rules_path))["rules"]
prof = next((p for p in cfg["profiles"] if p.get("selected")), cfg["profiles"][0])
cm = prof.setdefault("complex_modifications", {})
old = [r for r in cm.get("rules", []) if not r.get("description", "").startswith("[Win감각] ")]
cm["rules"] = new_rules + old
cm.setdefault("parameters", {})["basic.to_if_alone_timeout_milliseconds"] = 500
# macOS 26.4+: built-in keyboard events only reach Karabiner through CGEventTap
cfg.setdefault("global", {})["enable_cgeventtap_fallback"] = True
devs = prof.setdefault("devices", [])
devs[:] = [d for d in devs if not d.get("identifiers", {}).get("is_built_in_keyboard")]
devs.append({"identifiers": {"is_keyboard": True, "is_built_in_keyboard": True},
             "simple_modifications": json.load(open(simple_path))})
# Glove80 (MoErgo 5824) and Adv360 Pro (ZMK default ids 7504/24926) also report a mouse (ZMK mouse keys),
# and Karabiner ignores keyboard+mouse devices by default -> modify them explicitly.
EXTERNAL = [(5824, 10201), (5824, 10203),  # Glove80 USB / Bluetooth
            (7504, 24926)]                # Adv360 Pro, BT and USB (checked 2026-12-08 with karabiner_cli --list-connected-devices)
devs[:] = [d for d in devs if (d.get("identifiers", {}).get("vendor_id"), d.get("identifiers", {}).get("product_id")) not in EXTERNAL]
for vid, pid in EXTERNAL:
    devs.append({"identifiers": {"is_keyboard": True, "is_pointing_device": True,
                                 "vendor_id": vid, "product_id": pid}, "ignore": False})
json.dump(cfg, open(cfg_path, "w"), ensure_ascii=False, indent=4)
print(f"karabiner.json: {len(new_rules)} rules installed, {len(old)} other rules kept")
EOF

# Globe key: Karabiner opens the emoji picker on tap; macOS itself does nothing
defaults write com.apple.HIToolbox AppleFnUsageType -int 0

# Old hidutil mappings would remap Karabiner's output again -> remove them
BK="$HOME/Library/LaunchAgents/disabled-by-karabiner-$STAMP"
for f in "$HOME"/Library/LaunchAgents/com.local.KeyRemapping.*.plist; do
  [ -e "$f" ] || continue
  launchctl bootout "gui/$(id -u)" "$f" 2>/dev/null || true
  mkdir -p "$BK"; mv "$f" "$BK/"; echo "moved $(basename "$f") -> $BK/"
done
/usr/bin/hidutil property --set '{"UserKeyMapping":[]}' >/dev/null && echo "hidutil mappings cleared"

echo
echo "Done. If Karabiner says the driver is not allowed:"
echo "  System Settings > General > Login Items & Extensions > Driver Extensions > Karabiner ON"
