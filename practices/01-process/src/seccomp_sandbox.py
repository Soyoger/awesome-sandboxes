#!/usr/bin/env python3
"""进程级沙箱演示 2：seccomp-BPF 系统调用白名单。

fork 一个子进程，在子进程里装载 seccomp 过滤器：
  - 默认动作 ERRNO(EPERM)：未放行的 syscall 返回"操作不允许"（比 KILL 更适合演示）
  - 白名单只放行纯计算所需的 syscall
  - 演示：open() 读文件被拒、socket() 联网被拒，而算术正常

平台：仅 Linux。依赖：pip install pyseccomp
注意：seccomp 缩小内核攻击面，但子进程仍共享内核与用户身份；
      生产环境请叠加 namespaces（见 nsjail）或升级到更高层级。

用法：
    python seccomp_sandbox.py
"""

import errno
import os
import sys

if not sys.platform.startswith("linux"):
    sys.exit("seccomp 仅支持 Linux。")

try:
    import pyseccomp as seccomp
except ImportError:
    sys.exit("缺少依赖：pip install pyseccomp")

# 纯计算所需的最小 syscall 集合（CPython 运行 print/算术会用到）。
# 不同 Python 版本/平台略有差异，缺哪个就按报错补哪个——这本身就是 seccomp 调优的日常。
ALLOWED = [
    "read", "write", "readv", "writev", "close", "fstat", "newfstatat",
    "lseek", "mmap", "mprotect", "munmap", "brk", "mremap", "madvise",
    "rt_sigaction", "rt_sigprocmask", "rt_sigreturn", "sigaltstack",
    "ioctl", "pread64", "pwrite64", "sched_yield", "nanosleep",
    "clock_gettime", "clock_nanosleep", "getpid", "gettid", "getuid",
    "geteuid", "getgid", "getegid", "getrandom", "futex",
    "set_robust_list", "get_robust_list", "prlimit64",
    "exit", "exit_group", "execve",  # execve 保留以便演示；更严格可去掉
    "dup", "dup2", "dup3", "pipe2", "epoll_create1", "epoll_ctl", "epoll_wait",
    "eventfd2", "poll", "ppoll", "select", "pselect6",
]


def install_filter():
    # NO_NEW_PRIVS 是装载 seccomp 的前提：此后 execve 不能提权
    # ERRNO(EPERM)：被拒调用返回错误码，进程可捕获异常继续演示；
    # 生产常用 KILL_PROCESS 直接杀进程，避免攻击者反复探测白名单边界
    f = seccomp.SyscallFilter(defaction=seccomp.ERRNO(errno.EPERM))
    for name in ALLOWED:
        try:
            f.add_rule(seccomp.ALLOW, name)
        except RuntimeError:
            pass  # 本内核/架构不存在的 syscall，跳过
    f.load()  # 经 prctl 装入内核；fork/exec 后依然生效，且不可卸载


def child():
    install_filter()
    print("[child] seccomp 过滤器已装载，默认拒绝")

    print("[child] 纯计算:", sum(range(100)))

    # open() 底层是 openat syscall，不在白名单 → EPERM → PermissionError
    try:
        with open("/etc/passwd") as fp:
            fp.read()
        print("[child] !! open() 竟然成功了——白名单过宽")
    except PermissionError:
        print("[child] open('/etc/passwd') 被拦截 (EPERM) ✓")

    # socket() 被拒 = 一切 TCP/UDP 出口从源头切断（比防火墙更靠近应用）
    import socket as _socket
    try:
        _socket.socket(_socket.AF_INET, _socket.SOCK_STREAM)
        print("[child] !! socket() 竟然成功了——白名单过宽")
    except PermissionError:
        print("[child] socket() 被拦截 (EPERM) ✓")

    os._exit(0)  # 跳过 atexit/缓冲刷新——它们可能触发被拒 syscall


if __name__ == "__main__":
    pid = os.fork()
    if pid == 0:
        child()
    else:
        _, status = os.waitpid(pid, 0)  # 阻塞回收子进程，避免僵尸进程
        code = os.waitstatus_to_exitcode(status)
        print(f"[parent] 子进程退出码: {code}")
        sys.exit(code)