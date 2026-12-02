#!/usr/bin/env python3
"""OS 原生沙箱演示 2：macOS Seatbelt（sandbox-exec + SBPL 策略）。

动态生成一份"默认拒绝"的 SBPL 策略：
  - (deny default)：一切先拒绝
  - 放行系统目录只读（解释器/动态库才能跑）
  - 项目目录与临时目录可写：唯一的持久写入点
  - 默认断网；--allow-localhost 只放行本机代理（配合凭证注入代理使用）

平台：仅 macOS（sandbox-exec 系统自带，零安装）。
注意：sandbox-exec 被 Apple 标记弃用，但 srt、Codex CLI 等仍在使用；
      SBPL 无官方文档，不同 macOS 版本可能需要补充放行规则。

用法：
    python3 seatbelt_sandbox.py /path/to/project -- python3 -c "print('hi')"
    python3 seatbelt_sandbox.py /path/to/project --allow-localhost -- curl http://127.0.0.1:8080
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile


def build_profile(workspace: str, allow_localhost: bool) -> str:
    workspace = os.path.abspath(workspace)
    network = (
        '(allow network-outbound (remote ip "localhost:*"))\n'
        '(allow network-inbound (local ip "localhost:*"))'
        if allow_localhost
        else "(deny network*)"
    )
    # SBPL 是 Scheme 风格 DSL；规则按序求值，后写的覆盖先写的，
    # 所以 (deny default) 放最前，后面的 allow 逐条"开洞"
    return f"""(version 1)
(deny default)

; 进程基本能力：exec/fork/信号/系统信息；mach-lookup 是 macOS 系统服务通信必需
(allow process-exec process-fork)
(allow signal (target self))
(allow sysctl-read)
(allow mach-lookup)

; 系统目录只读：解释器与动态库
(allow file-read*
  (subpath "/usr/lib")
  (subpath "/usr/share")
  (subpath "/usr/local")
  (subpath "/opt/homebrew")
  (subpath "/System")
  (subpath "/Library/Frameworks")
  (subpath "/Library/Preferences")
  (subpath "/private/var/db/timezone")
  (literal "/dev/null") (literal "/dev/zero") (literal "/dev/random")
  (literal "/dev/urandom") (literal "/dev/tty")
  (literal "/etc") (literal "/private/etc"))
(allow file-read-metadata)
(allow file-ioctl (literal "/dev/tty"))

; 唯一可写区域：项目目录 + 临时目录
; macOS 的 /tmp、/var 是指向 /private/* 的符号链接，策略必须写真实路径
(allow file-read* file-write*
  (subpath "{workspace}")
  (subpath "/private/tmp")
  (subpath "/private/var/folders")
  (literal "/dev/tty"))

; 网络策略
{network}
"""


def main():
    if sys.platform != "darwin":
        sys.exit("本脚本仅支持 macOS。Linux 请用 bwrap_sandbox.py。")
    if not shutil.which("sandbox-exec"):
        sys.exit("未找到 sandbox-exec（macOS 应自带）。")

    parser = argparse.ArgumentParser(description="Seatbelt 默认拒绝沙箱")
    parser.add_argument("workspace", help="唯一可写的项目目录")
    parser.add_argument("--allow-localhost", action="store_true",
                        help="只放行 localhost 网络（给凭证代理用）")
    parser.add_argument("command", nargs="+", help="-- 之后是要运行的命令")
    args = parser.parse_args()

    profile = build_profile(args.workspace, args.allow_localhost)
    with tempfile.NamedTemporaryFile("w", suffix=".sb", delete=False) as f:
        f.write(profile)
        profile_path = f.name

    # -f 加载策略文件；策略作用于其后 exec 的整个进程树
    cmd = ["sandbox-exec", "-f", profile_path] + args.command
    print("[seatbelt] 策略文件: " + profile_path, file=sys.stderr)
    try:
        sys.exit(subprocess.call(cmd, cwd=args.workspace))
    finally:
        os.unlink(profile_path)


if __name__ == "__main__":
    main()