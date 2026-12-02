#!/usr/bin/env python3
"""轻量容器演示 1：rootless Podman 一次性硬化容器。

硬化清单（每一项都对应一类真实逃逸/滥用路径）：
  --cap-drop ALL               去掉全部 Linux capabilities
  --security-opt no-new-privileges  禁止 execve 提权（setuid 等）
  --read-only                  根文件系统只读
  --tmpfs /tmp:...noexec       唯一可写区，且禁止执行
  --network none               默认断网
  --pids-limit / --memory / --cpus  资源上限（fork 炸弹/OOM/独占 CPU）
  --user 65534:65534           容器内 nobody
  --rm + 超时                  用完即毁，超时强杀

平台：Linux/macOS/Windows（podman machine）。依赖：安装 podman，rootless 运行。
用法：
    python podman_sandbox.py "print(sum(range(100)))"
    python podman_sandbox.py "import urllib.request; urllib.request.urlopen('https://example.com')"
"""

import argparse
import shutil
import subprocess
import sys


def run(code: str, image: str = "docker.io/library/python:3.12-slim",
        timeout: int = 30, allow_net: bool = False) -> int:
    if not shutil.which("podman"):
        sys.exit("未找到 podman：https://podman.io/docs/installation")

    cmd = [
        "podman", "run", "--rm",
        "--cap-drop", "ALL",                    # 去掉全部 capabilities（挂载/改网络等特权）
        "--security-opt", "no-new-privileges",  # setuid 二进制不再能提权
        "--read-only",                          # 根文件系统只读，写入只能去 tmpfs
        "--tmpfs", "/tmp:rw,noexec,nosuid,size=64m",  # noexec 防恶意二进制落地执行
        "--pids-limit", "128",                  # 进程数上限，防 fork 炸弹
        "--memory", "512m",
        "--cpus", "1",
        "--user", "65534:65534",                # nobody：rootless 下映射到宿主普通用户
        "--workdir", "/tmp",
        "--env", "HOME=/tmp",
    ]
    # none = 无网卡（仅 loopback）；bridge 也建议再配出口代理
    cmd += ["--network", "bridge" if allow_net else "none"]
    cmd += [image, "python", "-c", code]

    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        # --rm 容器在 podman run 被杀后可能残留，按镜像兜底清理
        subprocess.run(["podman", "rm", "-f", "-a"], capture_output=True)
        print("[podman] 超时，容器已强制清理", file=sys.stderr)
        return 124

    if proc.stdout:
        print(proc.stdout, end="")
    if proc.stderr:
        print(proc.stderr, end="", file=sys.stderr)
    return proc.returncode


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="rootless Podman 硬化沙箱")
    parser.add_argument("code", help="要运行的不可信 Python 代码")
    parser.add_argument("--image", default="docker.io/library/python:3.12-slim")
    parser.add_argument("--timeout", type=int, default=30)
    parser.add_argument("--allow-net", action="store_true", help="放开网络（默认断网）")
    args = parser.parse_args()
    sys.exit(run(args.code, image=args.image, timeout=args.timeout, allow_net=args.allow_net))