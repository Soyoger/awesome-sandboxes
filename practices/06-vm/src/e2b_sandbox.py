#!/usr/bin/env python3
"""VM 级沙箱演示 1：E2B 云沙箱（Firecracker microVM）。

E2B 把 Firecracker 托管成 SaaS：SDK 创建沙箱 → 执行代码 → 销毁，
按使用计费，无需自己管 KVM/内核/rootfs。

依赖：pip install e2b-code-interpreter
环境变量：E2B_API_KEY（https://e2b.dev 注册获取）
用法：python e2b_sandbox.py
"""

import os
import sys

try:
    from e2b_code_interpreter import Sandbox
except ImportError:
    sys.exit("缺少依赖：pip install e2b-code-interpreter")

if not os.environ.get("E2B_API_KEY"):
    sys.exit("请先设置 E2B_API_KEY 环境变量（https://e2b.dev 注册）。")


def main():
    # 创建即计费；with 退出调用 kill，云端销毁 microVM 停止计费
    with Sandbox() as sbx:
        print("[e2b] 沙箱已创建:", sbx.sandbox_id)

        # 1. 执行不可信代码：run_code 走沙箱内的 Jupyter kernel，支持富输出
        execution = sbx.run_code("print('hello from firecracker microVM')\nprint(6 * 7)")
        # logs 是流式日志；results 才是表达式值与图表等 MIME 产物
        print("[e2b] stdout:", execution.logs.stdout)
        if execution.error:
            print("[e2b] error:", execution.error)

        # 2. 错误隔离：异常只影响沙箱内
        execution = sbx.run_code("raise ValueError('boom')")
        print("[e2b] 异常被隔离:", execution.error.name if execution.error else None)

        # 3. 文件系统：files API 经安全通道读写 guest 文件系统，宿主无感
        sbx.files.write("/home/user/demo.txt", "artifact from sandbox")
        content = sbx.files.read("/home/user/demo.txt")
        print("[e2b] 文件回读:", content)

        # 4. 富产物：run_code 的 execution.results 可含图表等 MIME 产物
        execution = sbx.run_code("import sys; print(sys.version)")
        print("[e2b] python 版本:", execution.logs.stdout)


if __name__ == "__main__":
    main()