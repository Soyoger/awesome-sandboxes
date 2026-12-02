# 01 · 进程级沙箱（Process-Level）

> 返回 [实践索引](../README.md) · 对应主指南 [第 2 章 沙箱技术](../../README.zh-CN.md#2-沙箱技术)

## 概念

不创建新的隔离边界，只在**同一个进程/子进程**上施加约束：资源上限（rlimit）、系统调用过滤（seccomp）、权限裁剪（capabilities、no_new_privs）。代码仍与宿主共享内核、文件系统与用户身份。

**定位**：防"事故"（死循环、内存爆炸、误删文件），不防"恶意"。适合作为纵深防御的最内层，或可信代码的保险丝。

## 主流产品选型

| 方案 | 机制 | 平台 | 适用场景 |
| :---- | :---- | :---- | :---- |
| **Python `resource` + `subprocess`** | rlimit 资源上限 + 超时 | Linux/macOS | 给不可信计算加保险丝，零依赖 |
| **[pyseccomp](https://github.com/seccomp/libseccomp)** | seccomp-BPF 系统调用白名单 | Linux | 禁止子进程 open/socket 等危险调用 |
| **[nsjail](https://github.com/google/nsjail)** | namespaces + seccomp + rlimit + cgroups | Linux | 进程级里最强的组合拳（Google 生产使用） |
| **[minijail](https://github.com/google/minijail)** | 同上，ChromeOS 出品 | Linux | 嵌入式/系统服务 |
| **systemd 沙箱选项** | `ProtectSystem=`、`PrivateTmp=`、`SystemCallFilter=` 等 | Linux | 给长期运行的服务加约束，零代码 |

选型建议：临时跑一段代码 → rlimit + seccomp 脚本即可；要长期跑不可信服务 → 直接上 nsjail 或更高层级。

## 快速上手

```bash
# 脚本 1：资源上限 + 超时 + 环境净化（仅 Linux/macOS）
python src/rlimit_sandbox.py "print(sum(range(10**6)))"

# 脚本 2：seccomp 系统调用白名单（仅 Linux）
pip install pyseccomp
python src/seccomp_sandbox.py
```

## 脚本说明

| 文件 | 演示内容 |
| :---- | :---- |
| [src/rlimit_sandbox.py](src/rlimit_sandbox.py) | 子进程跑不可信代码：CPU/内存/文件大小/进程数上限、超时强杀、清空环境变量、隔离模式 `-I`、临时目录 cwd |
| [src/seccomp_sandbox.py](src/seccomp_sandbox.py) | fork 子进程装载 seccomp-BPF 过滤器：默认拒绝（返回 EPERM），放行计算所需 syscall；演示 `open()` 与 `socket()` 被拦截 |

## 边界与 Trade-off

- **共享内核 = 共享攻击面**：任何内核漏洞都能穿透；seccomp 缩小攻击面但不消除。
- **同用户身份**：子进程仍能读该用户可读的一切文件（除非叠加 seccomp/Landlock）。
- **rlimit 不是安全边界**：`RLIMIT_AS` 挡不住 mmap 技巧，超时挡不住 fork 炸弹的全部变体（需配合 `RLIMIT_NPROC`）。
- **成本几乎为零**：无启动开销，适合逐命令、高频调用。
- Windows 无 rlimit/seccomp，对应物是 Job Objects 与 AppContainer（见 [03-os-native](../03-os-native/README.md) 的 MXC 介绍）。

## 何时升级到下一层

代码来自外部用户、需要文件系统/网络边界、或多租户 → 升级到 [02-runtime](../02-runtime/README.md)（语言级）或 [03-os-native](../03-os-native/README.md)（内核强制边界）。