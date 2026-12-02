#!/usr/bin/env python3
"""OS 原生沙箱演示 1：bubblewrap（Linux user namespaces）。

生成一个最小文件系统视图来运行命令：
  - tmpfs 根目录：默认什么都看不见
  - /usr 等系统目录只读绑定：程序能跑，但改不了系统
  - 项目目录可写绑定到 /work：唯一的持久写入点
  - 独立 PID / 网络 / IPC / UTS 命名空间：看不见宿主进程，默认断网
  - --die-with-parent：父进程退出时沙箱必死，不留孤儿

平台：Linux。依赖：apt install bubblewrap（或等价包管理器）
用法：
    python bwrap_sandbox.py /path/to/project -- python3 -c "print('hi')"
    python bwrap_sandbox.py /path/to/project --allow-net -- curl example.com
"""

import argparse
import os
import shutil
import subprocess
import sys


def build_bwrap_cmd(workspace: str, allow_net: bool, command: list[str]) -> list[str]:
    if not shutil.which("bwrap"):
        sys.exit("未找到 bwrap：apt install bubblewrap")
    workspace = os.path.abspath(workspace)

    cmd = [
        "bwrap",
        # 命名空间：全部隔离（含网络）；需要网络时单独放开
        "--unshare-pid", "--unshare-ipc", "--unshare-uts", "--unshare-cgroup",
        "--die-with-parent",
        "--new-session",  # 防 TIOCSTI 终端注入
        # 文件系统视图：tmpfs 根 + 只读系统 + 可写项目
        # tmpfs 根：沙箱从"空无一物"开始，看见的每个路径都是显式授予的
        "--tmpfs", "/",
        # 只读绑定系统目录：解释器/库可用，但不可篡改
        "--ro-bind", "/usr", "/usr",
        # merged-usr 布局兼容：动态链接器按 /lib64/ld-linux-*.so 找加载器
        "--symlink", "usr/lib", "/lib",
        "--symlink", "usr/lib64", "/lib64",
        "--symlink", "usr/bin", "/bin",
        "--symlink", "usr/sbin", "/sbin",
        # --ro-bind-try：宿主上不存在就跳过，增强发行版兼容性
        "--ro-bind-try", "/etc/ld.so.cache", "/etc/ld.so.cache",
        "--ro-bind-try", "/etc/resolv.conf", "/etc/resolv.conf",
        # 新 PID 命名空间下的 /proc：只能看见沙箱自己的进程
        "--proc", "/proc",
        "--dev", "/dev",
        "--tmpfs", "/tmp",
        "--bind", workspace, "/work",
        "--chdir", "/work",
        "--setenv", "PATH", "/usr/bin:/bin",
        "--setenv", "HOME", "/tmp",
    ]
    if allow_net:
        # 共享宿主网络命名空间。生产建议：不放开，改为只允许走本地代理（见 srt/nono）
        pass
    else:
        cmd += ["--unshare-net"]  # 独立网络命名空间：只剩 loopback，无任何出口
    return cmd + command


def main():
    parser = argparse.ArgumentParser(description="bubblewrap 最小视图沙箱")
    parser.add_argument("workspace", help="唯一可写的宿主目录（绑定到 /work）")
    parser.add_argument("--allow-net", action="store_true", help="放开网络（默认断网）")
    parser.add_argument("command", nargs="+", help="-- 之后是要运行的命令")
    args = parser.parse_args()

    cmd = build_bwrap_cmd(args.workspace, args.allow_net, args.command)
    print("[bwrap] " + " ".join(cmd), file=sys.stderr)
    sys.exit(subprocess.call(cmd))


if __name__ == "__main__":
    main()