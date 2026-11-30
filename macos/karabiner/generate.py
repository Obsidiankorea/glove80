#!/usr/bin/env python3
"""Karabiner-Elements rules: Windows finger habits on macOS, for every keyboard.

Idea
----
* Every keyboard sends *Windows* keys to the Mac:
    - Glove80 / Adv360: firmware Windows layer (layer 0) on every connection.
    - MacBook built-in keyboard: simple_modifications move keys to Windows
      positions (see BUILTIN_SIMPLE below).
* Karabiner then turns Windows meaning into Mac meaning, in ONE place:
    Ctrl -> Cmd, Win -> Ctrl, Alt -> Option, plus the combos below.

Run:  python3 generate.py   -> writes windows_like.json next to this file
Install: bash install.sh
"""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent

# ---------------------------------------------------------------- apps
TERMINALS = [
    r"^com\.apple\.Terminal$", r"^com\.googlecode\.iterm2$", r"^com\.mitchellh\.ghostty$",
    r"^dev\.warp\.Warp", r"^com\.github\.wez\.wezterm$", r"^net\.kovidgoyal\.kitty$",
    r"^org\.alacritty$", r"^io\.alacritty$",
]
# Windows inside the Mac: send keys untouched (keyboards already send Windows keys)
REMOTE = [
    r"^com\.microsoft\.rdc", r"^com\.microsoft\.rdc\.macos$", r"^com\.parallels\.",
    r"^com\.vmware\.fusion$", r"^com\.utmapp\.UTM$", r"^com\.p5sys\.jump\.mac",
    r"^com\.teamviewer\.", r"^com\.realvnc\.",
]
BROWSERS = [
    r"^com\.google\.Chrome", r"^com\.apple\.Safari$", r"^company\.thebrowser\.",
    r"^org\.mozilla\.firefox$", r"^com\.microsoft\.edgemac", r"^com\.naver\.Whale$",
    r"^com\.brave\.Browser",
]
VSCODE_LIKE = [r"^com\.todesktop\.230313mzl4w4u92$", r"^com\.microsoft\.VSCode"]  # Cursor, VS Code
OBSIDIAN = [r"^md\.obsidian$"]
FINDER = [r"^com\.apple\.finder$"]

# Keyboards that already convert to Mac keys by themselves -> leave alone
EXCLUDED_DEVICES = [
    {"vendor_id": 12346, "product_id": 16452},  # ESP32 keyboard (has its own simple mods)
]

# MacBook built-in keyboard -> Windows meaning (applied before the rules below)
#   bottom row  fn | control | option     | command | space | command | option
#   Windows     fn | Win     | Ctrl(=Cmd) | Alt     | space | 한/영   | Ctrl
#   (Caps = Ctrl too, see rule 1.) Same as the old hidutil habit: option<->command.
BUILTIN_SIMPLE = [
    ("left_control", "left_command"),    # Win  -> Mac Ctrl
    ("left_option", "left_control"),     # Ctrl -> Mac Cmd
    ("left_command", "left_option"),     # Alt  -> Mac Option (next to space)
    ("right_command", "f18"),            # 한/영 (macOS input-source shortcut = F18)
    ("right_option", "right_control"),   # right Ctrl -> Mac Cmd
]

# ---------------------------------------------------------------- helpers
def app_if(ids):
    return {"type": "frontmost_application_if", "bundle_identifiers": ids}


def app_unless(ids):
    return {"type": "frontmost_application_unless", "bundle_identifiers": ids}


def var_if(name, value=1):
    return {"type": "variable_if", "name": name, "value": value}


BASE_CONDS = [
    app_unless(REMOTE),
    {"type": "device_unless", "identifiers": EXCLUDED_DEVICES},
]
CTRL = var_if("win_ctrl_held")  # the Windows-Ctrl key (now Cmd) is the one held


def key(code, mods=None):
    k = {"key_code": code}
    if mods:
        k["modifiers"] = mods
    return k


