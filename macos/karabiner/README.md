# Karabiner: 맥에서 윈도우 감각 (모든 키보드 공통)

- 키보드(Glove80·Adv360)는 맥에서도 **윈도우 레이어(0)** 를 보낸다. 맥북 내장 키보드는 Karabiner가 키 자리를 윈도우 배치로 옮긴다.
- 윈도우 → 맥 변환은 **Karabiner 한 곳**에서만 한다. 펌웨어 맥 레이어(1)는 비상용으로만 남겨 둔다.
- 규칙 원본: `generate.py` (고친 뒤 `bash install.sh`). `windows_like.json`은 생성 결과.

| 누르는 키 (윈도우 습관) | 맥에서 나가는 키 |
|---|---|
| Ctrl + 글자 | Cmd + 글자 (터미널에서는 Ctrl 그대로, Ctrl+V 붙여넣기, Ctrl+Shift+C/V 복사/붙여넣기) |
| Ctrl + ←/→ (+Shift) | Option + ←/→ 단어 이동/선택 (터미널: Esc b/f) |
| Ctrl + Backspace / Delete | Option + Backspace / Delete (터미널: Ctrl+W / Esc d) |
| Home / End (+Shift) | Cmd + ←/→ (터미널: Ctrl+A / Ctrl+E) |
| Ctrl + Home / End | Cmd + ↑/↓ |
| Alt + ←/→ | Cmd+[ / ] (Cursor·VS Code: Ctrl+- / Ctrl+Shift+-, 옵시디언: Cmd+Opt+←/→) |
| Alt + Tab | Cmd + Tab (Alt를 누르고 있으면 계속 전환) |
| Ctrl + Tab | Ctrl + Tab (다음 탭) |
| Ctrl + Win + ←/→ | Ctrl + ←/→ 데스크톱 이동 |
| Win + ←/→/↑/↓ | 창 왼쪽/오른쪽/채우기/되돌리기 (fn+Ctrl+…) |
| Win 탭, Win+R | Raycast (Cmd+Space) |
| Win + E / D / L / . / V / Tab / I | 파인더 / 바탕화면 / 잠금 / 이모지 / 클립보드(Raycast) / Mission Control / 설정 |
| Win + Shift + S | Pause (Snipaste) |
| fn(🌐) 탭 / 누르고 있기 | 이모지 창 / fn 수정자 (조합할 때 이모지 안 뜸, macOS 🌐 동작 = 안 함) |
| Ctrl+Y / Ctrl+H | 다시 실행 / 브라우저 방문 기록·편집기 바꾸기 |
| Alt + F4 / Ctrl+Shift+Esc | 앱 종료 / 활성 상태 보기 |
| F5 / Ctrl+F5 / F12 (브라우저), F2 (파인더) | 새로고침 / 강력 새로고침 / 개발자 도구, 이름 바꾸기 |
| 맥북 내장 Caps | Cmd (탭 기능 없음) |
| 맥북 내장 아래 줄 | control=Ctrl, option=Cmd, command=Option, 오른쪽 command=한/영(F18), 오른쪽 option=Cmd |
| 맥북 내장 fn+F4 | Pause (Snipaste). F4 단독은 F4 그대로 |

원격 데스크톱·가상 머신 앱에서는 아무것도 바꾸지 않는다 (윈도우 키 그대로).

macOS 26.4 이후 내장 키보드는 CGEventTap 방식으로만 Karabiner에 들어온다 → `install.sh`가 `enable_cgeventtap_fallback`을 켠다.
내장 키보드는 simple_modifications로 바로 맥 키가 되고(Ctrl↔Cmd 교환 규칙은 외장 키보드만), 조합키 규칙(단어 이동·지우기, 뒤로/앞으로 등)은 공통으로 적용된다.
급할 때 끄기: `karabiner_cli --select-profile "끄기"` / 다시 켜기: `--select-profile "Default profile"`
