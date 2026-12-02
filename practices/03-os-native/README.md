# 03 · 操作系统原生沙箱（OS-Native）

> 返回 [实践索引](../README.md) · 对应主指南 [2.5 操作系统原生进程沙箱](../../README.zh-CN.md#25-操作系统原生进程沙箱)（[bubblewrap](../../README.zh-CN.md#bubblewrap) · [Seatbelt](../../README.zh-CN.md#macos-seatbelt) · [Landlock](../../README.zh-CN.md#landlock)）与 [第 6 章](../../README.zh-CN.md#6-ai-编码代理本地沙箱)

## 概念

用**操作系统自带的内核机制**给普通进程画边界：Linux 的 namespaces / Landlock / seccomp，macOS 的 Seatbelt（SBPL 策略），Windows 的 AppContainer / 受限令牌。不需要容器镜像，不需要虚拟机，启动开销≈零。

**定位**：本地 AI 编码代理的主流选择——把 `claude`、`codex`、`gemini` 等 CLI 包一层，文件只许写项目目录，网络只许走代理。边界由内核强制，但**仍共享内核**。

## 主流产品选型

| 方案 | 平台 | 机制 | 适用场景 |
| :---- | :---- | :---- | :---- |
| **[srt (Anthropic Sandbox Runtime)](https://github.com/anthropics/sandbox-runtime)** | macOS/Linux | Seatbelt / bubblewrap+seccomp + 代理 | 本地代理沙箱的事实标准参考实现 |
| **[nono](https://github.com/nolabs-ai/nono)** | macOS/Linux | Landlock / Seatbelt + 凭证代理 + 快照回滚 | 要"策略组合 + 原子回滚"的代理工作流 |
| **[bubblewrap](https://github.com/containers/bubblewrap)** | Linux | user namespaces + bind mount | 自己搭最小文件系统视图（Flatpak 底层） |
| **`sandbox-exec`** | macOS | SBPL 策略文件 | 系统自带，零安装；API 已弃用但 srt/Codex 仍在用 |
| **[Landlock](https://landlock.io/)** | Linux ≥5.13 | 非特权文件访问控制 | 进程自我设限，无需 root |
| **[Microsoft MXC](https://github.com/microsoft/mxc)** | Windows | AppContainer / 受限令牌 / 会话隔离 | Windows 上的进程级策略容器 |
| **[ai-jail](https://github.com/akitaonrails/ai-jail)** | macOS/Linux | Seatbelt / bwrap+Landlock+seccomp | 自动探测约 70 种工具的配置目录做最小放行 |

选型建议：包一个 AI CLI → 直接用 srt/nono；自己实现控制逻辑 → bwrap（Linux）+ sandbox-exec（macOS）脚本起步。

## 快速上手

```bash
# 脚本 1：bubblewrap（Linux，需安装 bwrap：apt install bubblewrap）
python src/bwrap_sandbox.py /path/to/project -- python3 -c "print('hi')"

# 脚本 2：Seatbelt（macOS 自带 sandbox-exec，零安装）
python3 src/seatbelt_sandbox.py /path/to/project -- python3 -c "print('hi')"
```

## 脚本说明

| 文件 | 演示内容 |
| :---- | :---- |
| [src/bwrap_sandbox.py](src/bwrap_sandbox.py) | 生成最小文件系统视图：tmpfs 根、只读系统目录、项目目录可写绑定、独立 PID/网络命名空间、`--die-with-parent` |
| [src/seatbelt_sandbox.py](src/seatbelt_sandbox.py) | 动态生成 SBPL 策略：`(deny default)` 起步，放行系统只读 + 项目读写 + 临时目录，默认断网（可选放行 localhost 代理） |

## 边界与 Trade-off

- **共享内核**：内核 0-day 可穿透。对"防代理误操作/防提示注入外泄"足够，对"跑敌意多租户代码"不够。
- **文件与网络必须一起管**：只读沙箱 + 不受限网络 = 数据外泄通道。srt 的设计哲学："两者都管，才叫沙箱"。
- **凭证不进沙箱**：配合代理注入（主指南 [第 7 章](../../README.zh-CN.md#7-凭证注入代理)），沙箱里只有占位令牌。
- **macOS 的 `sandbox-exec` 被标记弃用**但系统内部与主流工具仍依赖它；SBPL 无官方文档，策略靠逆向与试错。
- **Linux 发行版差异**：部分发行版禁用非特权 user namespaces（如旧版 Debian/Ubuntu AppArmor 限制），bwrap 会失败，需 sysctl 放行。
- **成本≈零**：无镜像、无启动等待，适合逐命令包裹。

## 何时升级到下一层

需要完整独立环境（自己的 /etc、包管理器、服务进程）→ [04-lightweight-container](../04-lightweight-container/README.md) 或 [05-docker](../05-docker/README.md)；需要独立内核 → [06-vm](../06-vm/README.md)。