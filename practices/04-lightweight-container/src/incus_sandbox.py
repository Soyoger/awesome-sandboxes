#!/usr/bin/env python3
"""轻量容器演示 2：Incus 系统容器完整生命周期。

与一次性容器不同，系统容器是"一台小机器"：有 init、可跑服务、状态持久。
本脚本演示完整生命周期：
    launch（从镜像创建并启动）
    exec   （在容器里执行代码）
    file push / pull（宿主与容器互传文件）
    delete （强制删除，含运行中）

平台：Linux。依赖：安装并初始化 Incus（incus admin init）。
用法：
    python incus_sandbox.py "print('hello from system container')"
    python incus_sandbox.py "print(1+1)" --name my-box --keep
"""

import argparse
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

# images: 是 linuxcontainers.org 公共镜像远端；ubuntu/24.04 自带 python3
IMAGE = "images:ubuntu/24.04"


def incus(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    cmd = ["incus", *args]
    print("[incus] " + " ".join(cmd), file=sys.stderr)
    return subprocess.run(cmd, capture_output=True, text=True, check=check)


def main():
    if not shutil.which("incus"):
        sys.exit("未找到 incus：https://linuxcontainers.org/incus/docs/main/installing/")

    parser = argparse.ArgumentParser(description="Incus 系统容器生命周期演示")
    parser.add_argument("code", help="要在容器里执行的 Python 代码")
    parser.add_argument("--name", default="demo-sandbox")
    parser.add_argument("--keep", action="store_true", help="演示后保留容器")
    args = parser.parse_args()
    name = args.name

    try:
        # 1. 创建并启动（首次会拉取镜像，耗时较长）
        # launch = create + start；系统容器带 init，像一台小机器
        incus("launch", IMAGE, name)

        # 2. 等待容器内网络/agent 就绪（简单轮询 exec）
        for _ in range(30):
            probe = incus("exec", name, "--", "true", check=False)
            if probe.returncode == 0:
                break
            time.sleep(1)

        # 3. 执行不可信代码
        # "--" 分隔 incus 参数与容器内命令；check=False 让代码错误正常回传
        result = incus("exec", name, "--", "python3", "-c", args.code, check=False)
        print(result.stdout, end="")
        if result.stderr:
            print(result.stderr, end="", file=sys.stderr)

        # 4. 文件互传：push 一个输入文件，pull 一个输出文件
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "input.txt"
            src.write_text("data from host\n")
            # 文件互传语法：incus file push <宿主路径> <容器名>/<容器路径>
            incus("file", "push", str(src), f"{name}/root/input.txt")
            incus("exec", name, "--", "sh", "-c",
                  "cp /root/input.txt /root/output.txt && echo processed >> /root/output.txt")
            dst = Path(tmp) / "output.txt"
            incus("file", "pull", f"{name}/root/output.txt", str(dst))
            print("[incus] 回传文件内容:", dst.read_text().strip())

        sys.exit(result.returncode)
    finally:
        if not args.keep:
            # 5. 强制删除（运行中也删），不留状态
            incus("delete", "--force", name, check=False)


if __name__ == "__main__":
    main()