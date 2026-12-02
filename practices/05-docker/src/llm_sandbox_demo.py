#!/usr/bin/env python3
"""Docker 沙箱演示 2：llm-sandbox 高层封装（LLM 代码执行器）。

llm-sandbox 把"容器生命周期 + 代码执行 + 产物提取"打包成会话 API，
后端可选 Docker / Kubernetes / Podman。适合快速给 LLM 应用接上代码执行。

依赖：pip install llm-sandbox；本机可用 Docker daemon。
用法：python llm_sandbox_demo.py

注意：高层封装的默认参数未必满足你的威胁模型，
      生产前请审计其容器配置（对照 05-docker/README.md 的硬化清单）。
"""

import sys

try:
    from llm_sandbox import SandboxSession
except ImportError:
    sys.exit("缺少依赖：pip install llm-sandbox")


def main():
    # 会话 = 一个容器生命周期；进入 with 拉镜像起容器，退出自动销毁
    with SandboxSession(lang="python", verbose=False) as session:
        # 1. 普通执行：run() 把代码写进容器临时文件再执行，返回结构化结果
        result = session.run("print('hello from llm-sandbox')")
        print("[llm-sandbox] stdout:", result.stdout.strip())
        print("[llm-sandbox] exit_code:", result.exit_code)

        # 2. 同一会话多次执行：容器复用，但每次 run 是独立进程，
        #    Python 变量不跨执行保留；要传状态请写文件（容器内 /tmp）
        session.run("open('/tmp/state.txt', 'w').write('41')")
        result = session.run("print(int(open('/tmp/state.txt').read()) + 1)")
        print("[llm-sandbox] 用文件传状态:", result.stdout.strip())

        # 3. 错误传播：异常在容器内进程里抛出，宿主只看到非零 exit_code
        result = session.run("raise ValueError('boom')")
        print("[llm-sandbox] 错误被隔离在容器内, exit_code =", result.exit_code)

        # 4. 产物提取思路：LLM 生成的图表/文件可用 session.extract_artifacts()
        #    或 copy_from_runtime() 取回宿主（参考库文档）。
        print("[llm-sandbox] 产物提取见 session.extract_artifacts / copy_from_runtime")


if __name__ == "__main__":
    main()