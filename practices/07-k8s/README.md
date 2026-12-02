# 07 · Kubernetes 编排级沙箱

> 返回 [实践索引](../README.md) · 对应主指南 [5.4 Kubernetes Agent Sandbox](../../README.zh-CN.md#kubernetes-agent-sandbox)、[2.2 应用内核](../../README.zh-CN.md#22-应用内核)

## 概念

K8s 本身**不是隔离技术**，而是编排层：调度、生命周期、网络策略、资源配额。隔离强度由底层 runtime 决定——默认 runc 共享内核；换 RuntimeClass 到 gVisor（应用内核）或 Kata（每 Pod 一个 VM）才提升边界。**编排级 = 隔离技术 × 规模化管理**。

**定位**：沙箱数量上规模（百千租户、warm pool、自动回收）时的答案。单脚本场景用 K8s 是杀鸡用牛刀。

## 主流产品选型

| 方案 | 形态 | 适用场景 |
| :---- | :---- | :---- |
| **[Agent Sandbox](https://agent-sandbox.sigs.k8s.io/)**（kubernetes-sigs） | Sandbox CRD + controller + Python/Go SDK | AI 代理沙箱的官方编排器：稳定身份、持久存储、warm pool（脚本 2） |
| **原生 Pod + 硬化 securityContext** | kubernetes Python client | 自己控制一切：一次性 Pod 跑不可信代码（脚本 1） |
| **[gVisor RuntimeClass](https://gvisor.dev/docs/user_guide/quick_start/kubernetes/)** | `runtimeClassName: gvisor` | 一行切换应用内核，GKE Sandbox 即此 |
| **[Kata Containers](https://katacontainers.io/)** | `runtimeClassName: kata` | 每 Pod 独立内核，兼容 K8s 生态 |
| **[llm-sandbox (K8s 后端)](https://github.com/vndee/llm-sandbox)** | Python 库 | 已有 llm-sandbox 代码，后端从 Docker 切到 K8s |

选型建议：AI 代理/代码执行平台 → Agent Sandbox（warm pool 把冷启动摊平）；通用不可信 Job → 硬化 Pod + gVisor/Kata RuntimeClass。

## 快速上手

```bash
# 前置：可用集群（kubectl 已配置）。kind/minikube 即可做实验。

# 脚本 1：原生 Pod 硬化沙箱（可选 --runtime-class gvisor）
pip install kubernetes
python src/k8s_pod_sandbox.py "print('hello from k8s')"

# 脚本 2：Agent Sandbox（先装 controller 与 warm pool，见下）
kubectl apply -f https://github.com/kubernetes-sigs/agent-sandbox/releases/latest/download/sandbox-with-extensions.yaml
pip install k8s-agent-sandbox
python src/agent_sandbox_demo.py --warmpool python-sandbox-warmpool
```

## 脚本说明

| 文件 | 演示内容 |
| :---- | :---- |
| [src/k8s_pod_sandbox.py](src/k8s_pod_sandbox.py) | kubernetes client 创建一次性 Pod：runAsNonRoot、drop ALL caps、seccomp RuntimeDefault、禁止提权、资源 limits、activeDeadlineSeconds、不挂 serviceaccount token；轮询完成后取日志并删除 |
| [src/agent_sandbox_demo.py](src/agent_sandbox_demo.py) | 官方 `k8s-agent-sandbox` SDK（已验证）：`SandboxClient` + 本地隧道连接 → `create_sandbox(warmpool=...)` → `commands.run` → `terminate`；展示 warm pool 领取模式 |

## 边界与 Trade-off

- **编排不产生隔离**：默认 runc Pod 的边界与 Docker 相同。`runtimeClassName` 才是隔离强度的开关。
- **warm pool 摊平冷启动**：Kata/gVisor 冷启动百毫秒~秒级；预暖池领取可做到亚秒。代价是闲置池的成本。
- **网络策略是第二道墙**：NetworkPolicy 默认拒绝出口 + 只放行代理，与沙箱内策略互补（纵深防御）。
- **控制面也是攻击面**：RBAC 最小化、不挂 serviceaccount token、Pod Security Standards 强制 restricted。
- **复杂度税**：etcd/controller/CRD 的运维成本，只有规模收益能覆盖。十个以下沙箱别上 K8s。

## 层级回顾

至此七层走完：进程 → 运行时 → OS 原生 → 轻量容器 → Docker → VM → K8s。
回到主指南 [第 9 章 选型决策框架](../../README.zh-CN.md#9-选型决策框架) 按威胁模型做最终决策。