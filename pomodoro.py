#!/usr/bin/env python3
"""Pomodoro timer — terminal UI with ASCII progress bar and macOS notifications."""

import time
import sys
import os
import subprocess
import signal

# ── 設定 ──────────────────────────────────────────────────────────────────────
WORK_MIN   = 25
SHORT_MIN  = 5
LONG_MIN   = 15
LONG_AFTER = 4          # この回数ごとに長休憩

BAR_WIDTH  = 40

# ── 色 ────────────────────────────────────────────────────────────────────────
RED    = "\033[91m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
DIM    = "\033[2m"
RESET  = "\033[0m"

# ── ユーティリティ ─────────────────────────────────────────────────────────────
def clear():
    os.system("clear")

def notify(title: str, message: str):
    try:
        subprocess.run(
            ["osascript", "-e",
             f'display notification "{message}" with title "{title}" sound name "Glass"'],
            check=False, capture_output=True
        )
    except Exception:
        pass

def progress_bar(elapsed: int, total: int, color: str) -> str:
    if total == 0:
        return f"{color}[{'░' * BAR_WIDTH}]{RESET}   0%"
    filled = int(BAR_WIDTH * elapsed / total)
    bar = "█" * filled + "░" * (BAR_WIDTH - filled)
    pct = int(100 * elapsed / total)
    return f"{color}[{bar}]{RESET} {pct:3d}%"

def fmt_time(seconds: int) -> str:
    m, s = divmod(seconds, 60)
    return f"{m:02d}:{s:02d}"

def input_with_default(prompt: str, default: str) -> str:
    try:
        val = input(prompt).strip()
        return val if val else default
    except (EOFError, KeyboardInterrupt):
        return default

# ── メインループ ───────────────────────────────────────────────────────────────
def run_phase(label: str, minutes: int, color: str, session: int, total_sessions: int):
    total = minutes * 60
    start = time.time()

    notify(f"🍅 {label} 開始", f"{minutes}分間 — セッション {session}/{total_sessions}")

    while True:
        elapsed = int(time.time() - start)
        if elapsed >= total:
            break

        remaining = total - elapsed
        clear()
        print(f"\n  {BOLD}🍅 ポモドーロタイマー{RESET}\n")
        print(f"  {BOLD}{color}{label}{RESET}  "
              f"{DIM}(セッション {session}/{total_sessions}){RESET}\n")
        print(f"  {progress_bar(elapsed, total, color)}\n")
        print(f"  残り時間  {BOLD}{fmt_time(remaining)}{RESET}   "
              f"経過  {DIM}{fmt_time(elapsed)}{RESET}")
        print(f"\n  {DIM}Ctrl+C で中断{RESET}")

        time.sleep(1)

    notify(f"✅ {label} 終了", "次のフェーズに進みます")


def main():
    # Ctrl+C をきれいに扱う
    def handle_sigint(sig, frame):
        print(f"\n\n  {YELLOW}タイマーを中断しました。またね！{RESET}\n")
        sys.exit(0)
    signal.signal(signal.SIGINT, handle_sigint)

    clear()
    print(f"\n  {BOLD}🍅 ポモドーロタイマー{RESET}\n")
    print("  設定 (Enter でデフォルト値を使用):\n")

    try:
        work_min  = int(input_with_default(f"  作業時間 (分) [{WORK_MIN}]: ", str(WORK_MIN)))
        short_min = int(input_with_default(f"  短い休憩 (分) [{SHORT_MIN}]: ", str(SHORT_MIN)))
        long_min  = int(input_with_default(f"  長い休憩 (分) [{LONG_MIN}]: ", str(LONG_MIN)))
        total_s   = int(input_with_default(f"  セッション数 [{LONG_AFTER * 2}]: ", str(LONG_AFTER * 2)))
    except ValueError:
        print(f"  {RED}数値を入力してください。{RESET}")
        sys.exit(1)

    print(f"\n  {GREEN}Enter キーを押してスタート…{RESET}", end="", flush=True)
    try:
        input()
    except KeyboardInterrupt:
        print()
        sys.exit(0)

    session = 0
    pomodoro_count = 0

    while session < total_s:
        session += 1
        pomodoro_count += 1

        # 作業フェーズ
        run_phase(f"作業  #{pomodoro_count}", work_min, RED, session, total_s)

        if session >= total_s:
            break

        # 休憩フェーズ
        if pomodoro_count % LONG_AFTER == 0:
            run_phase("長い休憩 ☕", long_min, CYAN, session, total_s)
        else:
            run_phase("短い休憩 🌿", short_min, GREEN, session, total_s)

    clear()
    print(f"\n  {BOLD}{GREEN}🎉 すべてのセッション完了！お疲れさまでした！{RESET}\n")
    print(f"  完了した作業セッション: {BOLD}{pomodoro_count}{RESET}\n")
    notify("🎉 ポモドーロ完了！", f"{pomodoro_count}セッション達成！お疲れさまでした！")


if __name__ == "__main__":
    main()
