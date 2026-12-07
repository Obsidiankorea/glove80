# Karabiner: 맥에서 윈도우 감각 (모든 키보드 공통)

- 보조키는 **그대로** 둔다. 외장 키보드(Glove80·Adv360, 윈도우 레이어): Ctrl = Ctrl, Win = Cmd, Alt = Option.
- 맥북 내장 키보드만 자리 바꾸기(simple): Caps = Cmd, option = Cmd, 왼쪽 command = Option, 오른쪽 command = 한/영(F18), 오른쪽 option = Cmd. control은 그대로.
- 아래 조합 규칙만 추가한다. 규칙 원본 `generate.py` → `bash install.sh`.

| 누르는 키 | 결과 |
|---|---|
| Cmd + ← / → (+Shift) | 단어 이동/선택 (터미널: Esc b/f) |
| Cmd + ↑ / ↓ | 문단 이동 |
| Cmd + Backspace / Delete | 단어 지우기 (터미널: Ctrl+W / Esc d) |
| Home / End (+Shift) | 줄 처음/끝 (터미널: Ctrl+A / Ctrl+E) |
| Cmd + Home / End | 문서 처음/끝 |
| Option + ← / → | 뒤로/앞으로 (Cursor·VS Code: Ctrl+- / 옵시디언: Cmd+Opt+← / 그 외 Cmd+[ ]) |
| 외장 오른쪽 Alt (Glove80 엄지, 키네시스 K+L) | 한/영 (F18). 맥북 오른쪽 option은 그대로 Cmd |
| Option 누른 채 Tab | 앱 전환 (Option을 놓을 때까지 유지) |
| Option + F4 | 앱 종료 |
| Ctrl + Cmd + ← / → | 데스크톱 이동 (macOS 자체 단축키, Karabiner는 손대지 않음) |
| Cmd + Y / Cmd + H | 다시 실행 / 브라우저 방문 기록·편집기 바꾸기 |
| Cmd + Shift + Esc | 활성 상태 보기 |
| F5 / Cmd+F5 / F12 (브라우저), F2 (파인더) | 새로고침 / 강력 새로고침 / 개발자 도구, 이름 바꾸기 |
| fn(🌐) 탭 / 누르고 있기 | 이모지 창 / fn (macOS 🌐 동작 = 안 함) |
| 맥북 fn + F4 | Pause (Snipaste). F4 단독은 그대로 |

- 원격 데스크톱·가상 머신 앱에서는 아무것도 바꾸지 않는다.
- macOS 26.4+ 내장 키보드는 `enable_cgeventtap_fallback`이 켜져 있어야 들어온다. Glove80·Adv360은 키보드+마우스 장치라 `ignore: false`를 직접 넣는다. (둘 다 install.sh가 처리)
- 급할 때 끄기: `karabiner_cli --select-profile "끄기"` / 켜기: `--select-profile "Default profile"`
