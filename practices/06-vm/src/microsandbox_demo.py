#!/usr/bin/env python3
"""VM 级沙箱演示 2：microsandbox 本地 microVM（自托管，无 daemon）。

新版 SDK（2026 验证）：Sandbox.create 直接把 OCI 镜像跑进 microVM，
作为子进程嵌入你的应用，无需服务器。

平台要求：Linux 需 KVM；macOS 需 Apple Silicon；Windows 需 WHP。
依赖：pip install microsandbox
用法：python microsandbox_demo.py

注意：microsandbox 仍为 beta，API 可能变化；以官方 README 为准。
"""

import asyncio
import sys

try:
    from microsandbox import Sandbox
except ImportError:
    sys.exit("缺少依赖：pip install microsandbox")


async def main():
    # create = 拉取 OCI 镜像 + 启动 microVM 子进程（无 daemon、无服务器）
    sandbox = await Sandbox.create(
        "demo-sandbox",
        image="python",
        cpus=1,
        memory=512,  # MiB
    )
    try:
        print("[msb] microVM 已启动")

        # 1. 在独立内核里执行代码；exec 参数是 argv 列表，不经 shell 解析，避免注入
        output = await sandbox.exec("python", ["-c", "print('hello from microVM')"])
        print("[msb] stdout:", output.stdout_text.strip())

        # 2. 完整 Linux 环境：任意命令、任意依赖
        output = await sandbox.exec("python", ["-c", "import sys; print(sys.version)"])
        print("[msb] python:", output.stdout_text.strip())

        # 3. 错误隔离
        output = await sandbox.exec("python", ["-c", "raise ValueError('boom')"])
        print("[msb] 异常被隔离在 guest 内, stderr:", output.stderr_text.strip()[:80])
    finally:
        await sandbox.stop()  # 关闭 VM 进程；需保留状态可用快照（见官方 CLI）
        print("[msb] 沙箱已停止")


if __name__ == "__main__":
    asyncio.run(main())