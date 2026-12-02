# 06 · 虚拟机与 MicroVM 沙箱

> 返回 [实践索引](../README.md) · 对应主指南 [2.1 MicroVM](../../README.zh-CN.md#21-microvm-硬件级隔离)、[第 4 章 云端平台](../../README.zh-CN.md#4-云端与-saas-平台)、[第 5 章 自托管平台](../../README.zh-CN.md#5-自托管服务器平台)、[第 8 章](../../README.zh-CN.md#8-docker-与-microvm-对比)

## 概念

每个沙箱一个**独立客户内核**，由硬件虚拟化（KVM / Apple Virtualization.framework / WHP）强制边界。Guest 里的内核漏洞打不穿宿主——这是与容器层的本质区别。MicroVM（Firecracker/libkrun）砍掉传统 VM 的设备模拟，把启动压到百毫秒级、内存开销压到几 MiB。

**定位**：敌意、多租户代码的默认答案。代价：需要虚拟化支持、镜像/rootfs 管理、比容器更高的运维复杂度。

## 主流产品选型

| 方案 | 形态 | 平台 | 适用场景 |
| :---- | :---- | :---- | :---- |
| **[E2B](https://e2b.dev/)** | 云 SaaS + Python/TS SDK | 云端 | 最快给 LLM 应用接上 Firecracker 沙箱（脚本 1） |
| **[microsandbox](https://github.com/superradcompany/microsandbox)** | 自托管库 + SDK，无 daemon | Linux(KVM)/macOS(AS)/Windows(WHP) | 本地/自有服务器跑 OCI 镜像的 microVM（脚本 2） |
| **[Firecracker](https://firecracker-microvm.github.io/)** | VMM + REST API | Linux(KVM) | 自建沙箱平台的底层原语（脚本 3） |
| **[Kata Containers](https://katacontainers.io/)** | OCI runtime | Linux | 保留 Docker/K8s 接口，每容器一个 VM |
| **[Docker Sandboxes (sbx)](https://docs.docker.com/ai/sandboxes/)** | 官方 CLI | macOS/Windows/Linux | 本地 AI 代理套 microVM（见主指南 6.1） |
| **[Lima](https://lima-vm.io/)** / **[CubeSandbox](https://github.com/tektite-io/CubeSandbox)** 等 | 本地 VM 工具 | macOS/Linux | 开发环境级隔离（见主指南 6.1/6.3） |

选型建议：不想管基础设施 → E2B；数据不出域 → microsandbox；要完全掌控 VMM/内核/快照 → Firecracker API 自建。

## 快速上手

```bash
# 脚本 1：E2B 云沙箱（需 E2B_API_KEY，https://e2b.dev 注册）
pip install e2b-code-interpreter
export E2B_API_KEY=...        # Windows PowerShell: $env:E2B_API_KEY="..."
python src/e2b_sandbox.py

# 脚本 2：microsandbox 本地 microVM（Linux 需 KVM；macOS 需 Apple Silicon）
pip install microsandbox
python src/microsandbox_demo.py

# 脚本 3：Firecracker REST API 裸驱动（Linux + KVM + 自备 kernel/rootfs）
python src/firecracker_api.py --socket /tmp/firecracker.sock \
    --kernel ./vmlinux --rootfs ./rootfs.ext4
```

## 脚本说明

| 文件 | 演示内容 |
| :---- | :---- |
| [src/e2b_sandbox.py](src/e2b_sandbox.py) | `e2b-code-interpreter` SDK：创建沙箱 → `run_code` 执行 → 读 logs/错误 → 文件读写 → 销毁；云端按秒计费、用完即毁 |
| [src/microsandbox_demo.py](src/microsandbox_demo.py) | 新版 SDK（已验证）：`Sandbox.create(name, image=..., cpus=..., memory=...)` → `exec` → `stdout_text` → `stop`；OCI 镜像直接跑在 microVM 里 |
| [src/firecracker_api.py](src/firecracker_api.py) | 纯标准库走 Unix socket 调 Firecracker REST API：machine-config → boot-source → drives → InstanceStart；展示"自建平台"的最小控制面 |

## 边界与 Trade-off

- **独立内核 ≠ 零风险**：VMM 自身（virtio 设备、API）仍是攻击面，Firecracker 用 jailer + seccomp 再包一层（纵深防御）。
- **前置条件硬**：Linux 要 `/dev/kvm`；云主机需嵌套虚拟化或裸金属；macOS 要 Apple Silicon；Windows 要 WHP。CI 里先探测再降级。
- **启动与密度**：microVM 百毫秒级 + 几 MiB 开销，可每请求一个；传统 VM 秒级 + 数百 MiB，只适合每会话。
- **状态成本**：持久沙箱方便但闲置计费；一次性 + 快照恢复是成本最优解（E2B/microsandbox 均支持快照）。
- **凭证边界**：云沙箱里别放长期密钥；用占位令牌 + 代理注入（主指南 [第 7 章](../../README.zh-CN.md#7-凭证注入代理)），microsandbox 的 secrets 机制即此模式。

## 何时升级到下一层

沙箱数量上规模、要跨节点调度、warm pool 与声明式生命周期 → [07-k8s](../07-k8s/README.md)（Agent Sandbox + Kata/gVisor RuntimeClass）。