# 沙箱工程上手实践（Hands-on Practices）

按隔离级别从低到高，每一级一个文件夹：一份中文工程文档（概念、主流产品选型、快速上手、边界与 trade-off）+ `src/` 里可直接运行的 Python 脚本。

配套理论：主指南 [README.zh-CN.md](../README.zh-CN.md) / [English](../README.md)。

## 七个级别

| 级别 | 边界由谁强制 | 启动开销 | 主流方案 | 文档 |
| :---- | :---- | :---- | :---- | :---- |
| 01 进程级 | 内核限制（rlimit/seccomp），无新边界 | ≈0 | resource、pyseccomp、nsjail | [01-process](01-process/README.md) |
| 02 运行时级 | 语言运行时（WASM/V8） | 微秒~毫秒 | Wasmtime、PyMiniRacer、Deno | [02-runtime](02-runtime/README.md) |
| 03 OS 原生 | 宿主内核（namespaces/Landlock/Seatbelt） | ≈0 | srt、nono、bubblewrap、sandbox-exec | [03-os-native](03-os-native/README.md) |
| 04 轻量容器 | 宿主内核，无 daemon | 毫秒~秒 | rootless Podman、Incus、nspawn | [04-lightweight-container](04-lightweight-container/README.md) |
| 05 Docker | 宿主内核 + 完整生态 | 百毫秒~秒 | docker-py、llm-sandbox、gVisor/Kata runtime | [05-docker](05-docker/README.md) |
| 06 VM/MicroVM | 硬件虚拟化，独立客户内核 | 百毫秒（microVM） | E2B、microsandbox、Firecracker | [06-vm](06-vm/README.md) |
| 07 K8s 编排 | 底层 runtime × 规模化管理 | 取决于 runtime | Agent Sandbox、RuntimeClass、硬化 Pod | [07-k8s](07-k8s/README.md) |

## 怎么选（30 秒版）

1. **先定威胁模型**：可信代码防事故 → 01/03；不可信单租户 → 04/05；敌意多租户 → 06。
2. **再看调用频率**：逐命令 → 03；每请求 → 02/06(microVM)；每会话 → 05/06。
3. **最后看规模**：十个以下沙箱别上 K8s；上百并发沙箱 → 07 + warm pool。
4. 完整决策框架见主指南 [第 9 章](../README.zh-CN.md#9-选型决策框架)。

## 运行环境说明

- 脚本以 **Linux/macOS** 为主（沙箱机制多为 POSIX/内核特性）；Windows 用户建议 WSL2，或选跨平台方案（Podman machine、microsandbox WHP、E2B 云端）。
- 每个脚本头部注明平台与依赖；缺依赖会给出安装提示后退出，不会静默失败。
- 云沙箱（E2B）需要 API key；K8s 脚本需要可用集群（kind/minikube 即可实验）。
- 所有脚本都是**教学演示**：生产化请对照各文档的硬化清单与 trade-off 补齐策略、审计与回收。

## 目录结构

```
practices/
├── README.md                  ← 本索引
├── 01-process/                README.md + src/{rlimit,seccomp}_sandbox.py
├── 02-runtime/                README.md + src/{wasm_sandbox,js_isolate}.py
├── 03-os-native/              README.md + src/{bwrap,seatbelt}_sandbox.py
├── 04-lightweight-container/  README.md + src/{podman_sandbox,incus_sandbox}.py
├── 05-docker/                 README.md + src/{docker_sandbox,llm_sandbox_demo}.py
├── 06-vm/                     README.md + src/{e2b_sandbox,microsandbox_demo,firecracker_api}.py
└── 07-k8s/                    README.md + src/{k8s_pod_sandbox,agent_sandbox_demo}.py
```