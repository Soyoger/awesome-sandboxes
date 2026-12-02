# 05 · Docker 容器沙箱

> 返回 [实践索引](../README.md) · 对应主指南 [2.4 容器化：Docker/OCI](../../README.zh-CN.md#dockeroci-containers)、[第 8 章 Docker 与 MicroVM 对比](../../README.zh-CN.md#8-docker-与-microvm-对比)、[6.1 Docker Sandboxes](../../README.zh-CN.md#docker-sandboxes)

## 概念

最成熟的容器生态：镜像分发、SDK 编排、卷/网络/资源管理一应俱全。安全上仍是**共享内核**——Docker 的默认配置不是沙箱，硬化后的配置才接近沙箱。主指南第 8 章的数据：约 69% 的容器安全事件源于配置错误而非内核漏洞。

**定位**：跑"完整程序 + 任意依赖"的不可信代码的性价比之选；敌意多租户场景请叠加 gVisor/Kata 或直接上 MicroVM。

## 主流产品选型

| 方案 | 形态 | 适用场景 |
| :---- | :---- | :---- |
| **[docker-py](https://docker-py.readthedocs.io/)** | 官方 Python SDK | 自己控制全部硬化参数（脚本 1） |
| **[llm-sandbox](https://github.com/vndee/llm-sandbox)** | Python 库，封装 Docker/K8s/Podman | LLM 生成代码的执行器，多语言、产物提取（脚本 2） |
| **[Docker Sandboxes (sbx)](https://docs.docker.com/ai/sandboxes/)** | Docker 官方代理沙箱 CLI | 给 Claude Code/Codex 等代理套 MicroVM（实为 microVM，见主指南 6.1） |
| **[gVisor runtime](https://gvisor.dev/)**（runsc） | OCI runtime | `--runtime=runsc` 一行切换应用内核，syscall 拦截 |
| **[Kata Containers](https://katacontainers.io/)** | OCI runtime | 每容器一个轻量 VM，兼容 Docker/K8s 接口 |
| **rootless Docker / Podman** | 部署形态 | 去掉 root daemon 这个高价值目标 |

选型建议：LLM 代码执行器 → llm-sandbox 起步，审计其默认参数；自研平台 → docker-py + 硬化清单；隔离强度不够 → 换 runtime（runsc/kata）而不是换 API。

## 快速上手

```bash
# 脚本 1：docker-py 硬化容器（需 Docker daemon）
pip install docker
python src/docker_sandbox.py "print('hello from docker')"

# 脚本 2：llm-sandbox 高层封装
pip install llm-sandbox
python src/llm_sandbox_demo.py
```

## 脚本说明

| 文件 | 演示内容 |
| :---- | :---- |
| [src/docker_sandbox.py](src/docker_sandbox.py) | docker-py 全参数硬化：cap_drop、no-new-privileges、只读根 + tmpfs、断网、mem/cpu/pids 上限、nobody 用户、超时强杀、用完即删；可选 `--runtime runsc` |
| [src/llm_sandbox_demo.py](src/llm_sandbox_demo.py) | `SandboxSession` 上下文管理器执行 LLM 风格代码，读取 stdout/stderr/exit_code；演示会话复用与产物（图片/文件）提取思路 |

## 硬化清单（生产必查）

- [ ] `cap_drop=["ALL"]`，按需加回最小集
- [ ] `security_opt=["no-new-privileges:true"]`
- [ ] `read_only=True` + 显式 tmpfs（noexec/nosuid/size）
- [ ] `network_disabled=True` 或独立 internal 网络 + 出口代理
- [ ] `mem_limit` / `nano_cpus` / `pids_limit`
- [ ] `user` 非 root；不挂载 docker.sock；不 `--privileged`
- [ ] 超时 + 强制删除；镜像固定 digest
- [ ] 敌意代码：`runtime="runsc"`（gVisor）或 Kata

## 边界与 Trade-off

- **默认配置 ≠ 沙箱**：默认 capabilities、可写根、bridge 网络都是给"可信应用"设计的。
- **共享内核天花板**：硬化挡配置错误与常见滥用，挡不住内核 0-day。多租户敌意代码 → 独立内核（[06-vm](../06-vm/README.md)）。
- **daemon 是单点**：root daemon 被打穿 = 宿主沦陷；rootless 或 Podman 消除该目标。
- **生态红利**：任意语言任意依赖、镜像缓存、CI 集成——这是运行时级沙箱给不了的。

## 何时升级到下一层

独立内核 → [06-vm](../06-vm/README.md)；多节点调度、warm pool、声明式生命周期 → [07-k8s](../07-k8s/README.md)。