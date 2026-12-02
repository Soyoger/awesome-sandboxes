#!/usr/bin/env python3
"""Docker 沙箱演示 1：docker-py 全参数硬化容器。

与 podman_sandbox.py 同一份硬化清单，用官方 Python SDK 表达，
适合集成进自己的平台代码（而非 shell 拼接）。

依赖：pip install docker；本机可用 Docker daemon。
用法：
    python docker_sandbox.py "print(sum(range(100)))"
    python docker_sandbox.py "print('gvisor')" --runtime runsc   # 需已安装 gVisor
"""

import argparse
import sys

try:
    import docker
except ImportError:
    sys.exit("缺少依赖：pip install docker")


def run_sandboxed(code: str, image: str = "python:3.12-slim", timeout: int = 30,
                  allow_net: bool = False, runtime: str | None = None) -> int:
    client = docker.from_env()
    container = client.containers.run(
        image,
        ["python", "-c", code],
        detach=True,  # 先创建再 wait，才能施加墙钟超时并强杀
        # —— 硬化清单 ——
        cap_drop=["ALL"],
        security_opt=["no-new-privileges:true"],
        read_only=True,
        tmpfs={"/tmp": "rw,noexec,nosuid,size=64m"},  # 只读根之外的唯一可写区
        network_disabled=not allow_net,
        mem_limit="512m",
        nano_cpus=1_000_000_000,  # 1 CPU（单位：十亿分之一核）
        pids_limit=128,           # 容器内进程数上限，防 fork 炸弹
        user="65534:65534",       # nobody
        working_dir="/tmp",
        environment={"HOME": "/tmp"},
        runtime=runtime,          # 可选 runsc（gVisor）/ kata-runtime
    )
    try:
        try:
            # wait 阻塞到容器退出；超时抛异常 → kill 兜底
            result = container.wait(timeout=timeout)
            exit_code = result.get("StatusCode", 1)
        except Exception:
            container.kill()
            print("[docker] 超时，容器已强杀", file=sys.stderr)
            exit_code = 124

        # 分流 stdout/stderr，保持与本地执行一致的输出语义
        logs = container.logs(stdout=True, stderr=False).decode(errors="replace")
        errs = container.logs(stdout=False, stderr=True).decode(errors="replace")
        if logs:
            print(logs, end="")
        if errs:
            print(errs, end="", file=sys.stderr)
        return exit_code
    finally:
        container.remove(force=True)  # 用完即毁


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="docker-py 硬化沙箱")
    parser.add_argument("code", help="要运行的不可信 Python 代码")
    parser.add_argument("--image", default="python:3.12-slim")
    parser.add_argument("--timeout", type=int, default=30)
    parser.add_argument("--allow-net", action="store_true")
    parser.add_argument("--runtime", default=None, help="如 runsc（gVisor）或 kata-runtime")
    args = parser.parse_args()
    sys.exit(run_sandboxed(args.code, image=args.image, timeout=args.timeout,
                           allow_net=args.allow_net, runtime=args.runtime))