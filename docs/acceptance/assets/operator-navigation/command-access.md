# Selection-time workspace access

Source: f7ab506ed24ead50bb355b89119f6d71ee42600e.
Tree: 9c7c872a46364d89534802f6d82d8464f8378ca2.

| Gate | Result |
| --- | --- |
| Frontend unit suite | 141 passed, zero failed/skipped. Includes command permission and archive-state filtering. |
| TypeScript and Vite production build | Passed. |
| Signed real-API browser test | 6 passed, zero failed/skipped in 106.48 seconds. Light and dark at widths 320, 390 and 1366. |

An editor opened Create a task. An administrator changed that workspace
membership to viewer before selection. Enter kept the current URL and
displayed a denial, then the menu removed the command. Back returned to a
different workspace where the same principal still had editor access;
opening the menu and selecting Create a task reached that workspace's
exact creation route.

During fixture development one mobile case timed out when the shortcut
ran before the restored workspace reported its current role. The fixture
now waits for that visible readiness signal before using the keyboard.
Run the built fixture with the repository API and scripts on PYTHONPATH:

```sh
python -m pytest -q docs/acceptance/assets/operator-navigation/test_command_authority.py
```
