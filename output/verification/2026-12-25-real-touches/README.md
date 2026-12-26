# Real touches — 2026-12-25

What stands behind the [report](../../../.ai/project-memory/real-touches-2026-12-25-report.md).

- `android.txt` — an Android 17 web view in an emulator: each kind of control
  pressed by a touch of the system's (`adb shell input`) while the page moved
  under it, and the cases around it.
- `iphone.txt` — the same on an iPhone's simulator, iOS 27.0, without the
  rule and with it.
- `lab.js.txt` — the panel of controls, put over the app; `probe.js.txt` —
  what writes down each event, and can switch the rule off; `an.mjs.txt` —
  what drives the Android emulator.

Both run the app in a stand-in for Telegram's window, not in Telegram.
