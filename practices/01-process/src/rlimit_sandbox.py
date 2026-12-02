#!/usr/bin/env python3
"""进程级沙箱演示 1：rlimit 资源上限 + 超时 + 环境净化。

在子进程中运行不可信 Python 代码，施加：
  - RLIMIT_CPU    CPU 时间上限（秒）
  - RLIMIT_AS     虚拟内存上限
  - RLIMIT_FSIZE  单文件写入上限
  - RLIMIT_NPROC  用户进程数上限（防 fork 炸弹）
  - RLIMIT_NOFILE 文件描述符上限
  - 超时强杀、清空环境变量、python -I 隔离模式、临时目录 cwd

平台：Linux / macOS（依赖 POSIX resource 模块）。
注意：这不是安全边界，只是"保险丝"。恶意代码仍可读取本用户可读的文件。

用法：
    python rlimit_sandbox.py "print(sum(range(10**6)))"
    python rlimit_sandbox.py "while True: pass" --timeout 3
"""

import argparse
import os
import subprocess
import sys
import tempfile

try:
    import resource
except ImportError:
    sys.exit("本脚本仅支持 Linux/macOS（需要 POSIX resource 模块）。Windows 请用 WSL2。")


def set_limits(cpu_sec: int, mem_mb: int, fsize_mb: int, nproc: int, nofile: int):
    """preexec_fn：fork 之后、exec 之前，在子进程里生效。"""

    def _apply():
        # 元组为 (软限制, 硬限制)：CPU 超软限发 SIGXCPU，超硬限直接 SIGKILL
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_sec, cpu_sec + 1))
        mem = mem_mb * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_AS, (mem, mem))
        fsize = fsize_mb * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_FSIZE, (fsize, fsize))
        resource.setrlimit(resource.RLIMIT_NPROC, (nproc, nproc))
        resource.setrlimit(resource.RLIMIT_NOFILE, (nofile, nofile))
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))  # 不产生 core dump

    return _apply


def run_sandboxed(code: str, timeout: int = 5, mem_mb: int = 256) -> int:
    # 临时目录作为 cwd：代码的相对路径写入落在这里，退出即销毁
    with tempfile.TemporaryDirectory(prefix="rlimit-sbx-") as workdir:
        # 清空宿主环境变量：防止 API key 等凭证经 env 泄入不可信代码
        env = {"PATH": "/usr/bin:/bin", "HOME": workdir, "LANG": "C.UTF-8"}
        cmd = [sys.executable, "-I", "-B", "-c", code]  # -I 隔离模式：忽略用户 site 与 PYTHON* 环境变量
        try:
            proc = subprocess.run(
                cmd,
                cwd=workdir,
                env=env,
                preexec_fn=set_limits(cpu_sec=timeout, mem_mb=mem_mb, fsize_mb=8, nproc=32, nofile=64),
                capture_output=True,
                text=True,
                timeout=timeout + 1,  # 墙钟超时兜底（RLIMIT_CPU 只计 CPU 时间）
            )
        except subprocess.TimeoutExpired:
            print("[sandbox] 墙钟超时，子进程已被杀死", file=sys.stderr)
            return 124  # 沿用 timeout(1) 的超时退出码约定

        if proc.stdout:
            print(proc.stdout, end="")
        if proc.stderr:
            print(proc.stderr, end="", file=sys.stderr)
        # subprocess 约定：负返回码表示被信号终止（如 -24 = SIGXCPU）
        if proc.returncode < 0:
            print(f"[sandbox] 子进程被信号 {-proc.returncode} 终止（如 SIGXCPU=CPU 超限）", file=sys.stderr)
        return proc.returncode


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="rlimit 进程级沙箱演示")
    parser.add_argument("code", help="要运行的不可信 Python 代码")
    parser.add_argument("--timeout", type=int, default=5, help="CPU/墙钟超时秒数（默认 5）")
    parser.add_argument("--mem", type=int, default=256, help="内存上限 MB（默认 256）")
    args = parser.parse_args()
    sys.exit(run_sandboxed(args.code, timeout=args.timeout, mem_mb=args.mem))