def frm(code, mandatory=None, optional=None):
    f = {"key_code": code}
    m = {}
    if mandatory:
        m["mandatory"] = mandatory
    if optional:
        m["optional"] = optional
    if m:
        f["modifiers"] = m
    return f


def manip(from_, to, conds=(), **extra):
    m = {"type": "basic", "from": from_, "to": to if isinstance(to, list) else [to],
         "conditions": BASE_CONDS + list(conds)}
    m.update(extra)
    return m


def shell(cmd):
    return {"shell_command": cmd}


PREFIX = "[Win감각] "  # install.sh replaces rules with this prefix


def rule(desc, manipulators):
    return {"description": PREFIX + desc, "manipulators": manipulators}


rules = []

# 1. Built-in Caps Lock: tap = Esc, hold = Ctrl(Windows) = Cmd(Mac)
rules.append(rule("[내장] Caps Lock: 탭 Esc / 누르고 있기 Ctrl자리(맥 Cmd)", [
    manip(frm("caps_lock", optional=["any"]),
          [key("left_command"), {"set_variable": {"name": "win_ctrl_held", "value": 1}}],
          [{"type": "device_if", "identifiers": [{"is_built_in_keyboard": True}]}],
          to_if_alone=[key("escape")],
          to_after_key_up=[{"set_variable": {"name": "win_ctrl_held", "value": 0}}]),
    # inside a Windows remote desktop / VM: plain Ctrl, like the external keyboards
    {"type": "basic", "from": frm("caps_lock", optional=["any"]), "to": [key("left_control")],
     "to_if_alone": [key("escape")],
     "conditions": [app_if(REMOTE), {"type": "device_if", "identifiers": [{"is_built_in_keyboard": True}]}]},
]))

# 1-1. Built-in fn+F4 -> Pause (Snipaste). F4 alone stays F4.
rules.append(rule("[내장] fn+F4 = Pause (Snipaste 스크린샷), F4 단독은 그대로", [
    manip(frm("f4", mandatory=["fn"]), key("pause"),
          [{"type": "device_if", "identifiers": [{"is_built_in_keyboard": True}]}]),
]))

# 2. Alt+Tab -> app switcher that stays open while Alt is held
rules.append(rule("Alt+Tab = 앱 전환 (Alt를 누르고 있는 동안 계속 전환)", [
    manip(frm(side + "_option", optional=["any"]), key(side + "_option"),
          to_if_other_key_pressed=[{
              "other_keys": [{"key_code": "tab", "modifiers": {"optional": ["any"]}}],
              "to": [key(side + "_command")]}])
    for side in ("left", "right")
]))

# 3. Ctrl+Win+Left/Right -> switch desktop (macOS: Ctrl+Left/Right)
rules.append(rule("Ctrl+Win+←/→ = 데스크톱 이동", [
    manip(frm(a, mandatory=["command", "control"]), key(a, ["left_control"]))
    for a in ("left_arrow", "right_arrow")
]))

# 4. Win shortcuts (Win is now Mac Control)
WIN = {"mandatory": ["control"]}
win_tile = [
    ("left_arrow", key("left_arrow", ["fn", "left_control"])),    # snap left
    ("right_arrow", key("right_arrow", ["fn", "left_control"])),  # snap right
    ("up_arrow", key("f", ["fn", "left_control"])),               # maximize (Fill)
    ("down_arrow", key("r", ["fn", "left_control"])),             # restore
]
win_keys = [
    ("e", shell("open ~")),                                              # Explorer -> Finder
    ("d", key("f11")),                                                   # show desktop
    ("l", key("q", ["left_command", "left_control"])),                   # lock screen
    ("period", key("spacebar", ["left_command", "left_control"])),       # emoji
    ("v", shell("open raycast://extensions/raycast/clipboard-history/clipboard-history")),
    ("tab", {"apple_vendor_keyboard_key_code": "mission_control"}),      # task view
    ("i", shell("open -b com.apple.systempreferences")),                 # settings
    ("r", key("spacebar", ["left_command"])),                            # run -> Raycast
]
rules.append(rule("Win 단축키: Win+←/→/↑/↓ 창 배치, E 파인더, D 바탕화면, L 잠금, . 이모지, V 클립보드, Tab 미션컨트롤, I 설정, R/탭 Raycast, Shift+S 스크린샷", [
    *[manip(frm(k, mandatory=["control"]), t) for k, t in win_tile],
    *[manip(frm(k, mandatory=["control"]), t) for k, t in win_keys],
    manip(frm("s", mandatory=["control", "shift"]), key("pause")),
]))

