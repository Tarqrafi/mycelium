"""跨平台系统通知，供心跳等会话提示用户。

用法：python3 shared/tools/notify.py "标题" "正文"
macOS 用 osascript（通知中心）；Windows 用 PowerShell 弹窗；Linux 用 notify-send。
"""
import shutil
import subprocess
import sys


def notify(title: str, body: str) -> int:
    if sys.platform == "darwin":
        script = f'display notification "{body}" with title "{title}" sound name "Glass"'
        return subprocess.run(["osascript", "-e", script]).returncode
    if sys.platform == "win32":
        ps = (
            "[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null;"
            f'$t = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02);'
            f'$t.GetElementsByTagName("text")[0].AppendChild($t.CreateTextNode("{title}")) | Out-Null;'
            f'$t.GetElementsByTagName("text")[1].AppendChild($t.CreateTextNode("{body}")) | Out-Null;'
            '[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("DSH").Show([Windows.UI.Notifications.ToastNotification]::new($t))'
        )
        return subprocess.run(["powershell", "-NoProfile", "-Command", ps]).returncode
    if shutil.which("notify-send"):
        return subprocess.run(["notify-send", title, body]).returncode
    print(f"[{title}] {body}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("用法: python3 notify.py <标题> <正文>")
        raise SystemExit(2)
    raise SystemExit(notify(sys.argv[1], sys.argv[2]))
