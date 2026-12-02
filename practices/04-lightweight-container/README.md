# 04 · 轻量级容器（Lightweight Containers）

> 返回 [实践索引](../README.md) · 对应主指南 [2.4 容器化](../../README.zh-CN.md#24-容器化)（[Docker/OCI](../../README.zh-CN.md#dockeroci-containers) · [Incus 系统容器](../../README.zh-CN.md#incus-system-containers)）

## 概念

介于"裸进程"与"Docker 生态"之间：**无守护进程、无镜像仓库依赖**的容器化。rootless Podman 用 fork/exec 直接起容器；systemd-nspawn 把一棵 rootfs 目录当"系统"跑；Incus/LXC 提供带 init 的完整系统容器。共享内核，靠 namespaces + cgroups + capabilities 画边界。

**定位**：想要容器的文件系统隔离，但不想装 Docker daemon、不想给 root、或想要"一台小机器"而不是"一个进程"。

## 主流产品选型

| 方案 | 形态 | rootless | 适用场景 |
| :---- | :---- | :---- | :---- |
| **[Podman](https://podman.io/)** | OCI 容器，无 daemon | ✅ 原生 | Docker 的无守护进程替代，CLI 兼容 |
| **[Incus](https://linuxcontainers.org/incus/)**（LXD 社区分支） | 系统容器 + VM，带 REST API | 部分 | 要"完整小机器"：init、多进程、持久状态 |
| **[systemd-nspawn](https://www.freedesktop.org/software/systemd/man/systemd-nspawn.html)** | rootfs 目录即容器 | ❌ 需 root | 调试 rootfs、构建流水线、极简环境 |
| **[hort](https://github.com/johnsilverio/hort)** | 轻量容器代理沙箱 | — | AI 代理场景的容器封装（见主指南 6.2） |
| **[LXC](https://linuxcontainers.org/lxc/)** | 系统容器 | 部分 | Incus 的底层原语，一般直接用 Incus |

选型建议：跑一次性不可信命令 → rootless Podman（脚本 1）；要长期有状态环境 → Incus（脚本 2）；只是想把目录隔离起来试试 → nspawn。

## 快速上手

```bash
# 脚本 1：rootless Podman 硬化容器（需安装 podman）
python src/podman_sandbox.py "print('hello from container')"

# 脚本 2：Incus 系统容器生命周期（需安装并初始化 incus）
python src/incus_sandbox.py "print('hello from system container')"
```

## 脚本说明

| 文件 | 演示内容 |
| :---- | :---- |
| [src/podman_sandbox.py](src/podman_sandbox.py) | 一次性硬化容器：`--cap-drop ALL`、`no-new-privileges`、只读根文件系统、tmpfs /tmp、断网、PID/内存/CPU 上限、非 root 用户、超时强杀 |
| [src/incus_sandbox.py](src/incus_sandbox.py) | 系统容器完整生命周期：launch → exec 执行代码 → file push/pull 传文件 → delete；展示"有状态小机器"与一次性容器的区别 |

## 边界与 Trade-off

- **仍共享内核**：与 Docker 同级的隔离强度，内核漏洞可逃逸。硬化配置（drop caps、seccomp、no-new-privileges）是必选项，不是可选项。
- **rootless ≠ 无风险**：user namespace 内的 root 映射到宿主普通用户，但 bind mount 进去的目录仍是真实文件——挂载面就是攻击面。
- **系统容器更重但更真**：Incus 有 init、能跑服务、状态持久；代价是启动秒级、要管理生命周期。一次性代码执行别用它。
- **nspawn 不是安全产品**：官方文档明确"不适合运行不可信代码"，只当作环境隔离工具。
- **无 daemon 的收益**：Podman 没有常驻 root 守护进程，少一个高价值攻击目标；CI 里也不需要 DinD。

## 何时升级到下一层

需要镜像生态、SDK 编排、成熟工具链 → [05-docker](../05-docker/README.md)；需要独立内核（敌意多租户）→ [06-vm](../06-vm/README.md)；需要 fleet 调度 → [07-k8s](../07-k8s/README.md)。