# 5. Ctrl+Tab -> next tab (not app switcher)
rules.append(rule("Ctrl+Tab = 다음 탭", [
    manip(frm("tab", mandatory=["command"], optional=["shift"]), key("tab", ["left_control"]), [CTRL]),
]))

# 6. Terminals: Ctrl+letter goes to the shell (Ctrl+C = interrupt), like Windows Terminal
TERM_CMD_SHIFT = ["c", "v", "t", "w", "n", "f"]  # Ctrl+Shift+C/V/T/W/N/F = copy/paste/tab/...
letters = [chr(c) for c in range(ord("a"), ord("z") + 1)]
rules.append(rule("[터미널] Ctrl+글자 = 셸 Ctrl (Ctrl+C 중단, Ctrl+V 붙여넣기, Ctrl+Shift+C/V 복사/붙여넣기)", [
    *[manip(frm(k, mandatory=["command", "shift"]), key(k, ["left_command"]), [app_if(TERMINALS), CTRL])
      for k in TERM_CMD_SHIFT],
    *[manip(frm(k, mandatory=["command"]), key(k, ["left_control"]), [app_if(TERMINALS), CTRL])
      for k in letters if k != "v"],
]))

# 7. Word move / delete, paragraph move
rules.append(rule("Ctrl+←/→ 단어 이동, Ctrl+↑/↓ 문단 이동, Ctrl+Backspace/Delete 단어 지우기", [
    # terminals: readline / zsh keys
    manip(frm("left_arrow", mandatory=["command"]), [key("escape"), key("b")], [app_if(TERMINALS), CTRL]),
    manip(frm("right_arrow", mandatory=["command"]), [key("escape"), key("f")], [app_if(TERMINALS), CTRL]),
    manip(frm("delete_or_backspace", mandatory=["command"]), key("w", ["left_control"]), [app_if(TERMINALS), CTRL]),
    manip(frm("delete_forward", mandatory=["command"]), [key("escape"), key("d")], [app_if(TERMINALS), CTRL]),
    # everything else
    *[manip(frm(k, mandatory=["command"], optional=["shift"]), key(k, ["left_option"]), [app_unless(TERMINALS), CTRL])
      for k in ("left_arrow", "right_arrow", "up_arrow", "down_arrow", "delete_or_backspace", "delete_forward")],
]))

# 8. Home / End
rules.append(rule("Home/End = 줄 처음/끝, Ctrl+Home/End = 문서 처음/끝 (Shift = 선택)", [
    manip(frm("home"), key("a", ["left_control"]), [app_if(TERMINALS)]),
    manip(frm("end"), key("e", ["left_control"]), [app_if(TERMINALS)]),
    manip(frm("home", mandatory=["command"], optional=["shift"]), key("up_arrow", ["left_command"]), [app_unless(TERMINALS), CTRL]),
    manip(frm("end", mandatory=["command"], optional=["shift"]), key("down_arrow", ["left_command"]), [app_unless(TERMINALS), CTRL]),
    manip(frm("home", optional=["shift"]), key("left_arrow", ["left_command"]), [app_unless(TERMINALS)]),
    manip(frm("end", optional=["shift"]), key("right_arrow", ["left_command"]), [app_unless(TERMINALS)]),
]))

