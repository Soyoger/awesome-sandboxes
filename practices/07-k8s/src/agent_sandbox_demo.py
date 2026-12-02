#!/usr/bin/env python3
"""K8s 编排级演示 2：Agent Sandbox 官方 Python SDK（warm pool 领取模式）。

kubernetes-sigs/agent-sandbox 把沙箱做成 K8s 一等公民：
  Sandbox CRD（agents.x-k8s.io/v1beta1）+ controller + warm pool。
SDK 从预暖池"领取"一个沙箱，避免冷启动；用完 terminate 归还/销毁。

前置条件：
  1. 集群已安装 controller 与 extensions：
     kubectl apply -f https://github.com/kubernetes-sigs/agent-sandbox/releases/latest/download/sandbox-with-extensions.yaml
  2. 已创建 SandboxWarmPool（参考官方 examples/，如 python-sandbox-warmpool）
  3. 已部署 sandbox-router（SDK 本地隧道模式依赖它）
  4. 本机 kubectl 可用（SDK 自动 port-forward）

依赖：pip install k8s-agent-sandbox
用法：
    python agent_sandbox_demo.py --warmpool python-sandbox-warmpool
"""

import argparse
import sys

try:
    from k8s_agent_sandbox import SandboxClient
    from k8s_agent_sandbox.models import SandboxLocalTunnelConnectionConfig
except ImportError:
    sys.exit("缺少依赖：pip install k8s-agent-sandbox")


def main():
    parser = argparse.ArgumentParser(description="Agent Sandbox warm pool 演示")
    parser.add_argument("--warmpool", default="python-sandbox-warmpool")
    parser.add_argument("--namespace", default="default")
    parser.add_argument("--router-namespace", default="agent-sandbox-system")
    args = parser.parse_args()

    # 本地隧道模式：SDK 自动 kubectl port-forward 到 sandbox-router，再经它路由到沙箱 Pod
    conn = SandboxLocalTunnelConnectionConfig(router_namespace=args.router_namespace)

    # with 退出时自动删除本客户端创建的沙箱
    with SandboxClient(connection_config=conn) as client:
        # 从 warm pool 领取预暖 Pod：跳过镜像拉取与冷启动
        sandbox = client.create_sandbox(warmpool=args.warmpool, namespace=args.namespace)
        print("[agent-sandbox] 已从 warm pool 领取沙箱")

        # commands.run 经 router 转发到沙箱内 runtime（默认 8888 端口）
        result = sandbox.commands.run("echo 'hello from agent sandbox'")
        print("[agent-sandbox] stdout:", result.stdout.strip())

        result = sandbox.commands.run("python3 -c \"print(6 * 7)\"")
        print("[agent-sandbox] 计算结果:", result.stdout.strip())

        # terminate 删除 SandboxClaim；池控制器决定回收还是补充预暖 Pod
        sandbox.terminate()
        print("[agent-sandbox] 沙箱已终止")


if __name__ == "__main__":
    main()