# 9. Alt+Left/Right -> back / forward
rules.append(rule("Alt+←/→ = 뒤로/앞으로 (Cursor·VS Code·옵시디언은 각 앱의 뒤로 가기)", [
    manip(frm("left_arrow", mandatory=["option"]), key("hyphen", ["left_control"]), [app_if(VSCODE_LIKE)]),
    manip(frm("right_arrow", mandatory=["option"]), key("hyphen", ["left_control", "left_shift"]), [app_if(VSCODE_LIKE)]),
    manip(frm("left_arrow", mandatory=["option"]), key("left_arrow", ["left_command", "left_option"]), [app_if(OBSIDIAN)]),
    manip(frm("right_arrow", mandatory=["option"]), key("right_arrow", ["left_command", "left_option"]), [app_if(OBSIDIAN)]),
    manip(frm("left_arrow", mandatory=["option"]), key("open_bracket", ["left_command"]), [app_unless(TERMINALS)]),
    manip(frm("right_arrow", mandatory=["option"]), key("close_bracket", ["left_command"]), [app_unless(TERMINALS)]),
]))

# 10. Other Windows shortcuts
rules.append(rule("기타 윈도우 단축키: Ctrl+Y 다시 실행, Ctrl+H 방문 기록/바꾸기, Alt+F4 종료, Ctrl+Shift+Esc 작업 관리자, F5 새로고침, F12 개발자 도구, F2 이름 바꾸기", [
    manip(frm("y", mandatory=["command"]), key("z", ["left_command", "left_shift"]), [app_unless(TERMINALS), CTRL]),
    manip(frm("h", mandatory=["command"]), key("y", ["left_command"]), [app_if(BROWSERS), CTRL]),
    manip(frm("h", mandatory=["command"]), key("f", ["left_command", "left_option"]), [app_unless(TERMINALS), CTRL]),
    manip(frm("f4", mandatory=["option"]), key("q", ["left_command"])),
    manip(frm("escape", mandatory=["command", "shift"]), shell("open -a 'Activity Monitor'"), [CTRL]),
    manip(frm("f5"), key("r", ["left_command"]), [app_if(BROWSERS)]),
    manip(frm("f5", mandatory=["command"]), key("r", ["left_command", "left_shift"]), [app_if(BROWSERS), CTRL]),
    manip(frm("f12"), key("i", ["left_command", "left_option"]), [app_if(BROWSERS)]),
    manip(frm("f2"), key("return_or_enter"), [app_if(FINDER)]),
]))

# 11. Base swap: Ctrl <-> Cmd (Win key -> Ctrl, tap = Raycast)  -- must be last
def ctrl_to_cmd(side):
    return manip(frm(side + "_control", optional=["any"]),
                 [key(side + "_command"), {"set_variable": {"name": "win_ctrl_held", "value": 1}}],
                 to_after_key_up=[{"set_variable": {"name": "win_ctrl_held", "value": 0}}])


rules.append(rule("기본: Ctrl→Cmd, Win→Ctrl (Win 탭 = Raycast)", [
    ctrl_to_cmd("left"),
    ctrl_to_cmd("right"),
    manip(frm("left_command", optional=["any"]), key("left_control"),
          to_if_alone=[key("spacebar", ["left_command"])]),
    manip(frm("right_command", optional=["any"]), key("right_control"),
          to_if_alone=[key("spacebar", ["left_command"])]),  # Adv360 Win key taps right Win
]))

out = {"title": "Windows 감각 (Glove80·Adv360·맥북 내장 공통)", "rules": rules}
(HERE / "windows_like.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
(HERE / "builtin_simple.json").write_text(json.dumps(
    [{"from": {"key_code": a}, "to": [{"key_code": b}]} for a, b in BUILTIN_SIMPLE], indent=2) + "\n")
print(f"{sum(len(r['manipulators']) for r in rules)} manipulators in {len(rules)} rules")
