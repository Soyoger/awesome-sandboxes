# Awesome Sandboxes

[English](README.md) | **简体中文**

代码沙箱方案精选指南 —— 从底层技术到完整平台，以及面向 AI 编码代理的便携、轻量、自包含沙箱：MicroVM、容器与隔离工具。

本文档提供对现代代码沙箱方案的全面精选清单与分析，旨在帮助开发者、架构师和工程负责人厘清安全代码执行这一复杂领域，从底层技术到完整平台。

**工程上手实践**：每个隔离级别配一份工程文档与可运行的 Python 脚本，见 [`practices/`](practices/README.md) —— 进程 → 运行时 → 操作系统原生 → 轻量容器 → Docker → 虚拟机 → Kubernetes。

## 目录

- [1. 为什么安全代码执行如今至关重要](#1-为什么安全代码执行如今至关重要)
  - [第一性原理](#第一性原理沙箱是什么) · [基本要素](#基本要素) · [核心原理](#核心原理) · [工程取舍与落地建议](#工程取舍与落地建议)
- [2. 沙箱技术](#2-沙箱技术) · [对比表](#沙箱技术特性矩阵)
  - [**MicroVM：**](#21-microvm-硬件级隔离) [Firecracker](#firecracker) · [libkrun](#libkrun)
  - [**应用内核：**](#22-应用内核) [gVisor](#gvisor) · [nsjail](#nsjail)
  - [**语言运行时：**](#23-语言运行时) [WebAssembly](#webassembly-wasm) · [V8 Isolates](#v8-isolates)
  - [**容器：**](#24-容器化) [Docker/OCI](#dockeroci-containers) · [Incus](#incus-system-containers)
  - [**操作系统原生进程沙箱：**](#25-操作系统原生进程沙箱) [bubblewrap](#bubblewrap) · [Seatbelt](#macos-seatbelt) · [Landlock](#landlock)
- [3. 特性矩阵](#3-特性矩阵) · [**按宿主操作系统：macOS、Linux、Windows**](#31-按宿主操作系统对比)
- [4. 云端与 SaaS 平台](#4-云端与-saas-平台)：[e2b](#e2b) · [Daytona](#daytona) · [Vercel Sandbox](#vercel-sandbox) · [AWS AgentCore](#aws-bedrock-agentcore) · [Koyeb](#koyeb-sandboxes) · [Deno Sandbox](#deno-sandbox) · [Cloudflare Workers](#cloudflare-workers) · [Cloudflare Sandbox SDK](#cloudflare-sandbox-sdk) · [Fly.io](#flyio) · [Replit](#replit) · [WebContainers](#webcontainers) · [其他平台与 CDE](#other-platforms-and-cdes)
- [5. 自托管服务器平台](#5-自托管服务器平台)：[microsandbox](#microsandbox) · [Kata Containers](#kata-containers) · [llm-sandbox](#llm-sandbox) · [Kubernetes Agent Sandbox](#kubernetes-agent-sandbox)
- [6. AI 编码代理本地沙箱](#6-ai-编码代理本地沙箱) · [对比表](#65-本地沙箱对比表)
  - [**MicroVM 沙箱：**](#61-microvm-沙箱) [Docker Sandboxes](#docker-sandboxes) · [Apple Containerization](#apple-containerization) · [Brig](#brig) · [smolvm](#smolvm) · [CelestoAI/SmolVM](#celestoaismolvm) · [agent-vm](#agent-vm) · [drydock](#drydock) · [CubeSandbox](#cubesandbox) · [sand](#sand) · [HyperAgent](#hyperagent) · [strangeClaw](#strangeclaw) · [matchlock](#matchlock) · [bromure](#bromure)
  - [**容器沙箱：**](#62-容器沙箱) [NVIDIA OpenShell](#nvidia-openshell) · [agent-sandbox (thomaspeklak)](#agent-sandbox-thomaspeklak) · [yolobox](#yolobox) · [hort](#hort) · [agent-sandbox (mattolson)](#agent-sandbox-mattolson) · [agent-sandbox (marvincaspar)](#agent-sandbox-marvincaspar) · [sandboxed.sh](#sandboxedsh)
  - [**虚拟机沙箱：**](#63-虚拟机沙箱) [locki](#locki) · [machine](#machine) · [nilbox](#nilbox)
  - [**进程沙箱：**](#64-进程沙箱) [srt](#srt) · [nono](#nono) · [Amazing Sandbox](#amazing-sandbox) · [Microsoft MXC](#microsoft-mxc) · [ai-jail](#ai-jail) · [isol8](#isol8) ⚠️
- [7. 凭证注入代理](#7-凭证注入代理)：[iron-proxy](#iron-proxy) · [Agent Vault](#infisical-agent-vault)
- [8. Docker 与 MicroVM 对比](#8-docker-与-microvm-对比)
- [9. 选型决策框架](#9-选型决策框架)
  - [维度一 安全 vs 性能 vs 兼容性](#维度一-安全-vs-性能-vs-兼容性)
  - [维度二 无状态函数 vs 有状态工作负载](#维度二-无状态函数-vs-有状态工作负载)
  - [维度三 SaaS 便利 vs 自托管掌控](#维度三-saas-便利-vs-自托管掌控)
  - [维度四 AI 代理专用 vs 通用](#维度四-ai-代理专用-vs-通用)
- [10. 风险警示](#10-风险警示)
- [11. 参与贡献](#11-参与贡献)

## 1. 为什么安全代码执行如今至关重要

代码沙箱已经从一个小众安全工具演变为现代应用的必备基础设施。最初，沙箱主要被安全团队用来在不危及生产系统的前提下安全地分析可疑文件。这一点依然重要，但两大趋势让沙箱成为产品研发的刚需。

**AI 与 LLM 应用**：大语言模型如今生成的代码需要被安全地运行。AI 代理、数据分析工具和 UI 框架必须执行不可信的、动态生成的代码，这就要求安全的运行时环境。例如，[Hugging Face 使用 e2b 的沙箱](https://e2b.dev/blog/how-hugging-face-is-using-e2b-to-replicate-deepseek-r1)来支撑强化学习流水线，[Groq 使用 e2b 构建 Compound AI 系统](https://e2b.dev/blog/groqs-compound-ai-models-are-powered-by-e2b)，将 LLM 与实时代码执行结合起来。

**用户可编程平台**：许多 SaaS 应用、数据工具和开发者平台如今允许用户通过插件、自定义脚本或数据转换提交自己的代码，这需要安全隔离来防止安全漏洞。[云端开发环境（CDE）](https://www.gitpod.io/cde)以及 GitHub Codespaces、Gitpod、Coder 等在线 IDE 也有同样的需求：必须把每个用户的环境与宿主基础设施及其他用户隔离开。

沙箱已经从单纯的安全工具变成一种赋能新能力的平台特性。重心从"防住攻击"转向"安全地开放强大功能"。这意味着沙箱不仅要安全，还必须快、可靠、易用。现代方案的评判标准是 SDK、执行速度和集成便捷性，因为沙箱已经是产品核心功能的一部分。

### 第一性原理：沙箱是什么

把问题剥到最底层。执行代码，本质是进程向内核索取资源：内存、文件、socket、其他进程。默认情况下，进程继承启动者的全部权限。它能读你的 SSH 密钥，原因只有一个：你能。权限是"环境自带"的，而不是"按需授予"的。这就是根源问题，任何操作系统上都存在。

沙箱把这个默认反过来。它是一个受控执行环境：代码在边界内自由计算，但每一次越过边界的触达，除非策略允许，一律拒绝。一句话：**把"用户能做的它都能做"，变成"策略授予的它才能做"**。

本指南里的所有技术，都是对两个问题的不同回答：边界由谁强制？代码还能看到多少真实世界？

### 基本要素

从 5 MiB 的 Firecracker VM 到一份 Seatbelt 配置文件，任何沙箱都拆得出五个要素：

| 要素 | 回答的问题 | 本指南中的例子 |
| :---- | :---- | :---- |
| **强制边界** | 谁来拦住代码？ | 硬件虚拟化（[Firecracker](#firecracker)）、宿主内核（[Landlock](#landlock)、[Seatbelt](#macos-seatbelt)）、用户态内核（[gVisor](#gvisor)）、语言运行时（[WASM](#webassembly-wasm)、[V8 Isolates](#v8-isolates)） |
| **资源视图** | 代码能看到什么？ | Bind-mount 路径、虚拟设备、tmpfs `$HOME`、环境变量 |
| **策略** | 什么被允许？ | 默认拒绝规则、路径允许列表、域名允许列表、能力授予 |
| **受控通道** | 如何安全地与外界交互？ | [凭证注入代理](#7-凭证注入代理)、请求 broker、端口暴露 |
| **生命周期** | 如何创建与销毁？ | 启动时间、快照、临时 vs 持久状态 |

用这五个要素对比任意两个工具，营销话术就消失了。

### 核心原理

- **默认拒绝，最小权限。** WASM 模块在宿主传入 imports 之前是惰性的。好的沙箱从零权限起步做加法；差的沙箱从你的权限起步做减法。
- **边界强度取决于强制层的攻击面。** 容器共享的内核暴露数百个系统调用；MicroVM 只暴露少数虚拟设备；gVisor 在用户态拦截系统调用。可达入口越少，边界越强——硬件隔离赢在这一点，而不是"VM"这个词。
- **隔离是光谱，不是开关。** 同内核沙箱（命名空间、Landlock、Seatbelt）都挡不住内核漏洞。只有独立客户内核能改变这笔账。
- **纵深防御。** Firecracker 用 jailer 包住 VMM；V8 在每个 isolate 里再套一层 Sandbox。假定任何单层都会失效。
- **可读即可外泄。** 代码能读到的东西，就能发往网络策略允许的任何地方。文件系统和网络必须一起管——两者都管，才叫沙箱。

### 工程取舍与落地建议

反复出现的取舍是一个三角：**隔离强度、速度与开销、兼容性**。优化两个，第三个买单。落地建议：

1. **先定威胁模型，再选技术。** 内部可信代码：容器或进程沙箱足够。敌意、多租户代码：为独立内核（MicroVM）付费。
2. **边界成本要匹配调用频率。** 逐命令的操作系统原生沙箱几乎零成本；每会话 MicroVM 付出启动时间和内存；每请求 isolate 付出兼容性。快启动 MicroVM 缩小了差距，但没有消除。
3. **配置比技术更重要。** 69% 的容器事件是配置错误而非漏洞利用（[第 8 节](#8-docker-与-microvm-对比)）。配置得当的容器，胜过部署马虎的 MicroVM。
4. **密钥留在边界之外。** 给代码占位令牌，代理只为允许的目的地注入真实凭证（[第 7 节](#7-凭证注入代理)）。沙箱被攻陷也泄不出可用的东西。
5. **生命周期匹配工作负载。** 一次性任务用临时沙箱；有状态代理用持久化加归档。为闲置状态付费是最常见的浪费。
6. **从轻开始，按证据升级。** 先用操作系统原生沙箱包住命令；等威胁模型——而不是潮流——要求时，再上 MicroVM。

## 2. 沙箱技术

不同的沙箱技术在三个关键因素之间做不同的取舍：**安全隔离**、**性能与启动速度**、**兼容性**（沙箱与真实机器的行为有多接近）。没有完美的方案，每种方案都有自己的妥协。

### 沙箱技术特性矩阵

下表对核心沙箱技术做对比概览，突出各自的关键特性与取舍：

| 技术 | 隔离级别 | 启动时间 | 资源开销 | 硬件要求 | 兼容性 | 主要用例 | 本指南中的使用者 |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| [**Firecracker** ↓](#firecracker) | 硬件级 | ~125ms | 低（每 VM 5MB） | KVM/硬件虚拟化 | 完整 Linux | Serverless、AI 代理、短生命周期工作负载 | [e2b](#e2b) · [Fly.io](#flyio) · [Vercel Sandbox](#vercel-sandbox) · [AWS AgentCore](#aws-bedrock-agentcore) · [Deno Sandbox](#deno-sandbox) · [Kata Containers](#kata-containers)（可选 VMM） |
| [**libkrun** ↓](#libkrun) | 硬件级 | ~容器级速度 | 低 | KVM/硬件虚拟化 | 完整 Linux | 嵌入式沙箱、自托管平台 | [microsandbox](#microsandbox) |
| [**gVisor** ↓](#gvisor) | 应用内核 | ~100ms | 中 | 任意 Linux 宿主 | 高（Linux API 子集） | 多租户容器、云服务 | [Kubernetes Agent Sandbox](#kubernetes-agent-sandbox)（作为运行时）；本指南之外：Google Cloud Run |
| [**nsjail** ↓](#nsjail) | 进程级 | ~50ms | 极低 | 任意 Linux 宿主 | 高（过滤系统调用） | 代码执行、长时运行进程 | [llm-sandbox](#llm-sandbox)；本指南之外：Windmill |
| [**Docker/OCI** ↓](#dockeroci-containers) | 命名空间级 | ~10-50ms | 极低 | 任意 Linux 宿主 | 完整 Linux | 开发、CI/CD、应用部署 | [Daytona](#daytona) · [llm-sandbox](#llm-sandbox) · [Amazing Sandbox](#amazing-sandbox) · [NVIDIA OpenShell](#nvidia-openshell) |
| [**Incus** ↓](#incus-system-containers) | 系统容器 / QEMU 虚拟机 | ~1-3s（容器）、~3-10s（VM） | 低（容器）、中（VM） | 任意 Linux 宿主（容器）或 KVM/QEMU（VM） | 完整 Linux（完整 init 系统，VM 模式独享内核） | AI 代理沙箱、开发环境、多租户隔离 | — |
| [**bubblewrap** ↓](#bubblewrap) | 进程级（命名空间） | ~进程启动速度 | 极低 | 支持非特权用户命名空间的 Linux | 高（宿主内核，任意 Linux 二进制） | 本地代理与工具沙箱、Flatpak 应用 | [srt](#srt) · [Amazing Sandbox](#amazing-sandbox) · [Microsoft MXC](#microsoft-mxc) · [llm-sandbox](#llm-sandbox)；本指南之外：Flatpak |
| [**Seatbelt** ↓](#macos-seatbelt) | 进程级（内核策略） | ~进程启动速度 | 极低 | macOS | 完整（原生 macOS 进程） | Mac 上的本地代理沙箱、浏览器渲染进程 | [srt](#srt) · [nono](#nono) · [Amazing Sandbox](#amazing-sandbox) · [Microsoft MXC](#microsoft-mxc)；本指南之外：Chrome、Codex CLI |
| [**Landlock** ↓](#landlock) | 进程级（LSM） | ~即时（进程自我限制） | 极低 | Linux 5.13+ | 完整（原生进程） | 主动限制自身访问的工具与代理 | [nono](#nono) |
| [**WebAssembly** ↓](#webassembly-wasm) | 运行时级 | ~10ms | 极低 | 任意平台 | 受限（WASM 模块） | 边缘计算、插件系统 | [WebContainers](#webcontainers) |
| [**V8 Isolates** ↓](#v8-isolates) | 运行时级 | ~1ms | 极低 | 任意平台 | 仅 JavaScript | 边缘函数、Serverless JavaScript | [Cloudflare Workers](#cloudflare-workers) |

**关键指标说明：**

- **隔离级别**：沙箱进程之间安全边界的强度
- **启动时间**：初始化沙箱并开始执行代码所需的时间
- **资源开销**：每个沙箱实例的内存与 CPU 开销
- **硬件要求**：对特定硬件或虚拟化特性的依赖
- **兼容性**：沙箱环境与完整操作系统的接近程度
- **主要用例**：各技术最擅长的典型场景
- **使用者**：本指南中基于该技术构建的平台档案

### 2.1 MicroVM 硬件级隔离

MicroVM 提供最强的安全隔离。它利用硬件虚拟化，让每个沙箱拥有自己的内核、内存空间和虚拟设备，在客户代码与宿主操作系统之间建立硬件强制的边界，避免了容器共享内核带来的漏洞。其关键创新是启动速度大幅提升，让虚拟机也能胜任短生命周期工作负载。

#### Firecracker

* **GitHub：** [firecracker-microvm/firecracker](https://github.com/firecracker-microvm/firecracker)
* **网站：** [firecracker-microvm.github.io](https://firecracker-microvm.github.io/)

[Firecracker](https://firecracker-microvm.github.io/) 由 Amazon Web Services（AWS）开发并开源，是一个基于 Linux KVM 创建和管理轻量级 MicroVM 的虚拟机监视器（VMM）。它的设计哲学是极简：刻意剔除所有非必要设备，如 USB 控制器、显卡和声卡，从而大幅缩小潜在攻击面，并把每个 MicroVM 的内存开销降到 5 MiB 以下。

* **机制：** Firecracker 以用户态进程运行在宿主机上，通过 RESTful API 控制。该 API 支持以编程方式配置 MicroVM，包括设置 vCPU 数量、内存大小、挂载网络接口或块设备。这种 API 驱动的方式对于云原生应用中沙箱生命周期的自动化至关重要。
* **性能：** Firecracker 的标志性特性是启动速度。它最快可在 125 毫秒内启动 MicroVM 并开始执行用户态代码，单台宿主机每秒最多可创建 150 个 MicroVM。这一性能弥合了传统虚拟机（往往 10 秒以上）的慢启动与容器快启动之间的鸿沟，适合 Serverless 函数这类高吞吐、按需的工作负载。AWS Lambda 和 AWS Fargate 正是依靠这一能力大规模提供隔离执行环境。
* **安全模型：** 为纵深防御，Firecracker 配有伴生的 "jailer" 进程。jailer 先用 Linux cgroups 和命名空间为 Firecracker VMM 进程本身建立安全环境，再放弃特权。即使虚拟化屏障被攻破，也能提供第二层围堵。
* **采用情况：** 该技术是众多重要平台的基础：
  - [**e2b** ↓](#e2b) —— 借助 Firecracker 为 AI 代理提供安全、快速启动的沙箱
  - [**Fly.io** ↓](#flyio) —— 使用 Firecracker MicroVM 支撑现代应用托管
  - [**Vercel Sandbox** ↓](#vercel-sandbox) —— 在 Vercel 各区域基础设施的 Firecracker MicroVM 中运行不可信/AI 生成的代码
  - [**AWS Bedrock AgentCore** ↓](#aws-bedrock-agentcore) —— 为每个代理会话的 Code Interpreter 与 Runtime 工具配置专属 Firecracker MicroVM
  - **AWS Lambda** —— Amazon 的 Serverless 计算服务运行在 Firecracker 之上
  - **AWS Fargate** —— Amazon 的容器托管服务使用 Firecracker 实现隔离

#### libkrun

* **GitHub：** [containers/libkrun](https://github.com/containers/libkrun)
* **网站：** [github.com/containers/libkrun/wiki](https://github.com/containers/libkrun/wiki)

与 Firecracker 类似，libkrun 是一个库形态的虚拟化方案，用于以极低开销创建基于 KVM 的轻量级虚拟机。它是 [**microsandbox**](#microsandbox) 的核心技术。把虚拟化做成库，应用就能直接嵌入高安全性沙箱，获得拥有独立内核和内存空间的真正硬件级隔离，同时保持与容器相当的启动速度。

* **采用情况：** 该技术主要被以下项目使用：
  - [**microsandbox** ↓](#microsandbox) —— 以 libkrun 作为自托管沙箱的核心虚拟化技术
  - **Podman** —— Red Hat 的无根容器引擎可用 libkrun 获得 VM 级隔离，同时保持容器兼容性
  - **crun** —— 可使用 libkrun 增强安全性的 OCI 运行时

Firecracker 和 libkrun 这类 MicroVM 技术的出现，让"虚拟机安全但慢、容器快但不安全"的旧二分法基本过时。它们提供了颇具吸引力的"两全其美"方案，已成为高安全性、短生命周期代码执行的新标准。

### 2.2 应用内核

这一路线提供介于 MicroVM 与标准容器之间的中间级隔离。它不运行完整的客户内核，而是让用户态的"应用内核"拦截沙箱进程发出的所有系统调用，由它自己完成这些请求，只向真正的宿主内核发出少量经过严格审查的系统调用。

#### gVisor

* **GitHub：** [google/gvisor](https://github.com/google/gvisor)
* **网站：** [gvisor.dev](https://gvisor.dev/)

[gVisor](https://gvisor.dev/) 由 Google 开发并大规模使用，是用内存安全语言 Go 编写的开源应用内核。

* **机制：** 当 gVisor 沙箱内的应用尝试打开文件或发送网络包时，它发出标准 Linux 系统调用。gVisor 在调用到达宿主内核之前将其拦截，由自己的用户态内核按照其实现的 Linux API 处理请求。这一架构大幅缩小了宿主内核的攻击面：沙箱应用无法再直接利用宿主系统调用接口的漏洞。
* **优势：** gVisor 提供明显强于标准容器的隔离，且一大优点是不需要硬件虚拟化支持，可运行在任意 Linux 宿主上，无论裸机还是虚拟机。它在生产环境中保护着 Google Cloud Run、App Engine、Cloud Functions 等服务，还支持对运行中容器做检查点与恢复等高级特性。
* **劣势：** 拦截层相比直接运行在宿主内核上会带来性能开销。此外，由于 gVisor 重新实现了 Linux API，如果应用使用了 gVisor 尚未支持的冷门或新引入的系统调用，可能出现兼容性问题。
* **采用情况：** 该技术被以下平台使用：
  - **Google Cloud Run** —— Google 的 Serverless 容器平台用 gVisor 实现隔离
  - **Google App Engine** —— Google 的 PaaS 用 gVisor 保障安全
  - **Google Cloud Functions** —— Google 的 Serverless 函数使用 gVisor
  - **Kata Containers** —— 可选用 gVisor 作为运行时
  - 各类 **Kubernetes** 集群用于增强容器安全

#### nsjail

* **GitHub：** [google/nsjail](https://github.com/google/nsjail)
* **网站：** [github.com/google/nsjail](https://github.com/google/nsjail)

[nsjail](https://github.com/google/nsjail) 是一个进程隔离工具，利用 Linux 命名空间和 seccomp-bpf 过滤器创建安全的沙箱环境。它最初由 Google 开发并用于生产环境，在需要强隔离时提供了完整虚拟化之外的轻量选择。

* **机制：** nsjail 组合多种 Linux 安全特性来创建隔离环境：命名空间（PID、mount、network、user）、seccomp-bpf 系统调用过滤，以及通过 cgroups 施加的资源限制。与 gVisor 重新实现系统调用的思路不同，nsjail 依靠内核级过滤和命名空间隔离来限制沙箱进程的访问范围。
* **优势：** 相比虚拟机或应用内核极其轻量，开销极小。对系统资源、文件访问和网络能力提供细粒度控制。非常适合需要在特定资源约束下运行潜在不可信代码的场景。[Windmill](https://windmill.dev) 等平台已在生产中成功用它沙箱化 Python 和 Go 执行。不过 Windmill 的 JavaScript/TypeScript [改用 Deno，并称其比 nsjail 轻量得多](https://denoland.medium.com/how-immutable-scripts-in-deno-allow-windmill-dev-yc-s22-to-build-production-grade-ops-791c2a5786b6#:~:text=For%20Windmill%E2%80%99s%20scripts%20in%20other%20languages%2C%20the%20sandboxing%20goes%20through%20NSJail%2C%20which%20has%20a%20big%20performance%20overhead%20and%20is%20complex%20to%20use%20and%20configure.%20Deno%2C%20due%20to%20its%20secure%20by%20default%20nature%2C%20has%20an%20edge%20in%20performance%20for%20multi%2Dtenant%20environments.)。
* **用例：** 对需要计算隔离但又不想承担完整虚拟化开销的长时运行进程尤其有效。根据社区讨论，它适合 WebSocket 数据处理和轻量计算任务这类容器级隔离可能不够、虚拟机开销又不划算的场景。
* **配置：** 支持丰富的运行时限制选项，包括 CPU 上限、内存约束、文件系统访问控制和网络隔离策略。可通过 Rust 等语言集成到工作进程中实现编程控制。
* **采用情况：** 该技术被以下方使用：
  - **Windmill** —— 用 nsjail 沙箱化 Python 与 Golang 执行
  - **Google** —— 内部多种沙箱需求使用 nsjail
  - **安全研究** —— 广泛用于恶意软件分析和安全研究
  - **CTF 平台** —— 编程竞赛与安全挑战平台使用

### 2.3 语言运行时

这是最轻量的沙箱形式，隔离由语言运行时本身而非操作系统或硬件来实施。它启动最快、资源开销最低，但兼容性也最受限制。

#### WebAssembly (WASM)

* **GitHub：** [WebAssembly/spec](https://github.com/WebAssembly/spec)
* **网站：** [webassembly.org](https://webassembly.org/)

[WebAssembly](https://webassembly.org/) 是一种二进制指令格式，作为基于栈的虚拟机的可移植编译目标。其[安全模型](https://webassembly.org/docs/security/)建立在两条基本原则之上：

* **内存安全：** WASM 代码在与宿主进程内存完全隔离的线性内存空间中执行。每次内存访问都由运行时自动做边界检查，防止缓冲区溢出波及宿主或其他 WASM 模块。调用栈也由运行时管理，WASM 代码无法访问，从而化解了传统的栈溢出攻击。
* **基于能力的安全：** WASM 模块默认是惰性的，本身没有任何访问文件系统、网络或其他外部资源的能力。要执行任何 I/O，宿主环境必须在实例化时显式传入函数（即 "imports"）来授予这些能力。这种"默认拒绝"的姿态确保模块只能做被明确允许的事情。
* **采用情况：** 该技术被众多平台使用：
  - [**WebContainers** ↓](#webcontainers) —— 用 WASM 实现浏览器内的 Node.js 运行时
  - **Shopify Scripts** —— 用 WASM 安全执行自定义脚本
  - **Fastly Compute@Edge** —— 用 WASM 做边缘计算
  - **Wasmtime** —— 服务端 WASM 运行时
  - **Docker+WASM** —— Docker Desktop 已支持 WASM 容器
  - **Kubernetes** —— 通过多种运行时支持 WASM 工作负载

#### V8 Isolates

* **GitHub：** [v8/v8](https://github.com/v8/v8)
* **网站：** [v8.dev](https://v8.dev/)

V8 Isolates 是 Google V8 JavaScript 引擎的核心特性。一个 Isolate 代表 V8 引擎的一个完全独立实例，拥有自己的内存堆、垃圾回收器和执行状态。

* **机制：** 当多个脚本在同一进程内的不同 V8 Isolate 中运行时（例如浏览器的多个标签页），它们的对象、变量和代码完全分离，一个 Isolate 无法直接访问另一个的内存或状态。正是这项基础技术让 **Cloudflare Workers** 和 [**Deno Deploy**](https://deno.com/blog/anatomy-isolate-cloud) 这样的平台能以极低开销在同一台物理服务器上安全运行来自数千个不同客户的代码。
* **语言局限：** V8 Isolates 擅长 JavaScript 执行，但并不适合 Python 工作负载。V8 引擎专为 JavaScript 的执行模型、内存管理和运行时特性设计优化。Python 应用需要不同的运行时环境，无法受益于 V8 的隔离技术。Python 沙箱更适合 nsjail、gVisor 或 MicroVM 等替代方案。
* **V8 Sandbox：** 注意区分 V8 Isolates 与更新的 [V8 Sandbox](https://chromium.googlesource.com/v8/v8.git/+/refs/heads/main/src/sandbox/README.md)。V8 Sandbox 是在 Isolate *内部*运作的进一步纵深防御措施：它预留一大片虚拟地址空间，确保所有 V8 堆指针都被限制在该空间内，旨在缓解 *V8 引擎自身*潜在漏洞的影响，防止漏洞利用在沙箱区域之外获得任意内存读写能力。这展示了即便在运行时内部也采用多层安全防御的思路。
* **采用情况：** 该技术支撑着主要边缘计算平台：
  - [**Cloudflare Workers** ↓](#cloudflare-workers) —— 用 V8 Isolates 做边缘计算
  - **Deno Deploy** —— 用 V8 Isolates 跑 Serverless JavaScript
  - **Shopify Scripts** —— 用 V8 Isolates 安全执行脚本
  - **Chrome 浏览器** —— 用 V8 Isolates 做标签页隔离
  - **Node.js Worker Threads** —— 用 V8 Isolates 做线程隔离
  - **Vercel Edge Runtime** —— 用 V8 Isolates 跑边缘函数

### 2.4 容器化

容器化是应用隔离最广泛采用的路线，利用 Linux 命名空间和控制组（cgroups）创建共享宿主内核的隔离环境。虽然安全边界不是最强，但容器在兼容性、性能和运维简便性之间取得了出色平衡。

#### Docker/OCI Containers

* **GitHub：** [docker/docker](https://github.com/docker/docker)、[opencontainers](https://github.com/opencontainers)
* **网站：** [docker.com](https://www.docker.com/)、[opencontainers.org](https://opencontainers.org/)

[Docker](https://www.docker.com/) 及更广泛的 [Open Container Initiative（OCI）](https://opencontainers.org/)生态是容器化的事实标准。容器把应用及其依赖打包，同时通过内核特性提供进程级隔离。

* **机制：** 容器利用多种 Linux 内核特性实现隔离：命名空间（PID、mount、network、user、UTS、IPC）分离进程树、文件系统和网络栈；cgroups 限制并监控资源使用（CPU、内存、I/O）；AppArmor 或 SELinux 等安全模块提供额外访问控制。与虚拟机不同，容器共享宿主内核，因此轻量但安全性可能较弱。
* **优势：** 极快的启动速度（10-50ms）、极小的资源开销、庞大的工具与镜像生态、对现有应用的出色兼容性，以及 Kubernetes 这样成熟的编排平台。共享内核模型带来高效的资源利用，使容器成为微服务架构的理想选择。
* **安全考量：** 共享内核带来潜在攻击面，容器逃逸漏洞即是明证。但多数安全事件（行业报告称 69%）源于配置错误而非内核漏洞利用。正确配置、避免特权容器、使用最小基础镜像能显著降低风险。正如安全社区的讨论所言，"Linux 内核的攻击面太大，无法作为硬安全边界来信任"——这正是运行恶意代码的平台偏爱 MicroVM 或专用运行时的原因。
* **无根与有根运行时：** 容器安全性因实现差异而大不相同：
  - **Podman** —— 天生无根、无守护进程、更好的用户命名空间支持，fork/exec 模型提供更强隔离
  - **Docker** —— 默认守护进程以 root 运行，形成特权攻击面；访问 Docker socket 等同于 root 权限
  - **面对恶意代码：** Podman 这类无根运行时的安全性显著优于基于守护进程的 Docker 部署
* **用例：** 适合可信应用部署、开发环境、CI/CD 流水线和微服务架构。不太适合运行来自外部的不可信代码，或需要最强安全隔离的场景。
* **增强安全选项：** gVisor 等技术为容器提供额外安全层，Kata Containers 则提供兼具容器兼容性的 VM 级隔离。
* **采用情况：** 该技术在业界无处不在：
  - [**Daytona** ↓](#daytona) —— 用容器构建开发环境
  - [**Replit** ↓](#replit) —— 用容器构建编码环境
  - [**Gitpod** ↓](#other-platforms-and-cdes) —— 用容器构建开发工作区
  - [**Coder** ↓](#other-platforms-and-cdes) —— 用容器构建开发环境
  - **Kubernetes** —— 现代容器编排的基石
  - **Docker Hub** —— 最大的容器镜像仓库，下载量以十亿计

#### Incus System Containers

* **GitHub：** [lxc/incus](https://github.com/lxc/incus)
* **网站：** [linuxcontainers.org/incus](https://linuxcontainers.org/incus/)

[Incus](https://linuxcontainers.org/incus/) 是一个系统容器与虚拟机管理器，是 Canonical LXD 的社区分支，由许多 LXD 原班人马维护。与隔离单个进程的 Docker 应用容器不同，Incus 系统容器运行带完整 init 系统的完整操作系统，行为像轻量级虚拟机，同时共享宿主内核。

* **机制：** Incus 有两种截然不同的模式。系统容器把 Linux 内核原语（命名空间、cgroups、AppArmor/SELinux）施加到整个操作系统而非单个进程上。每个容器运行自己的 init 系统（如 systemd），可以管理服务、在内部运行 Docker（Docker-in-Container），行为如同一台完整机器。完整的 QEMU/KVM 虚拟机则提供带独立客户内核的硬件级隔离，可与 Firecracker 或 libkrun 相当，但拥有 Incus 管理层的运维便利。容器默认以非特权运行，自动 UID/GID 映射防止提权到宿主。
* **优势：** 系统容器提供比应用容器更强的隔离，因为它呈现的是完整的操作系统边界而不只是进程级命名空间。完整 init 系统支持在单个隔离容器内运行复杂的多服务工作负载，包括 Docker 守护进程、SSH 服务器和开发工具链。Incus 还提供基于镜像的工作流（每日发布发行版镜像）、多种存储后端、网络管理和设备直通（USB、GPU、网卡、磁盘）。
* **安全模型：** Incus 采用纵深防御：默认非特权容器防止容器内 root 映射为宿主 root；Seccomp 过滤器限制危险系统调用；AppArmor 配置约束容器访问；基于 cgroup 的资源限制防止拒绝服务。对需要最强隔离的工作负载，Incus 的 QEMU VM 模式提供带独立内核的硬件强制边界，达到 MicroVM 级安全，同时保留统一的 CLI 和管理 API。
* **用例：** 非常适合开发环境、AI 编码代理沙箱、需要完整操作系统能力的 CI/CD 流水线，以及每个租户都需要完整隔离操作系统环境的多租户隔离场景。
* **采用情况：** 该技术被以下方使用：
  - **Canonical** —— Incus 的前身 LXD 支撑着 Ubuntu 的容器基础设施
  - **企业环境** —— 用于多租户托管和开发环境

### 2.5 操作系统原生进程沙箱

最轻量的选择是不为代码构建新环境，而是用宿主操作系统自带的原语直接限制进程本身。没有镜像、没有客户内核、没有守护进程：沙箱进程看到的是真实的文件系统和工具链，只是被策略拿走了一部分权限。这正是本地编码代理在开发者机器上做逐命令沙箱所用的层，也是 [**Amazing Sandbox** ↓](#amazing-sandbox)、[**nono** ↓](#nono)、[**srt** ↓](#srt) 等封装工具构建的基础。代价是共享宿主内核：一个内核漏洞就能逃逸所有这些沙箱，所以不可信的多租户代码仍然应该放进 MicroVM。

#### bubblewrap

* **GitHub：** [containers/bubblewrap](https://github.com/containers/bubblewrap)

[bubblewrap](https://github.com/containers/bubblewrap)（`bwrap`）是 Flatpak 背后的非特权沙箱工具。它用 Linux 用户命名空间为单条命令构建一次性容器，不需要 root，也不需要容器运行时。

* **机制：** 总是创建一个新的 mount 命名空间，其根是空的 tmpfs；调用方只把进程应该看到的路径 bind-mount 进来，可只读或读写。User、PID、IPC、UTS 和 network 命名空间可选（`--unshare-net` 只留一个回环设备），还可传入 seccomp 过滤器拦截系统调用。
* **优势：** 启动和进程一样快，在支持非特权用户命名空间的发行版上不需要任何特权，且各发行版都有打包。它刻意不提供策略语言：它只是积木，挂载什么由外层工具决定。
* **局限：** 仅限 Linux，且一些加固发行版限制非特权用户命名空间。网络控制是全有或全无；按域名过滤需要沙箱外的代理。
* **采用情况：** 该技术被以下方使用：
  - **Flatpak** —— 沙箱化桌面应用
  - **Anthropic Sandbox Runtime（srt）** —— 其 Linux 后端，网络访问经由宿主侧代理路由
  - **Amazing Sandbox** —— 其三种后端之一
* **许可证：** LGPL-2.0-or-later；约 9.6k stars，活跃维护（2026 年发布 v0.13）。

#### macOS Seatbelt

* **文档：** `man sandbox-exec`；配置语言见社区整理的 [Apple Sandbox Guide](https://reverse.put.as/wp-content/uploads/2011/09/Apple-Sandbox-Guide-v1.0.pdf)

Seatbelt 是 App Store 应用运行其下的 macOS 内核沙箱。命令行工具通过 `sandbox-exec` 使用它：让进程在一个 SBPL 配置文件下运行。SBPL 是一种小型类 Scheme 语言，用允许/拒绝规则描述文件路径、网络端点、IPC 和进程操作。

* **机制：** 内核对进程树的每个受管操作按配置文件检查。典型的代理配置文件会拒绝项目目录和临时目录之外的写入，网络只允许连到 localhost 的代理端口。
* **优势：** 每台 Mac 内置，无依赖、无虚拟机、开销近乎为零，违规会被系统记录。
* **局限：** `sandbox-exec` 的 man 页多年来一直标注弃用，SBPL 也没有官方文档，尽管 Apple 自家服务和主流第三方工具仍依赖它。与任何同内核沙箱一样，它防不住内核漏洞。
* **采用情况：** 该技术被以下方使用：
  - **Chrome** —— macOS 上的渲染进程沙箱
  - **OpenAI Codex CLI** 与 **Anthropic srt** —— macOS 上编码代理的逐命令沙箱
  - **Amazing Sandbox** —— 其 macOS 后端

#### Landlock

* **文档：** [docs.kernel.org/userspace-api/landlock.html](https://docs.kernel.org/userspace-api/landlock.html)

Landlock 是 2021 年合入内核 5.13 的 Linux 安全模块，允许非特权进程限制自身及其所有子进程。与 bubblewrap 不同，它不构建新环境：进程保持对系统的正常视图，只是放弃不需要的权限。

* **机制：** 进程按路径层级创建允许的文件系统访问规则集（自内核 6.7 起还包括允许的 TCP 绑定与连接端口），并不可撤销地施加于自身；规则集之外的一切在进程树余生中都被拒绝。
* **优势：** 无需 root、无需命名空间、零设置成本，限制可叠加。天然适合想要沙箱化其所派生命令的工具，常与 seccomp 组合使用。
* **局限：** 覆盖范围随内核 ABI 版本增长，能限制什么取决于宿主内核；网络规则基于端口而非域名。

## 3. 特性矩阵

下表对主流代码沙箱方案做高层对比概览，便于快速评估其核心属性与定位。本地 AI 编码代理沙箱请见[第 6.5 节的专用对比表](#65-本地沙箱对比表)。

| 方案 | 核心技术 | 发布时间 | GitHub Stars | 许可证 | 可自托管 | 提供 SaaS | 文件系统访问 | 网络访问 | 适用工作负载 |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| [**e2b** ↓](#e2b) | Firecracker（MicroVM） | 2023 年 11 月 | 8.9k+ | Apache-2.0 | 是 | 是 | 持久 | 完整 | 短时与长时运行 |
| [**Daytona** ↓](#daytona) | 容器（OCI/Docker） | 2023 | 21k+（已冻结） | 专有（原 AGPL-3.0） | 否（2026 年 6 月起） | 是 | 持久、可归档 | 完整 | 长时运行与有状态 |
| [**microsandbox** ↓](#microsandbox) | libkrun（MicroVM） | 2025 年 5 月 | 3.3k+ | Apache-2.0 | 是（主要方式） | 否 | 持久与临时 | 完整 | 短时与长时运行 |
| [**WebContainers** ↓](#webcontainers) | 浏览器内 Node.js/Wasm | 2021 | N/A | 专有 | 否 | 是 | 临时 | 受浏览器限制 | 短时与中时运行 |
| [**Replit** ↓](#replit) | 容器/虚拟机 | 2016 | N/A | 专有 | 否 | 是 | 持久 | 完整 | 短时与长时运行 |
| [**Cloudflare Workers** ↓](#cloudflare-workers) | V8 Isolates | 2017 | N/A | 专有 | 否 | 是 | 临时 | 受边缘限制 | 短时运行 |
| [**Fly.io** ↓](#flyio) | MicroVM（Firecracker） | 2017 | N/A | 专有 | 否 | 是 | 持久 | 完整 | 短时与长时运行 |
| [**Kata Containers** ↓](#kata-containers) | MicroVM 容器 | 2017 | 5.2k+ | Apache-2.0 | 是 | 否 | 持久 | 完整 | 长时运行与有状态 |
| [**CodeSandbox** ↓](#other-platforms-and-cdes) | MicroVM 与浏览器 | 2017 | 13.4k+ | 专有 / 部分开源 | 否 | 是 | 持久 | 完整 | 短时与长时运行 |
| [**Gitpod** ↓](#other-platforms-and-cdes) | 容器 | 2020 | 12.9k+ | AGPL-3.0 | 是 | 是 | 持久 | 完整 | 长时运行与有状态 |
| [**Coder** ↓](#other-platforms-and-cdes) | 容器 / 虚拟机 | 2019 | 8.1k+ | AGPL-3.0 | 是 | 是 | 持久 | 完整 | 长时运行与有状态 |
| [**llm-sandbox** ↓](#llm-sandbox) | 容器（Docker/Podman/K8s） | 2024 年 7 月 | 1.1k+ | MIT | 是（主要方式） | 否 | 持久与临时 | 可配置 | 短时与长时运行 |
| [**Docker Sandboxes** ↓](#docker-sandboxes) | MicroVM（自研 VMM） | 2026 | N/A | 专有 | 是（唯一方式） | 否 | 临时（可配置挂载） | 可配置 + 密钥代理 | 短时运行（代理会话） |
| [**Vercel Sandbox** ↓](#vercel-sandbox) | Firecracker（MicroVM） | 2026 年 1 月（GA） | 174（SDK） | Apache-2.0（SDK）/ 专有（平台） | 否 | 是 | 临时 | 完整 | 短时运行 |
| [**AWS Bedrock AgentCore** ↓](#aws-bedrock-agentcore) | Firecracker（MicroVM） | 2025 年 10 月（GA） | N/A | 专有 | 否 | 是 | 临时（会话级） | 可配置（VPC/PrivateLink） | 短时与交互式会话 |
| [**Apple Containerization** ↓](#apple-containerization) | MicroVM（Virtualization.framework） | 2025 年 6 月 | 48.9k+ | Apache-2.0 | 是（唯一方式） | 否 | 持久 | 完整 | 开发、CI/CD |
| [**NVIDIA OpenShell** ↓](#nvidia-openshell) | Docker/Podman/MicroVM/K8s（策略层） | 2026 年 2 月 | 8.1k+ | Apache-2.0 | 是（唯一方式） | 否 | 策略限制 | 策略限制（出站允许/拒绝） | 长时运行代理集群 |
| [**Koyeb Sandboxes** ↓](#koyeb-sandboxes) | MicroVM（裸金属） | 2025 年 11 月（预览） | 2（SDK） | Apache-2.0（SDK）/ 专有（平台） | 否 | 是 | 持久（会话级） | 可配置 | 短时与长时运行 |
| [**Amazing Sandbox** ↓](#amazing-sandbox) | Docker / Seatbelt / Bubblewrap | 2025 年 12 月 | 165 | MIT | 是（唯一方式） | 否 | 可配置 | 可配置 | 短时运行（CLI 工具调用） |
| [**nono** ↓](#nono) | 操作系统原生（无容器/VM） | 2026 | 3.6k+ | Apache-2.0 | 是（唯一方式） | 否 | 按配置文件限定 | 代理中介、按端点 | 短时运行（逐工具调用） |
| [**Deno Sandbox** ↓](#deno-sandbox) | Firecracker（MicroVM） | 2026 年 2 月（beta） | 6（SDK） | MIT（SDK）/ 专有（平台） | 否 | 是 | 临时 | 可配置（允许列表 + 代理） | 短时运行 |
| [**Brig** ↓](#brig) | MicroVM（macOS 上 Hypervisor.framework 或 Virtualization.framework，Linux 上 urunc over KVM） | 2026 年 8 月（公开）、2026 年 9 月（v0.2.0） | 280+ | Apache-2.0 | 是（唯一方式） | 否 | 持久客户 home + 一个指定项目可读写 | `shared` / `isolated` / `offline` | 短时与长时运行（代理会话） |
| [**Kubernetes Agent Sandbox** ↓](#kubernetes-agent-sandbox) | gVisor / Kata Containers 的编排器（经 `RuntimeClass`） | 2025 年 11 月（v0.1.0）、2026 年 8 月（v1.0） | 4.7k+ | Apache-2.0 | 是（唯一方式） | 否（可运行于任意集群，含托管 Kubernetes） | 持久（每沙箱卷） | 完整（Kubernetes 网络，可选 Sandbox Router） | 长时运行与有状态 |
| [**srt** ↓](#srt) | 操作系统原生（macOS Seatbelt、Linux bubblewrap） | 2025 年 10 月 | 7.3k+ | Apache-2.0 | 是（唯一方式） | 否 | 写入按允许列表、读取按拒绝列表 | 默认拒绝，经宿主代理按域名允许 | 短时与长时运行（本地进程） |
| [**Cloudflare Sandbox SDK** ↓](#cloudflare-sandbox-sdk) | Durable Objects 持有的 Linux VM（Cloudflare Containers） | 2025 年 6 月（beta）、2026 年 10 月（SDK v1.0） | 1.1k+（SDK） | Apache-2.0（SDK）/ 专有（平台） | 否 | 是 | 每沙箱持久；R2 备份、S3 挂载 | 每沙箱开或关，出站由 Worker 决定 | 短时与长时运行 |
| [**Microsoft MXC** ↓](#microsoft-mxc) | 操作系统原生后端（ProcessContainer、Windows Sandbox、WSLC、bubblewrap、Seatbelt） | 2026 年 2 月（仓库）、2026 年 6 月（Build 预览） | 3.2k+ | MIT | 是（唯一方式） | 否 | 只读 / 读写 / 拒绝路径列表 | 经代理的出站控制；宿主级过滤取决于后端 | 短时与长时运行 |

### 3.1 按宿主操作系统对比

云服务（[e2b](#e2b) · [Vercel Sandbox](#vercel-sandbox) · [AWS AgentCore](#aws-bedrock-agentcore) · [Cloudflare Sandbox](#cloudflare-sandbox-sdk) 等）在任何操作系统上使用方式都一样：沙箱跑在服务商的 Linux 宿主上，你只需要它们的 SDK。下表关注的是**在你自己机器上本地运行**的方案，这才是宿主操作系统决定选项的地方。

✅ 原生支持 · ⚠️ 实验性，或仅可经 WSL2 · — 不可用

| 方案 | macOS | Linux | Windows | 隔离方式 |
| :---- | :---- | :---- | :---- | :---- |
| [**Docker Sandboxes** ↓](#docker-sandboxes) | ✅ | ✅ | ✅ | 每沙箱一个 MicroVM（Hypervisor.framework / KVM / Windows Hypervisor Platform） |
| [**microsandbox** ↓](#microsandbox) | ✅ Apple silicon | ✅ KVM | ✅ WHP | libkrun MicroVM |
| [**Microsoft MXC** ↓](#microsoft-mxc) | ✅ Seatbelt | ✅ bubblewrap、LXC | ✅ ProcessContainer；Windows Sandbox、MicroVM ⚠️ | 一套策略 SDK 覆盖各操作系统的原生后端 |
| [**NVIDIA OpenShell** ↓](#nvidia-openshell) | ✅ Apple silicon | ✅ | ⚠️ WSL2；原生经 MXC | 容器或 MicroVM 之上的策略层 |
| [**srt** ↓](#srt) | ✅ Seatbelt | ✅ bubblewrap | ⚠️ alpha | 操作系统原生进程沙箱 + 网络代理 |
| [**nono** ↓](#nono) | ✅ | ✅ | ⚠️ WSL2 | 操作系统原生，逐工具调用 |
| [**Brig** ↓](#brig) | ✅ Apple silicon | ✅ | — | 每代理会话一个 MicroVM |
| [**Apple Containerization** ↓](#apple-containerization) | ✅ macOS 26、Apple silicon | — | — | 每容器一个轻量 VM |
| [**Amazing Sandbox** ↓](#amazing-sandbox) | ✅ Docker 或 Seatbelt | ✅ Docker 或 bubblewrap | ✅ Docker | 封装操作系统自带的沙箱原语 |
| [**llm-sandbox** ↓](#llm-sandbox) | ✅ Docker / Podman | ✅ + bubblewrap、nsjail | ✅ Docker；⚠️ MXC、WSL2 | 可插拔后端的库 |
| [**Docker/OCI 容器** ↓](#dockeroci-containers) | ✅ 在 Docker Desktop 的 Linux VM 内 | ✅ | ✅ 在 Docker Desktop / WSL2 内 | 命名空间（Mac 和 Windows 上外加 VM） |
| [**libkrun** ↓](#libkrun) | ✅ ARM64 | ✅ | —（已宣布 WHP 支持） | MicroVM 库 |
| [**Seatbelt** ↓](#macos-seatbelt) | ✅ | — | — | 每进程内核策略 |
| [**Windows Sandbox**](https://learn.microsoft.com/en-us/windows/security/application-security/application-isolation/windows-sandbox/) | — | — | ✅ Pro / Enterprise / Education | 一次性桌面 VM，关闭即重置 |
| 仅限 Linux 的积木：[Firecracker](#firecracker)、[gVisor](#gvisor)、[nsjail](#nsjail)、[Kata](#kata-containers)、[Incus](#incus-system-containers)、[bubblewrap](#bubblewrap)、[Landlock](#landlock)、[Kubernetes Agent Sandbox](#kubernetes-agent-sandbox) | — | ✅ | ⚠️ WSL2 | — |

**快速推荐：**
- **macOS：** 用 [Docker Sandboxes](#docker-sandboxes) 或 [Brig](#brig) 把整个编码代理放进 MicroVM；用 [srt](#srt) 或 [nono](#nono) 做无虚拟机的轻量逐命令沙箱；日常开发想要每容器一个 VM 就用 [Apple Containerization](#apple-containerization)。
- **Windows：** MicroVM 选 [Docker Sandboxes](#docker-sandboxes) 或 [microsandbox](#microsandbox)；原生进程围堵选 [Microsoft MXC](#microsoft-mxc)（GitHub Copilot CLI 和 Windows 上的 OpenShell 走的正是这条路）；一次性桌面用 Windows Sandbox。所有仅限 Linux 的方案都跑在 WSL2 里，而 WSL2 本身就是个虚拟机。
- **Linux：** 本指南所有方案都可用；本地代理求快用 [srt](#srt) 或 bubblewrap，想要独立内核用 [Docker Sandboxes](#docker-sandboxes)、[Brig](#brig) 或 [microsandbox](#microsandbox)。

## 4. 云端与 SaaS 平台

运行在服务商基础设施上的托管沙箱服务。你通过 SDK 和 API 交互；底层主机的扩缩容、维护和安全都由服务商负责。

### e2b

* **概述：** e2b 是一个开源的安全云运行时，专为 AI 应用和自主代理的需求打造。它为开发者提供由 Firecracker MicroVM 驱动的沙箱化云环境，让 AI 生成的代码得以安全执行。平台高度专注于通过 SDK 提供流畅的开发者体验，定位是代理式工作流的后端基础设施。
* **基于：** [Firecracker](#firecracker) MicroVM
* **GitHub：** [e2b-dev/E2B](https://github.com/e2b-dev/E2B)
* **网站：** [e2b.dev](https://e2b.dev)
* **发布时间：** 其核心能力 "Custom Sandboxes" 于 2023 年 11 月 7 日发布。项目本身活跃更久，2025 年 4 月宣布与 Groq 的合作等重要进展，表明其已在生产系统中被采用。
* **GitHub Stars：** 项目获得了大量社区关注，约 8,900 stars。
* **许可证：** e2b 采用宽松的 **Apache-2.0 许可证**，允许广泛使用和修改，没有 AGPL 这类许可证的 copyleft 限制。
* **托管方式：**
  * **SaaS：** 是。主要产品是全托管云服务，分层定价（Hobby 和 Pro）。定价为月订阅费加按用量计费的 CPU 和内存成本，按运行秒数计量。
  * **自托管：** 是。e2b 提供自托管指南和 Terraform 脚本，可部署到你自己的云账号。目前支持 GCP，AWS 支持进行中。
* **能力：**
  * **文件系统访问：** 沙箱提供完整的文件系统 I/O 能力。Python 和 JavaScript SDK 支持以编程方式上传下载文件，便于向代理提供上下文或取回产物。环境是持久的，文件系统变更和已安装的包可在单个会话内的多次执行调用之间保留。
  * **网络访问：** 沙箱默认拥有完整、无限制的互联网访问。此外，沙箱内运行的任何服务（如 Web 服务器）都可通过 e2b 平台提供的唯一安全 URL 暴露到公网，便于托管生成的 Web 应用或从沙箱内提供 API。
  * **适用工作负载：** e2b 非常全能，同时适合**短时**与**长时运行**工作负载。快速启动（约 150-200ms）非常适合跑一段数据分析代码这类临时任务。Pro 计划支持长达 24 小时的会话，足以支撑复杂的有状态代理任务、开发环境，或需要持久状态的高强度强化学习训练循环。

### Daytona

* **概述：** Daytona 定位为兼顾安全 AI 代码执行与企业开发环境管理的综合平台，强调极快的沙箱启动（200ms 以内）、有状态持久化和强大的编程控制 SDK。它既想为 AI 代理提供安全、弹性的运行时，也想充当功能完整的云端开发环境（CDE）。**自 2026 年 6 月起，Daytona 不再可自托管：** 公司把生产代码库迁到了闭源仓库，理由是公开隔离/内核边界实现可能被 AI 辅助的攻击者当作漏洞利用的蓝图。完整理由见其官方公告 [Daytona is going closed source. Here's why.](https://www.daytona.io/dotfiles/updates/daytona-is-going-closed-source)。公开的 `daytonaio/daytona` 仓库仍在，仍是 AGPL-3.0 许可，但已冻结在最后一个开源版本（v0.190.0），不再有任何更新、修复或安全补丁。与其他 AI 沙箱方案的详细对比可见这篇 [Daytona vs microsandbox 分析](https://pixeljets.com/blog/ai-sandboxes-daytona-vs-microsandbox/)。
* **基于：** [Docker/OCI 容器](#dockeroci-containers)
* **GitHub：** [daytonaio/daytona](https://github.com/daytonaio/daytona)（已归档于 v0.190.0；不再维护）
* **网站：** [daytona.io](https://daytona.io)
* **发布时间：** 公司成立于 2023 年，开源版本在 2024 年年中赢得大量社区关注和融资。2026 年 6 月转为闭源。
* **GitHub Stars：** 冻结的开源仓库超过 21,000 stars，但活跃开发的产品已不再开源。
* **许可证：** **专有。** Daytona 的核心产品于 2026 年 6 月迁入闭源代码库。遗留的公开仓库仍是 **AGPL-3.0**，但只反映转闭源之前的产品状态，不再继续开发。
* **托管方式：**
  * **SaaS：** 是。Daytona 提供托管云平台，计算、内存和存储资源按用量付费。
  * **自托管：** 不再支持。自托管曾是 Daytona 的核心卖点，但转闭源之后已无法在自己的基础设施上部署当前版本的 Daytona。已有的自托管部署停留在最后一个公开版本，不会再有安全补丁。
* **能力：**
  * **文件系统访问：** Daytona 在沙箱内提供完整的持久文件系统。一个关键特性是可归档不活跃的沙箱，把整个文件系统状态迁到低成本对象存储，长期保存并可随时取回。SDK 含文件系统 API 支持编程式文件操作。
  * **网络访问：** 沙箱具备网络访问能力，可通过公开预览链接暴露特定端口上运行的服务。私有沙箱的链接由访问令牌保护，确保受控访问。
  * **适用工作负载：** Daytona 明确面向**长时运行、有状态**工作负载。自动停止不活跃沙箱、在可配置期限后归档等特性，都是为不常活跃的持久环境优化成本而设计。这使它非常适合完整的开发工作区，以及需要无限期保留状态的复杂多步骤代理任务。
* **底层技术：** Daytona 使用**基于容器的隔离**，兼容 OCI/Docker。平台支持任意 OCI/Docker 镜像创建沙箱，通过优化的容器编排（而非 MicroVM 技术）实现 90ms 以内的启动。

Daytona 的核心产品原本就是 AGPL-3.0——这种 copyleft 许可证要求通过网络提供的修改版本也以相同条款开源，这已经促使一些大企业转向商业许可。2026 年 6 月，Daytona 更进一步彻底闭源，理由是公开的沙箱实现等于把攻击者试图突破的内核边界蓝图拱手相送。相比之下，e2b 和 microsandbox 仍是 Apache-2.0 且可公开自托管。如果你在挑选要长期自托管的基础设施，值得考察项目的融资模式和动机，而不只是今天的许可证文件。

### Vercel Sandbox

* **概述：** Vercel Sandbox 是用于运行不可信或 AI 生成代码的托管、临时计算原语，构建在 Vercel 内部跨区域编排 Firecracker MicroVM 集群的平台 "Hive" 之上。它的定位是代理的执行层：克隆仓库、安装依赖、跑测试，主要面向已在 Vercel 上构建的团队。
* **基于：** [Firecracker](#firecracker) MicroVM
* **GitHub：** [vercel/sandbox](https://github.com/vercel/sandbox)（开源 CLI/SDK；托管执行平台本身专有）
* **网站：** [vercel.com/sandbox](https://vercel.com/sandbox)
* **发布时间：** 2025 年年中宣布；**2026 年 1 月 30 日**正式可用（GA）。
* **GitHub Stars：** SDK/CLI 仓库约 174 stars；与其他大厂云沙箱产品一样，star 数反映的是客户端库而非托管平台本身。
* **许可证：** SDK 为 **Apache-2.0**。托管 Sandbox 平台是按用量计费的 Vercel 专有服务。
* **托管方式：**
  * **SaaS：** 是。这是唯一的运行方式；Sandbox 只在 Vercel 的基础设施上执行。
  * **自托管：** 否。
* **能力：**
  * **文件系统访问：** 临时。每个沙箱都是完整的 Linux MicroVM，拥有自己的文件系统、进程空间、sudo 权限和包管理器，任务结束即销毁。
  * **网络访问：** 每沙箱完整出站访问。
  * **适用工作负载：** 设计上面向**短时运行**；只按活跃 CPU 计费，代码不执行时沙箱闲置不产生费用。这使它更适合一次性代理任务，而非长期有状态的开发会话。

### AWS Bedrock AgentCore

* **概述：** Amazon Bedrock AgentCore 是 AWS 用于大规模构建、部署和运维 AI 代理的托管平台，基本与框架和模型无关。其中两个内置工具与本指南直接相关：**Code Interpreter**，为代理提供跨多语言执行代码的安全沙箱；**Runtime**，现已支持带状态的交互式 shell 会话（环境变量、工作目录、运行中的进程），状态在会话生命周期内持续存在。
* **基于：** [Firecracker](#firecracker) MicroVM
* **网站：** [aws.amazon.com/bedrock/agentcore](https://aws.amazon.com/bedrock/agentcore/)
* **GitHub：** [aws/bedrock-agentcore-sdk-python](https://github.com/aws/bedrock-agentcore-sdk-python)（开源 SDK；托管服务本身专有）
* **发布时间：** **2025 年 7 月 16 日**预览；**2025 年 10 月 13 日**正式可用（GA）。
* **GitHub Stars：** Python SDK 约 750 stars；托管服务无公开 star 数。
* **许可证：** SDK 为 **Apache-2.0**。AgentCore 服务是按用量计费的 AWS 专有产品。
* **托管方式：**
  * **SaaS：** 是，且是唯一方式。AgentCore 是全托管 AWS 服务；2025 年 9 月的更新增加了 VPC 连接和 AWS PrivateLink，支持对沙箱的私有网络访问。
  * **自托管：** 否。
* **底层技术：** 每个 Code Interpreter 或 Browser 会话都遵循严格的一会话一 MicroVM 隔离模型，为每个会话配置专属 **Firecracker** MicroVM（与 AWS Lambda 底层同源），会话之间不保留任何执行状态、文件系统产物或内存内容。
* **能力：**
  * **文件系统访问：** 默认临时且会话级；会话销毁后一切不存。
  * **网络访问：** 可配置，包括满足企业网络需求的 VPC/PrivateLink 私有连接。
  * **适用工作负载：** 既适合快速的一次性代码执行（Code Interpreter），也适合较长的**交互式**代理会话（Runtime 的持久 shell），但状态不会超出单个会话的生命周期。

### Koyeb Sandboxes

* **概述：** Koyeb Sandboxes 是 Koyeb 的托管、完全隔离环境，用于运行 AI 代理代码、代码生成及其他动态工作负载。Koyeb 是一家创立于巴黎的 Serverless 与 GPU 云服务商（最近一轮公开融资约 860 万美元）；2026 年它同意并入 Mistral AI 的计算平台，其基础设施如今站在一家大型基础模型实验室背后，而不再是独立创业公司。
* **基于：** 裸金属服务器上的 MicroVM（专有技术栈）
* **GitHub：** [koyeb/koyeb-sandbox-sdk-js](https://github.com/koyeb/koyeb-sandbox-sdk-js)（开源 SDK；平台本身专有）
* **网站：** [koyeb.com](https://www.koyeb.com/)
* **发布时间：** **2025 年 11 月 19 日**公开预览。底层沙箱原语自 2025 年初起已被 Koyeb 客户使用。
* **GitHub Stars：** SDK 仓库 2 stars；与其他托管云沙箱平台一样，star 数反映的是客户端库而非服务本身。
* **许可证：** SDK 为 **Apache-2.0**。Sandboxes 平台是按用量计费的 Koyeb 专有服务。
* **托管方式：**
  * **SaaS：** 是，且是唯一方式。沙箱运行在 Koyeb 自己的基础设施上。
  * **自托管：** 否。
* **底层技术：** MicroVM 直接运行在裸金属服务器上，而非叠加在其他服务商的 VM 之上，冷启动低至 250ms，沙箱闲置时自动缩容到零。
* **能力：**
  * **文件系统访问：** 会话生命周期内持久；可通过 Python 或 JavaScript SDK 读写和管理文件。
  * **网络访问：** 可配置；可为短时和长时工作负载暴露端口。
  * **适用工作负载：** 覆盖快速的一次性代码执行和较长的后台进程。与 Vercel Sandbox、AWS Bedrock AgentCore 属同类，但跑在 Koyeb 自己的裸金属机群而非超大规模云商之上。

### Deno Sandbox

* **概述：** Deno Sandbox 是 Deno 用于在云端运行不可信或 AI 生成代码的托管服务，2026 年 2 月 3 日宣布 beta。每个沙箱都是运行在 Deno Deploy 自有基础设施中的专属 Firecracker MicroVM。它与 Vercel Sandbox、Koyeb Sandboxes、AWS Bedrock AgentCore 属同类：自建沙箱基础设施之外的托管选择，背后是大平台而非小型独立厂商。
* **基于：** [Firecracker](#firecracker) MicroVM
* **GitHub：** [denoland/sandbox-py](https://github.com/denoland/sandbox-py)（Python SDK；另提供 JavaScript/TypeScript SDK，平台本身专有）
* **网站：** [deno.com/deploy/sandbox](https://deno.com/deploy/sandbox)
* **发布时间：** **2026 年 2 月 3 日**宣布，目前为 beta。
* **GitHub Stars：** Python SDK 6 stars；与其他托管云沙箱平台一样，反映的是客户端库而非服务。
* **许可证：** SDK 为 **MIT**。Sandbox 平台本身是按用量计费的 Deno Deploy 专有服务。
* **托管方式：**
  * **SaaS：** 是，且是唯一方式，目前在美国和欧洲区域运行，亚洲在计划中。
  * **自托管：** 否。
* **底层技术：** 每个沙箱都是独立的 **Firecracker MicroVM**（与 AWS Lambda 同源技术），默认 2 vCPU、1.2 GiB 内存、10GB 磁盘（创建时可调）。启动时间不到一秒，示例中最快 93ms。
* **能力：**
  * **文件系统访问：** 临时，限于沙箱自身的磁盘配额。
  * **网络访问：** 通过 `allowNet` 允许列表配置；所有出站流量经由执行策略的代理路由，密钥只在网络层为获批目的地注入，不暴露给运行中的代码——同样是[第 7 节](#7-凭证注入代理)介绍的凭证注入代理模式，这里内建于平台本身。
  * **适用工作负载：** **短时运行**，按 CPU 小时和内存小时计费（$0.05/CPU 小时、$0.016/GiB 小时），更适合一次性代理任务而非持久的常驻开发环境。

### Cloudflare Workers

* **概述：** [Cloudflare Workers](https://workers.cloudflare.com) 代表边缘计算范式，代码运行在 Cloudflare 遍布全球的 275+ 数据中心。2017 年推出，使用 V8 Isolates 提供极快的冷启动和全球分发，非常适合需要贴近全球用户运行的 Serverless 函数。
* **基于：** [V8 Isolates](#v8-isolates)
* **GitHub：** N/A（专有）
* **网站：** [workers.cloudflare.com](https://workers.cloudflare.com)、[developers.cloudflare.com/workers](https://developers.cloudflare.com/workers)
* **技术：** **V8 Isolates** —— 使用与 Web 浏览器相同的隔离技术，提供轻量、安全、冷启动近乎为零的执行环境。
* **发布时间：** **2017** —— 作为 Cloudflare 向边缘计算服务扩张的一部分推出。
* **许可证：** **专有**平台，按用量计费。
* **托管方式：**
  * **SaaS：** 是。仅在 Cloudflare 全球边缘网络上运行的托管服务。
  * **自托管：** 否。其价值主张完全建立在 Cloudflare 的全球基础设施之上。
* **能力：**
  * **文件系统访问：** **临时** —— 无持久文件系统。状态可用 Workers KV（键值存储）或 Durable Objects 维护。
  * **网络访问：** **受边缘限制** —— 可发起 HTTP 请求，但在类浏览器的安全约束内运行，为 HTTP 请求/响应模式优化。
  * **适用工作负载：** 仅适合**短时运行**任务（执行时间 10ms-30s）。API 端点、边缘逻辑和请求转换的理想选择。
* **性能：** 0ms 冷启动、全球延迟低于 100ms 的卓越性能。宣称比传统 Serverless 平台便宜最多 10 倍。

### Cloudflare Sandbox SDK

* **概述：** [Cloudflare Workers](#cloudflare-workers) 在 V8 Isolate 中跑 JavaScript，而 Sandboxes 给每个用户、任务或会话一个完整的 Linux 环境。一个沙箱就是一个 Durable Object 加上它启动的 [Container](https://developers.cloudflare.com/containers/)；Cloudflare 将其描述为 Linux 虚拟机。前置的 Worker 决定谁分到哪个沙箱、沙箱能访问哪些主机、哪些凭证留在沙箱之外。
* **基于：** Durable Objects 背后的 Cloudflare Containers（Linux VM）；[Cloudflare Workers](#cloudflare-workers) 的姊妹产品
* **GitHub：** [cloudflare/sandbox-sdk](https://github.com/cloudflare/sandbox-sdk)
* **网站：** [developers.cloudflare.com/sandbox](https://developers.cloudflare.com/sandbox/)
* **发布时间：** SDK 于 2025 年 6 月随 Containers beta 首次发布；`@cloudflare/sandbox` 1.0 于 2026 年 10 月 8 日发布。
* **GitHub Stars：** SDK 约 1,170 stars；平台本身无公开 star 数。
* **许可证：** **Apache-2.0**（SDK）/ **专有**（平台）。
* **托管方式：**
  * **SaaS：** 是，且是唯一方式，运行在 Cloudflare 网络上。
  * **自托管：** 否。
* **能力：**
  * **文件系统访问：** 沙箱生命周期内持久。`Files` 支持文件流式进出；`S3Mount` 挂载 S3 兼容存储桶，由 Worker 为每个请求签名，密钥永不进入沙箱；`DirectoryBackup` 把目录保存到 R2，并可恢复到任意容器，包括运行更新镜像的容器。
  * **网络访问：** 互联网访问按容器启动逐次开关；其余一切可由 Worker 中介，与[第 7 节](#7-凭证注入代理)的凭证隔离思路相同。
  * **适用工作负载：** **短时与长时运行**皆可，按名字寻址（`env.SANDBOX.getByName("user-123")`），同一用户再次落到同一个沙箱。
* **独特价值：** 沙箱作为 Workers 编程模型内的原语：路由、认证、存储和每用户状态留在 Worker 与 Durable Object 中，不可信代码拿到的是不持有任何密钥的 Linux 机器。

### Fly.io

* **概述：** [Fly.io](https://fly.io) 是面向开发者的云平台，用硬件虚拟化容器（MicroVM）在 35 个全球区域运行应用。创立于 2017 年，弥合了传统 VPS 托管与现代 Serverless 平台之间的空隙，兼具虚拟机的灵活性与容器化部署的便利。
* **基于：** [Firecracker](#firecracker) MicroVM
* **GitHub：** N/A（专有）
* **网站：** [fly.io](https://fly.io)、[fly.io/docs](https://fly.io/docs)
* **技术：** **MicroVM（Firecracker）** —— 用 Firecracker MicroVM 提供硬件级隔离，同时保持快速启动（250ms 以内）。
* **发布时间：** **2017** —— 最初专注 CDN 服务，后演变为完整的应用托管平台。
* **许可证：** **专有**平台，透明的按用量定价。
* **托管方式：**
  * **SaaS：** 是。运行在 Fly.io 自有硬件基础设施上的全托管平台。
  * **自托管：** 否。平台围绕 Fly.io 特定的硬件和网络基础设施构建。
* **能力：**
  * **文件系统访问：** **持久** —— 应用可使用持久卷，在部署之间保留状态。
  * **网络访问：** **完整** —— 完整网络访问，自动全球负载均衡，实例间零配置私有网络。
  * **适用工作负载：** 同时支持**短时与长时运行**工作负载。可从处理单个请求扩展到数千实例的常驻应用。
* **独特价值：** 把 MicroVM 的隔离优势与开发者友好的部署体验结合。特别适合需要全球分发、但边缘计算平台能力不够的应用。

### Replit

* **概述：** [Replit](https://replit.com) 是强调协作、教育和快速原型的浏览器开发平台。创立于 2016 年，已成为学编程和快速搭原型最流行的平台之一。无需本地安装即可获得即时开发环境，支持数十种编程语言和框架。
* **基于：** 容器与虚拟机（专有技术栈）
* **GitHub：** [replit](https://github.com/replit)
* **网站：** [replit.com](https://replit.com)
* **技术：** Replit 使用**容器与虚拟机隔离**提供安全的独立开发环境。每个 "Repl"（开发环境）运行在自己的沙箱容器中，拥有完整的文件系统和网络能力。
* **发布时间：** **2016** —— 最初是简单的在线代码编辑器，后演变为综合开发平台。
* **许可证：** **专有**平台，含免费和付费层级。
* **托管方式：**
  * **SaaS：** 是。Replit 主要是云 SaaS 平台，按用量和功能分层定价。
  * **自托管：** 否。平台完全基于云端。
* **能力：**
  * **文件系统访问：** **持久** —— 每个 Repl 在会话之间保留文件系统状态，支持持续的项目开发。
  * **网络访问：** **完整** —— Repl 可发起外部网络请求，并可通过公开 URL 暴露 Web 服务。
  * **适用工作负载：** 适合**短时到长时运行**的开发任务，尤其是教学项目、协作编码和快速原型。平台擅长快速迭代和代码分享。
* **特色功能：** 实时协作、集成 AI 编码助手、一键部署和强社区功能，使其在教育和团队开发中格外受欢迎。

### WebContainers

* **概述：** [WebContainers](https://webcontainers.io) 代表了一种根本不同的代码沙箱思路：把服务端开发完全搬进浏览器。这项由 StackBlitz 开发的技术用 WebAssembly 创建浏览器内的 Node.js 运行时，无需任何远程基础设施即可运行包管理器、开发服务器和全栈框架。
* **基于：** [WebAssembly](#webassembly-wasm) 与浏览器自身的沙箱
* **GitHub：** N/A（专有）
* **网站：** [webcontainers.io](https://webcontainers.io)、[stackblitz.com](https://stackblitz.com)
* **技术：** 平台利用**浏览器内 Node.js/WebAssembly** 创建完全运行在浏览器安全沙箱内的隔离执行环境，消除对远程服务器的需求，同时提供真正的 Node.js 兼容性。
* **发布时间：** WebContainers 技术于 **2021** 年作为 StackBlitz 浏览器 IDE 平台的一部分首次推出。
* **许可证：** **专有**技术，提供可嵌入其他平台的企业许可选项。
* **托管方式：**
  * **SaaS：** 是。主要产品集成在 StackBlitz 的云 IDE 平台中，定制集成可购买企业许可。
  * **自托管：** 否。技术运行在浏览器中，但需要 StackBlitz 的专有运行时。
* **能力：**
  * **文件系统访问：** **临时** —— 提供仅在浏览器会话期间存在的虚拟文件系统。文件可通过浏览器存储机制持久化或导出。
  * **网络访问：** **受浏览器限制** —— 可发起受浏览器 CORS 策略和安全限制约束的 HTTP 请求。无法运行可从外部网络访问的传统服务器应用。
  * **适用工作负载：** 适合**短时到中时运行**的开发任务、原型、教程和教学环境。宣称包安装比本地开发快最多 10 倍，适合快速迭代工作流。
* **独特价值：** WebContainers 彻底消除服务器基础设施成本，同时提供即时、一次性的开发环境。对交互式教程、低代码平台，以及传统服务器沙箱在规模化时成本过高的 AI 开发环境尤其有价值。

### Other Platforms and CDEs

上述平台是专门的沙箱运行时，而更广义的云端开发环境（CDE）同样重度依赖沙箱技术才能运转，是很好的参照。

* **[CodeSandbox](https://codesandbox.io)：** 在线 IDE 领域的先驱，在浏览器中提供完整开发体验。它巧妙地使用两种不同的沙箱技术：轻量前端原型用**浏览器沙箱**，代码直接在浏览器中执行；更复杂的全栈开发用基于 MicroVM 的强大 **VM 沙箱**，提供带完整终端的后端环境。虽有[开源组件](https://github.com/codesandbox)，其核心平台是 SaaS 产品。
* **[Gitpod](https://gitpod.io) 与 [Coder](https://coder.com)：** 领先的开源 CDE，专注于从 Git 仓库上下文直接创建临时、可复现的开发环境。首要目标是通过 .gitpod.yml 或 devcontainer.json 这类配置文件标准化环境，解决"在我机器上能跑"的问题。
  * **沙箱方式：** 隔离通常基于**容器**（如 Docker），但架构相当精巧。[Gitpod 采用零信任模型](https://www.gitpod.io/docs/flex/introduction/zero-trust)，中央管理面加运行器把环境部署在客户自己的云基础设施内，确保源代码永不离开网络边界。[Coder 用 Terraform 作为置备引擎](https://coder.com/docs/admin/infrastructure/architecture)，灵活性极大。Coder 模板可以把工作区定义为 Docker 容器、Kubernetes pod，甚至云厂商上的完整虚拟机，管理员可按需选择隔离级别。两个项目的开源版都采用 AGPL-3.0 许可证，并提供商业许可的企业版。

## 5. 自托管服务器平台

部署在你自己服务器或集群上的沙箱基础设施：完全掌控数据、网络边界和成本，代价是自己运维。

### microsandbox

* **概述：** microsandbox 是一个自托管平台，专注于为不可信代码执行提供最高安全性。其核心价值主张是把 MicroVM 的硬件级隔离（由 libkrun 驱动）、容器级 200ms 以内的启动速度，以及自托管模式的完全掌控结合起来，力求不做妥协地解决安全-速度-掌控的三难取舍。
* **基于：** [libkrun](#libkrun) MicroVM
* **GitHub：** [microsandbox/microsandbox](https://github.com/microsandbox/microsandbox)（也曾以 [superradcompany/microsandbox](https://github.com/superradcompany/microsandbox) 收录）
* **网站：** [docs.microsandbox.dev](https://docs.microsandbox.dev)
* **发布时间：** 首个公开版本（v0.1.0）发布于 2025 年 5 月 20 日。
* **GitHub Stars：** 自发布以来累计约 3,300 stars。
* **许可证：** microsandbox 采用宽松的 **Apache-2.0 许可证**，企业可放心采用并集成到商业产品。
* **托管方式：**
  * **SaaS：** 否。平台明确且唯一地定位为**自托管**方案。这是其身份认同的核心，强调"你的基础设施"，给用户完全的掌控与数据隐私。
  * **自托管：** 是，这是唯一的部署模式。用户在自己的硬件或云实例上安装并运行 msb 服务端组件。
* **SDK 与代理集成：** 除服务器平台外，microsandbox 还是可嵌入的 libkrun MicroVM SDK，提供 Rust、Python、TypeScript、Go 绑定。启动时间低于 100ms，兼容 OCI，可直接拉取 Docker Hub/GHCR 镜像。内置 MCP 服务器，代理可以自己创建沙箱。
* **安全：** "无法泄露的密钥"——密钥永不进入 VM。写时复制（COW）rootfs。支持 Linux KVM 与 macOS Apple Silicon。
* **能力：**
  * **文件系统访问：** 平台同时支持持久与临时文件系统。使用基于项目的工作流（msr）时，沙箱内的文件变更和安装会自动持久化到宿主的 ./menv 本地目录，开发者可以停止再重启沙箱而不丢失工作。对一次性任务，也支持执行后不留痕迹的完全临时沙箱（msx）。
  * **网络访问：** microsandbox 核心服务器负责管理沙箱网络，提供出站控制。虽然主要文档片段中没有详细的网络配置指南，但 "Web Browsing Agent" 和 "Instant App Hosting" 等用例强烈暗示沙箱可配置受控网络访问来胜任这些角色。
  * **适用工作负载：** microsandbox 非常灵活，兼顾**短时、无状态**任务与**长时运行、有状态**工作负载。msx 命令面向快速临时执行，带持久状态的项目式 msr 命令则适合持续开发或必须保留上下文的复杂多步骤流程。

### Kata Containers

* **概述：** [Kata Containers](https://katacontainers.io) 是开源容器运行时，兼具容器的速度与虚拟机的安全。2017 年由 Open Infrastructure Foundation 推出，通过把每个容器跑在自己的轻量虚拟机里，为容器安全提供了独特路线。这种混合方式解决了传统容器运行时的根本安全隐患，同时保持容器生态兼容性。
* **基于：** 每 pod 一个轻量 VM，可选 QEMU、Cloud Hypervisor、[Firecracker](#firecracker) 或内置 Dragonball VMM；被 [Kubernetes Agent Sandbox](#kubernetes-agent-sandbox) 用作运行时
* **GitHub：** [kata-containers/kata-containers](https://github.com/kata-containers/kata-containers)
* **网站：** [katacontainers.io](https://katacontainers.io)
* **技术：** **MicroVM 容器** —— Kata Containers 为每个容器创建轻量虚拟机，提供硬件强制隔离，同时保持容器生态兼容。支持 QEMU、Cloud-Hypervisor、Firecracker 等多种 hypervisor。
* **发布时间：** **2017 年 12 月** —— 由 Intel Clear Containers 与 Hyper runV 项目合并而来。
* **许可证：** **Apache-2.0** —— 完全开源，许可宽松。
* **托管方式：**
  * **SaaS：** 否。Kata Containers 是云厂商和企业部署在自己环境中的基础设施软件。
  * **自托管：** 是。这是主要部署模式，集成进 Kubernetes 等容器编排平台。
* **能力：**
  * **文件系统访问：** **持久** —— 容器/VM 混合体内完整的文件系统能力，支持标准容器卷挂载与存储选项。
  * **网络访问：** **完整** —— 完整网络能力，容器标准网络模型与 Kubernetes 网络集成。
  * **适用工作负载：** 适合需要强安全隔离的**长时运行、有状态**工作负载。多租户环境、不可信代码执行，以及无法接受容器逃逸漏洞的合规密集型工作负载的理想选择。
* **独特价值：** Kata Containers 用"两者兼得"化解了"容器还是虚拟机"的两难。组织既获得容器的运维优势（快启动、高密度、可编排），又获得虚拟机的安全保证（硬件隔离、独立内核）。对运行不可信工作负载或有合规要求的生产环境尤其有价值。

### llm-sandbox

* **概述：** llm-sandbox 与本指南多数条目不同，它是一个*库*而非平台。没有控制面，也没有自己的守护进程：一次 `pip install`，就把你已经在运维的容器运行时变成 LLM 生成代码的沙箱。单个上下文管理的会话接收代码字符串，返回 stdout、stderr、退出码和生成的产物。同一套 API 可跑在 Docker、Podman 或 Kubernetes 上，笔记本上原型化的工作流可以原封不动地跑在集群上。
* **基于：** [Docker/OCI 容器](#dockeroci-containers)（也支持 Podman、Kubernetes）；本地 [bubblewrap](#bubblewrap) 与 [nsjail](#nsjail) 后端；Windows 上实验性的 [Microsoft MXC](#microsoft-mxc) 后端
* **GitHub：** [vndee/llm-sandbox](https://github.com/vndee/llm-sandbox)
* **网站：** [vndee.github.io/llm-sandbox](https://vndee.github.io/llm-sandbox/)
* **发布时间：** 首个公开版本（0.1.0）于 2024 年 7 月发布。
* **GitHub Stars：** 约 1,100。
* **许可证：** **MIT 许可证**，宽松直接，便于商业采用。
* **托管方式：**
  * **SaaS：** 否。没有托管产品。
  * **自托管：** 是，且是唯一方式。执行发生在用户已有的 Docker、Podman 或 Kubernetes 环境中。
* **能力：**
  * **文件系统访问：** 临时与持久皆可。会话默认临时；可选的池在多次运行间复用热容器。容器内写出的产物（包括 matplotlib 和 ggplot2 图表）会被提取并以结构化对象返回，不会随销毁而丢失。
  * **网络访问：** 按会话配置，从完整访问到完全隔离（`network_mode="none"`），还可配只读根文件系统、能力裁剪和 CPU/内存限制。
  * **适用工作负载：** 兼顾短时无状态执行与较长的有状态工作。交互式会话类型保留持久 IPython 内核，适合 notebook 式序列；容器池面向每个任务要多次执行代码的循环。
  * **语言：** Python、JavaScript、Java、C++、Go、R、Ruby，按语言自动安装依赖。
  * **安全模型：** 可配置策略可在执行前按模式筛查代码，但只是建议性的——由调用方检查并决定。强制层是容器运行时。注意这是**容器隔离而非 VM 隔离**；它继承所选后端的威胁模型，不做内核级保证。

### Kubernetes Agent Sandbox

* **概述：** Agent Sandbox 是 Kubernetes SIG Apps 项目，新增 `Sandbox` 自定义资源和控制器：单个有状态 pod，带稳定身份和持久存储，比 Deployment 或 StatefulSet 更贴合代理的工作区。它是编排器而非隔离层：pod 运行在集群提供的任意安全运行时之下，通常经 `RuntimeClass` 选择 gVisor 或 Kata Containers。对已经运行 Kubernetes 的团队，这是 e2b 式沙箱 API 的自托管答案。
* **基于：** [gVisor](#gvisor) 或 [Kata Containers](#kata-containers)，经 `RuntimeClass` 选择
* **GitHub：** [kubernetes-sigs/agent-sandbox](https://github.com/kubernetes-sigs/agent-sandbox)
* **网站：** [agent-sandbox.sigs.k8s.io](https://agent-sandbox.sigs.k8s.io)
* **发布时间：** 仓库创建于 2025 年 8 月；2025 年 11 月发布 v0.1.0；2026 年 8 月 28 日发布 v1.0.0，此后大约每周发布补丁版本。
* **GitHub Stars：** 约 4,750。
* **许可证：** **Apache-2.0**。
* **托管方式：**
  * **SaaS：** 否。
  * **自托管：** 是，且是唯一方式，可运行于任意 Kubernetes 1.25+ 集群，包括托管集群。
* **能力：**
  * **文件系统访问：** 每沙箱持久卷，重启后仍在，外加 pod spec 挂载的任何内容。
  * **网络访问：** 标准 Kubernetes 网络与网络策略；可选的 Sandbox Router（HTTP 反向代理）把 SDK 和客户端流量路由到沙箱 pod。
  * **适用工作负载：** **长时运行与有状态**：沙箱可暂停、恢复和定时删除。`SandboxTemplate`、`SandboxWarmPool`、`SandboxClaim` 扩展维护预热沙箱池，新代理会话无需等待 pod 启动。
  * **SDK：** Go（`sigs.k8s.io/agent-sandbox/clients/go/sandbox`）与 Python（`pip install k8s-agent-sandbox`）。
* **独特价值：** 厂商中立的上游 Kubernetes 代理沙箱 API。隔离强度取决于你插入的运行时，同一份清单今天配 gVisor、明天换 MicroVM 运行时都能用。

## 6. AI 编码代理本地沙箱

面向 AI 编码代理的便携、轻量、自包含沙箱——运行在开发者机器上的 MicroVM、容器与隔离工具。[microsandbox](#microsandbox) 既是可嵌入 SDK 又是自托管服务器平台，其档案见[第 5 节](#microsandbox)。

### 6.1 MicroVM 沙箱

#### Docker Sandboxes

* **概述：** Docker Sandboxes（CLI：`sbx`）把 Claude Code、Gemini CLI、GitHub Copilot CLI、Codex、OpenCode、Kiro 等 AI 编码代理跑在开发者自己机器上的一次性 MicroVM 里，代理可以装包、改配置、启动自己的嵌套 Docker 容器，而完全碰不到宿主。
* **基于：** Docker 自研 VMM，对接各操作系统的 hypervisor：Hypervisor.framework（macOS）、KVM（Linux）、Windows Hypervisor Platform
* **网站：** [docker.com/products/docker-sandboxes](https://www.docker.com/products/docker-sandboxes/)
* **GitHub：** [docker/sbx-releases](https://github.com/docker/sbx-releases)（仅二进制发布；CLI 本身闭源）
* **发布时间：** 2025 年持续开发并定期更新；2026 年初正式可用（GA）。
* **GitHub Stars：** N/A（专有；无公开源码仓库）。
* **许可证：** **专有**，个人使用免费。付费附加产品 **Docker AI Governance** 为团队沙箱增加组织级策略执行（网络规则、文件系统限制、MCP 治理）。
* **托管方式：**
  * **SaaS：** 否。Docker Sandboxes 是运行在开发者自己机器上的本地工具，不是托管服务。
  * **自托管：** 是，且是唯一方式，通过 `sbx`（用 `brew`、`winget` 或 `apt` 安装）。值得注意的是，即便运行完全本地、可离线的沙箱也必须登录 Docker 账号，这是发布时被批评最多的一点。
* **底层技术：** Docker 没有复用 Firecracker（仅限 Linux/KVM），也没有把它硬移植到其他平台，而是自研 VMM 直接对接各操作系统的原生 hypervisor：macOS 上的 Hypervisor.framework、Windows 上的 Windows Hypervisor Platform、Linux 上的 KVM，让同一套沙箱模型跨平台工作，而不是把 Linux 优先的工具硬凑上去。每个代理会话启动进自己的 MicroVM，拥有独立内核。
* **能力：**
  * **文件系统访问：** 默认只挂载项目工作区；额外挂载和初始化步骤通过 "Kits"（YAML 配置）定义，一些早期用户认为相比任意卷挂载有所限制。
  * **网络访问：** 按沙箱配置。密钥存在操作系统钥匙串中，仅当目标主机名匹配时由网络代理以认证头形式注入，代理进程本身永远不持有可用凭证。MCP Gateway 向沙箱暴露单一端点，OAuth 令牌留在宿主。
  * **适用工作负载：** 面向**短时、一次性**代理会话而非长期持久环境，每个编码任务一个沙箱，做完即销毁。
* **反响：** 评论者称赞跨平台原生 hypervisor 架构，但对纯本地工具强制账号登录批评尖锐，不少人指出无需登录的开源替代，包括 [**NVIDIA OpenShell** ↓](#nvidia-openshell) 和搭配代理 CLI 的 [**Incus** ↓](#incus-system-containers)。

#### Apple Containerization

* **概述：** 在 WWDC 2025 上发布，Apple 的 Containerization 框架（及其 `container` CLI）在 Apple Silicon Mac 上原生运行 OCI 兼容的 Linux 容器镜像。与大多数 Docker Desktop-on-Mac 采用的"一个共享 Linux VM 承载所有容器"不同，它通过 macOS 的 Virtualization 框架给每个容器一个**专属**的轻量定制 Linux VM。它是通用容器化工具而非 AI 代理专用产品，但正越来越多地被用作在 Mac 上运行编码代理的隔离底座（`sandboxy` 等社区项目直接构建其上）。
* **基于：** Apple Virtualization.framework，每容器一个 VM。本指南中没有其他项目直接构建于 Containerization 之上；[Brig](#brig) 和 [Docker Sandboxes](#docker-sandboxes) 直接使用 Apple 的 hypervisor 框架
* **GitHub：** [apple/container](https://github.com/apple/container)（面向用户的 CLI）；[apple/containerization](https://github.com/apple/containerization)（底层 Swift 框架）
* **网站：** [developer.apple.com](https://developer.apple.com/)（框架文档；macOS 26 "Tahoe" 的一部分）
* **发布时间：** **2025 年 6 月** WWDC 宣布；同年开源。
* **GitHub Stars：** `apple/container` 约 48,900 stars；`apple/containerization` 约 8,900 stars。
* **许可证：** **Apache-2.0**，Apple 的标准开源许可证。
* **托管方式：**
  * **SaaS：** 否。这是 macOS 本地开发工具，不是托管服务。
  * **自托管：** 是，且是唯一方式，仅限 Apple Silicon Mac。
* **能力：**
  * **文件系统访问：** 持久，每容器标准 OCI 卷语义。
  * **网络访问：** 完整，每容器独立网络命名空间。
  * **适用工作负载：** macOS 上的通用容器工作负载、开发环境和 CI/CD——任何认为每容器独立内核优于单个共享 Linux VM 的场景。

#### Brig

* **概述：** 编码代理会装包、跑命令、用凭证。在自动批准模式下，这些都在无人看管时发生，凭证泄露或命令跑偏正是这样产生的。Brig 把代理跑在拥有独立 Linux 内核的 MicroVM 里，糟糕的修改或命令只能波及你交给它的东西。用 `brig run claude ~/code/project` 即可开始。
* **基于：** macOS 上 Apple Hypervisor.framework 或 Virtualization.framework；Linux 上 urunc MicroVM over KVM
* **GitHub：** [brig-sh/brig](https://github.com/brig-sh/brig)（`brig` CLI 与 `brigd` 会话守护进程）、[brig-sh/hull](https://github.com/brig-sh/hull)（macOS 上的 MicroVM 运行时）、[brig-sh/hvi-vmm](https://github.com/brig-sh/hvi-vmm)（hull 在 `hvi` 后端驱动的 microVMM）。Linux 上 Brig 驱动 containerd 之上的 `nerdctl` 和 `urunc` shim，这三个项目不归它所有。
* **网站：** [brig.sh](https://brig.sh)
* **发布时间：** 仓库自 2026 年 8 月 12 日起公开。首个稳定版 v0.2.0 于 2026 年 9 月 15 日发布。hull 和 hvi-vmm 与 CLI 分别独立版本化。
* **GitHub Stars：** 截至 2026 年 11 月，brig-sh/brig 约 280 stars，19 位贡献者。
* **许可证：** 三个组件（含 VMM）均为 **Apache-2.0**。
* **托管方式：**
  * **SaaS：** 否。
  * **自托管：** 是，且是唯一方式，运行在开发者自己的机器上。
* **底层技术：** 两个平台都是 MicroVM，但路径不同。macOS 上，hull 通过 Hypervisor.framework（`hvi`，八个内置配置文件中六个的默认值）或 Virtualization.framework（`vz`）启动。Linux 上，`urunc` containerd shim 把同一个 OCI 镜像作为 MicroVM 而非进程在 KVM 上启动。
* **系统要求：** macOS 15 或更新的 Apple Silicon Mac；macOS 14 可用 `BRIG_HYPERVISOR=vz`，不支持 Intel Mac。Linux 支持 x86-64 或 arm64，需先安装 `nerdctl`、containerd 和 `urunc` shim：Brig 的安装器不会附带它们。
* **能力：**
  * **文件系统访问：** 持久的客户 home（宿主上 `~/brig/<agent>` 下的目录），加上运行命令中指定的那一个项目，以读写方式挂载到 `/work/<name>`。`--no-project` 则不挂载。客户机无法访问宿主的其他任何目录、你的钥匙串、SSH agent 或密钥管理器。两个挂载都是真实文件而非副本，代理可以修改它们，而它能读到的东西也就能通过网络发出去。
  * **网络访问：** 三种模式。默认 `shared` 完整出站；`isolated` 给沙箱独立网络；`offline` 完全断网。出站策略和 `--network isolated` 仅在 hull 的 `hvi` 后端强制执行；在其他后端上 Brig 会拒绝带策略的运行，而不是不强制地跑。凭证不继承：沙箱启动时没有任何凭证，代理在客户机内认证，除非刻意递送，宿主令牌永不出现在沙箱里。客户镜像经 cosign 签名；无法验证的镜像 Brig 会警告但仍启动，直到你设置 `BRIG_VERIFY=require`。
  * **适用工作负载：** 代理会话，长短皆可。会话有名字、可恢复。`brig run claude` 重新挂载该会话上次使用的项目，`brig run claude@refactor` 为同一代理开启第二个独立会话。停止或删除是显式操作而非自动，且都不会动客户 home 或项目。
  * **代理配置文件：** 二进制内置八个配置文件：Claude Code、Claude Desktop、Codex、Cursor、Gemini、Grok、opencode 和纯 Ubuntu 基础镜像。Claude Desktop 是图形界面，需要 macOS 和 `vz` 后端，不能在 Linux 上运行。其他任何代理以 OCI 镜像接入，可配或不配自定义配置文件。

#### smolvm

* **GitHub：** [smol-machines/smolvm](https://github.com/smol-machines/smolvm)

硬件隔离虚拟机。经 Hypervisor.framework/KVM/WHP 启动 <200ms。拉取 OCI 镜像，无需 Docker 守护进程。打包成单个 `.smolmachine` 文件。弹性内存、按需开启网络、SSH agent 转发（密钥永不触碰客户机）、GPU 加速、声明式 Smolfile（TOML）。默认 4 vCPU / 8 GiB 内存，空闲 vCPU 以近乎零成本休眠。

#### CelestoAI/SmolVM

* **GitHub：** [CelestoAI/SmolVM](https://github.com/CelestoAI/SmolVM)

经 Firecracker、QEMU 或 libkrun 为 AI 代理提供一次性虚拟机。启动约 500ms。宿主目录默认只读挂载（`--writable-mounts` 允许写入）。带 CDP/VNC 的浏览器沙箱。预装 Claude Code、Codex、Pi 并转发 git 凭证。快照、网络出站控制、支持 Windows 客户机。

#### agent-vm

* **GitHub：** [wirenboard/agent-vm](https://github.com/wirenboard/agent-vm)

每项目一个 libkrun MicroVM。启动约 2s。项目按宿主路径 bind-mount。OAuth 令牌永不进入 VM——TLS 拦截代理在出站请求时用真实 bearer 令牌替换占位符。每次启动可设 GitHub 仓库允许列表。Chrome DevTools MCP 带 CA 注入。仅限 Linux，需要 `/dev/kvm`。

#### drydock

* **GitHub：** [sricola/drydock](https://github.com/sricola/drydock)

Apple container 运行时（macOS 26+，Apple Silicon）。每任务一次性 VM——任务之间什么都不留。代理永远拿不到你的真实 API key（只有短时、限额封顶的令牌）。默认拒绝出站，包注册表走允许列表。只有 `git diff` 能离开沙箱；未经批准什么都到不了 origin。附带红队测试。

#### CubeSandbox

* **GitHub：** [tektite-io/CubeSandbox](https://github.com/tektite-io/CubeSandbox)

腾讯基于 RustVMM 构建的 KVM MicroVM。冷启动 <60ms，每实例开销 <5MB。兼容 E2B SDK，可直接替换。写时复制快照、克隆、毫秒级回滚。基于 eBPF 的网络隔离。Linux x86_64 + KVM。已在腾讯云生产验证。

#### sand

* **GitHub：** [banksean/sand](https://github.com/banksean/sand)

Apple container CLI（macOS 26+，Apple Silicon）。项目的 APFS 写时复制克隆。命令：`sand new -a claude`、`sand shell`、`sand git status`。原生 Apple 虚拟化，无 Docker 依赖。

#### HyperAgent

* **GitHub：** [hyperlight-dev/hyperagent](https://github.com/hyperlight-dev/hyperagent)

Hyperlight micro-VM 运行时（KVM/MSHV/WHP）。模型编写 JavaScript 处理器，在硬件隔离沙箱中运行——除非经插件显式授予，没有直接的文件系统、网络、shell 或进程访问。路径受限的 fs-read/fs-write 插件。按域名限定的 fetch 带 SSRF 检查。GitHub Copilot SDK 认证。

#### strangeClaw

* **GitHub：** [itsthestranger/strangeClaw](https://github.com/itsthestranger/strangeClaw)

运行在 Firecracker MicroVM 内的自托管自主代理。宿主侧请求代理检查策略、注入凭证、脱敏响应——代理只看到拒绝，从不持有真实 API key。两种模式：`yolo`（直连宿主）和 `fire`（VM 隔离）。

#### matchlock

* **GitHub：** [jingkaihe/matchlock](https://github.com/jingkaihe/matchlock)

经 Firecracker + Virtualization.framework 的临时 MicroVM。亚秒级启动，任意 OCI 镜像。MITM 代理在宿主侧注入密钥——代理永不见真实密钥。卷 overlay 挂载在清理时消失。提供 Go、Python、TypeScript SDK。

#### bromure

* **GitHub：** [rderaison/bromure](https://github.com/rderaison/bromure)

Renaud Deraison（Nessus 作者）的 macOS 应用。经 Virtualization.framework 的一次性 Linux VM，关闭窗口即销毁。专注于在同一沙箱内进行网页浏览和代理式编码。宿主侧 MITM 代理把假凭证换成真凭证——密钥永不进入 VM。供应链扫描、提示注入检测、多模型面板。支持 Claude Code、Codex。macOS 14+，Apple Silicon。

### 6.2 容器沙箱

#### NVIDIA OpenShell

* **概述：** OpenShell 是 NVIDIA 开源的自主 AI 代理沙箱运行时，通过声明式 YAML 策略在四个层面强制执行：文件系统（限制读写到允许路径，经 Landlock）、网络（阻断未授权出站连接，经 OPA 代理）、进程（阻断提权和危险系统调用，经 seccomp BPF）、推理（对代理自身模型调用的策略层）。后端无关，可运行在 Docker、Podman、MicroVM 或 Kubernetes 上；在 Kubernetes 上定义 `Sandbox` 自定义资源，由控制器调谐为被调度的 pod，构建于 Kubernetes SIG Agent Sandbox 项目之上。
* **基于：** [Docker/OCI 容器](#dockeroci-containers)、Podman、MicroVM 或 Kubernetes 之上的策略层；Windows 上经 [Microsoft MXC](#microsoft-mxc)
* **GitHub：** [NVIDIA/OpenShell](https://github.com/NVIDIA/OpenShell)
* **网站：** [docs.nvidia.com/openshell](https://docs.nvidia.com/openshell/)
* **发布时间：** **2026 年 2 月**首次发布。
* **GitHub Stars：** 约 8,100，首发仅数月，NVIDIA 的名号与渠道助力不小。
* **许可证：** **Apache-2.0**，完全开源。
* **托管方式：**
  * **SaaS：** 否。OpenShell 是你自己部署的基础设施软件。
  * **自托管：** 是，且是唯一方式，运行在你已有的 Docker、Podman、MicroVM 或 Kubernetes 基础设施上。Kubernetes Helm chart 明确标注为实验性，尚不可用于生产。
* **能力：**
  * **文件系统访问：** 策略限制，每沙箱允许/拒绝列表，而非全有或全无的挂载。
  * **网络访问：** 策略限制出站；未授权出站连接默认被阻断，而不是留给调用方去配置。网络与推理策略可热重载，无需重启。
  * **凭证：** 运行时以环境变量注入，永不落盘。
  * **适用工作负载：** 既为 Kubernetes 上的**长时运行代理集群**设计，也适用于单个本地沙箱，同一套策略模型在两种规模下同样适用。

#### agent-sandbox (thomaspeklak)

* **GitHub：** [thomaspeklak/agent-sandbox](https://github.com/thomaspeklak/agent-sandbox)

Rust CLI（`ags`），无根 Podman 容器。支持 Claude、Codex、Gemini、OpenCode、Pi 和交互式 shell。针对不可信仓库的加固锁定模式（无密钥、无 SSH agent、无宿主桥接）。剪贴板桥、OAuth 代理、浏览器 sidecar、经 Glimpse 的宿主 UI。TOML 配置，支持按仓库覆盖。

#### yolobox

* **GitHub：** [finbarr/yolobox](https://github.com/finbarr/yolobox)

Docker 沙箱。只把项目目录按真实路径挂载；home 目录留在宿主。代理在容器内拥有完整权限和 sudo。封装代理 CLI 以跳过权限确认。`.yolobox.toml` 配置额外包。标志：`--no-network`、`--readonly-project`、`fork`。防的是事故，不是容器逃逸漏洞利用。

#### hort

* **GitHub：** [johnsilverio/hort](https://github.com/johnsilverio/hort)

Rust 编写，无守护进程，无 Docker。每个 box 是一次性 git worktree + 进程内 OCI 容器（libcontainer）。单个静态二进制。可让多个代理并行作用于一个 worktree。只读挂载 dotfiles，环境熟悉但无法被篡改。出站允许列表。为 Claude Code、Aider、Gemini CLI 打造。

#### agent-sandbox (mattolson)

* **GitHub：** [mattolson/agent-sandbox](https://github.com/mattolson/agent-sandbox)

Docker + mitmproxy sidecar。仓库目录挂载为工作区，密钥留在宿主，由代理在请求时注入——代理永不见原始 API key。iptables 阻断一切直接出站；所有流量经代理路由，带主机名/方法/路径 ACL。支持 Claude Code、Codex、Gemini、OpenCode。CLI 或 devcontainer 模式。

#### agent-sandbox (marvincaspar)

* **GitHub：** [marvincaspar/agent-sandbox](https://github.com/marvincaspar/agent-sandbox)

Docker 加 `--cap-drop=ALL`、`--no-new-privileges`、非 root 用户。可选代理 sidecar（tinyproxy），基于允许列表的域名过滤。启用代理时默认拒绝出站。在 TypeScript/Node 基础之外支持 Go、PHP 8.4/8.5 运行时。Bind-mount 当前目录。

#### sandboxed.sh

* **GitHub：** [Th0rgal/sandboxed.sh](https://github.com/Th0rgal/sandboxed.sh)

自托管编排器，用 systemd-nspawn 容器做每任务隔离。多运行时：Claude Code、OpenCode、Codex、Gemini、Grok。Git 支撑的 Library 管理 skills/tools/rules/agents/MCPs。类 cron 定时自动化、带故障转移的模型路由。Web 仪表盘（Next.js）+ iOS 应用。

### 6.3 虚拟机沙箱

#### locki

* **GitHub：** [JanPokorny/locki](https://github.com/JanPokorny/locki)

Lima VM + Incus 容器，带过滤 git 操作的命令桥。代理只能写命名空间分支；stash 受限、hooks 重定向。Worktree 支撑的存储位于 `~/.local/share/locki/worktrees/`——修改即时出现在宿主。宿主 home 和 `.git` 对代理不可见。沙箱内支持容器、systemd 和 Kubernetes。捆绑 Mise。`locki ai`（交互）、`locki exec`（直接），自动避免端口冲突。

#### machine

* **GitHub：** [katspaugh/machine](https://github.com/katspaugh/machine)

每个 GitHub 项目一个隔离 Lima VM（macOS 13+）。预置 Docker、Node、Claude Code/Codex、GitHub CLI、签名 git。不挂载宿主文件系统——仓库在 VM 内全新克隆。SSH agent 转发：私钥留在宿主，VM 能用但永远读不到。每项目 VM，CPU/内存/磁盘可配。

#### nilbox

* **GitHub：** [rednakta/nilbox](https://github.com/rednakta/nilbox)

桌面应用，每项目运行一个完整 Linux VM（macOS Virtualization.framework，Linux/Windows QEMU）。零令牌架构：代理只看到假环境变量（`OPENAI_API_KEY=OPENAI_API_KEY`）；宿主代理为可信域名换上真令牌。Agent Firewall 支持人在回路的域名门控（Allow Once/Always/Deny）、DNS 黑名单、按服务商的消费上限。FUSE-over-VSOCK 文件映射。经 SQLCipher + 操作系统钥匙串的加密 KeyStore。

### 6.4 进程沙箱

#### srt

* **概述：** srt（Anthropic Sandbox Runtime）是 Anthropic 为 Claude Code 打造的沙箱——Claude Code 内置沙箱正是由它驱动——以独立 CLI 和 TypeScript/Node.js 库发布。它把任何进程（代理、本地 MCP 服务器或单条 shell 命令）包进宿主操作系统自己的沙箱，无容器无虚拟机，并对整个进程树强制文件系统与网络限制。
* **基于：** macOS 上 [Seatbelt](#macos-seatbelt)，Linux 上 [bubblewrap](#bubblewrap) + seccomp
* **GitHub：** [anthropics/sandbox-runtime](https://github.com/anthropics/sandbox-runtime)（也曾以 [anthropic-experimental/sandbox-runtime](https://github.com/anthropic-experimental/sandbox-runtime) 收录）
* **网站：** 文档见仓库；背景见 Anthropic 的文章 [Beyond Permission Prompts](https://www.anthropic.com/engineering/claude-code-sandboxing)。
* **发布时间：** 2025 年 10 月，beta 研究预览；此后频繁发布（2026 年 11 月为 v0.0.83）。
* **GitHub Stars：** 约 7,300。
* **许可证：** **Apache-2.0**。
* **托管方式：**
  * **SaaS：** 否。
  * **自托管：** 是，且是唯一方式：`npm install -g @anthropic-ai/sandbox-runtime`。macOS 用 `sandbox-exec` 加生成的 [Seatbelt](#macos-seatbelt) 配置文件，Linux 用 [bubblewrap](#bubblewrap) 加 `socat`，Windows 支持（专用本地账户 + Windows Filtering Platform 出站围栏）处于 alpha。
* **能力：**
  * **文件系统访问：** 除允许列表路径外，处处拒绝写入；读取默认允许，配拒绝区域（如 `~/.ssh`），被拒区域内的特定路径可重新放行。读写路径控制支持 glob 模式。
  * **网络访问：** 默认拒绝。Linux 上整个网络命名空间被移除，所有流量经宿主上的 HTTP 和 SOCKS5 代理，通过 Unix socket 到达；macOS 上配置文件只允许代理的 localhost 端口。代理执行按域名的允许与拒绝列表，外部决策进程可在运行时批准请求。Unix socket 访问单独控制。
  * **监控：** 实时违规监控。
  * **适用工作负载：** 任意时长的本地进程；策略可在命令运行中更新。
* **独特价值：** Claude Code 出厂的同款"文件系统和网络都要管，否则不叫沙箱"模型，任何代理或工具几行配置即可使用，无需维护 VM 镜像。

#### nono

* **概述：** nono 是 Sigstore 背后团队打造的本地操作系统原生 AI 编码代理沙箱。直接运行在开发者机器上，无守护进程、无容器、无虚拟机：用宿主内核自己的隔离原语包裹进程，而非虚拟化任何东西。它的标志性特性是不止于把代理进程沙箱一次。当代理委托真实工具（`git`、`gh`、`curl`、`kubectl`、MCP 服务器）时，nono 的 broker 会按该调用自己的策略、文件系统授权、网络规则和凭证重新沙箱化，被攻陷的 `git` 调用无法继承代理更宽的权限。
* **基于：** macOS 上 [Seatbelt](#macos-seatbelt)，Linux 上 [Landlock](#landlock)
* **GitHub：** [nolabs-ai/nono](https://github.com/nolabs-ai/nono)（项目从 `always-further` 迁至此组织，旧引用可能仍指向原处；也曾以 [lukehinds/nono](https://github.com/lukehinds/nono) 收录）
* **网站：** [nono.sh](https://nono.sh)
* **发布时间：** 当前组织下的 GitHub 历史始于 2026 年 1 月；迁移前项目存在于 `always-further` 命名空间下。
* **GitHub Stars：** 约 3,630。
* **许可证：** **Apache-2.0**。
* **托管方式：**
  * **SaaS：** 否。
  * **自托管：** 是，且是唯一方式。经 curl、Homebrew 或原生系统包（Debian、Fedora、Arch、RHEL、openSUSE、Nix）安装，支持 macOS、Linux 及经 WSL2 的 Windows。
* **能力：**
  * **文件系统访问：** 按配置文件限定；代理只获得策略授予路径的读写权限，别无其他。SSH 密钥、云凭证和磁盘其余部分默认不可见。
  * **网络访问：** 经代理中介，按凭证做 L7（方法 + 路径）过滤。密钥从不直接交给沙箱进程；broker 只在请求匹配允许端点时注入——与[第 7 节](#7-凭证注入代理)介绍的凭证注入代理模式相同，直接内建于 nono 而非独立工具。
  * **策略与状态：** 配置文件注册表，策略可组合（文件系统范围、网络允许列表、凭证注入、L7 过滤）。快照支持原子回滚。
  * **适用工作负载：** **短时、逐调用**的微型沙箱而非持久环境：每次工具调用生成新沙箱、用完即毁，留下密封的 Merkle 哈希加密审计轨迹。
* **独特价值：** 多数沙箱给整个代理会话画一个边界。nono 给代理调用的每个工具单独画边界，给代理的一次过宽授权不会自动延伸到它调用的一切。还内置面向 Claude Code、Codex、OpenCode 等流行代理的预签名配置文件注册表（Sigstore 认证）。

#### Amazing Sandbox

* **概述：** Amazing Sandbox（`asb`）是个小 CLI，把给定命令、包管理器或编码代理跑在你操作系统原生的沙箱原语里：默认 Docker，macOS 上 Seatbelt，Linux 上 Bubblewrap。目标狭窄而实用：阻止被攻陷的 npm 包或过度热情的 AI 代理读取整个磁盘或抹掉不该动的文件，且不要求你学习新平台。
* **基于：** [Docker/OCI 容器](#dockeroci-containers)、[Seatbelt](#macos-seatbelt) 或 [bubblewrap](#bubblewrap)，操作系统有什么用什么
* **GitHub：** [ashishb/amazing-sandbox](https://github.com/ashishb/amazing-sandbox)
* **网站：** [ashishb.net/programming/amazing-sandbox](https://ashishb.net/programming/amazing-sandbox/)
* **发布时间：** 首次提交于 2025 年 12 月。
* **GitHub Stars：** 165。
* **许可证：** **MIT**。
* **托管方式：**
  * **SaaS：** 否。
  * **自托管：** 是，且是唯一方式。单个 Go 二进制（`go install` 或下载 release），运行在开发者自己的机器上。
* **能力：**
  * **文件系统访问：** 默认对当前目录及显式引用的文件可读写；`-x` 去掉当前目录读权限，`-r` 使被引用目录只读。
  * **网络访问：** 默认完整；`-n` 断网运行，适合 linter 等没有正当理由联网的工具。
  * **适用工作负载：** 面向**短时、一次性调用**，包裹单条命令而非持久环境。它缓存 Claude Code、OpenAI Codex、Gemini CLI 的配置目录，代理无需每次重新认证，并开箱支持 Python、JS/TS、Go、Rust、Ruby、Haskell、Zig 工具链。

#### Microsoft MXC

* **概述：** MXC（Microsoft Execution Containers）是微软用于在声明策略下运行不可信代码（模型输出、插件、代理工具调用）的 SDK。它构建进调用方应用，把宿主操作系统提供的围堵后端用于启动工作负载，一套策略格式覆盖 Windows、Linux 和 macOS。在 Windows 上，这是对 macOS（Seatbelt）和 Linux（bubblewrap、Landlock）早已具备的逐命令沙箱的首个原生回应。
* **基于：** Windows ProcessContainer（另有 Windows Sandbox、WSLC、MicroVM、Hyperlight）；Linux 上 [bubblewrap](#bubblewrap)；macOS 上 [Seatbelt](#macos-seatbelt)
* **GitHub：** [microsoft/mxc](https://github.com/microsoft/mxc)
* **网站：** 发布于 [Windows platform security for AI agents](https://blogs.windows.com/windowsdeveloper/2026/06/02/windows-platform-security-for-ai-agents/)（Build 2026）；企业推广见 [Enterprise deployment of governed agents on Windows](https://blogs.windows.com/windowsdeveloper/2026/11/17/enterprise-deployment-of-governed-agents-on-windows/)。
* **发布时间：** 仓库于 2026 年 2 月公开；SDK 早期预览于 2026 年 6 月 Build 大会宣布。截至 2026 年 11 月，Windows 上可用的部分是进程围堵；Intune 策略管理处于私有预览。
* **GitHub Stars：** 约 3,200。
* **许可证：** **MIT**。
* **托管方式：**
  * **SaaS：** 否。
  * **自托管：** 是，且是唯一方式，以库形式提供：Rust（`mxc-sdk`）、.NET（`Microsoft.Mxc.Sdk`）、Node（`@microsoft/mxc-sdk`），另有接收 JSON 请求的独立执行器。
* **底层技术：** Windows 11（x64 与 ARM64）默认后端为 ProcessContainer，WSLC 和 IsolationSession 为备选，Windows Sandbox、MicroVM（仅 x64）、Hyperlight 为实验性。Linux 默认 bubblewrap（可选 LXC 和 Hyperlight）；macOS 用 Seatbelt。
* **能力：**
  * **文件系统访问：** 只读、读写和拒绝路径列表。
  * **网络访问：** 代理支持与出站控制；宿主级过滤取决于后端。
  * **UI 访问：** 剪贴板、显示和 GUI 访问控制——在桌面操作系统上很重要，否则代理可能读屏或注入输入。
  * **适用工作负载：** 一次性创建即运行调用，或带完整生命周期（置备、启动、执行、停止、去置备）的持久容器。
* **采用情况：** GitHub Copilot CLI 使用 MXC 进程隔离；NVIDIA 在其之上把 [OpenShell](#nvidia-openshell) 带到 Windows，OpenClaw 也经它运行在 Windows 上。
* **独特价值：** 操作系统厂商自己的代理围堵 API，带学习模式：记录可信工具实际触碰了什么，并转化为策略。注意：符合条件的 Windows 版本会向微软发送必需的诊断数据。

#### ai-jail

* **GitHub：** [akitaonrails/ai-jail](https://github.com/akitaonrails/ai-jail)

Linux 上 Bubblewrap + Landlock + seccomp，macOS 上 Seatbelt。每项目 `.ai-jail` 配置。用 tmpfs 替换 `$HOME`，COW overlay 挂载让代理放心实验而不碰原文件。锁定模式（只读项目、临时 home、断网）。基于 glob 的敏感文件遮蔽（`.env`、`credentials.json`）。浏览器隔离配置文件。为 Claude Code、Codex、OpenCode 打造。

#### isol8

⚠️ **[可疑——见下方风险警示](#10-风险警示)**

* **GitHub：** [mdnmdn/isol8](https://github.com/mdnmdn/isol8)

跨平台（Linux 上 Landlock + 命名空间，macOS 上 Seatbelt，Win32 hook DLL）。约 70 个内嵌 TOML 配置文件，支持继承和代理类型自动检测。默认拒绝的路径访问，分 none/ro/rw 三级。`$HOME` 替换，可选从真实 home 播种。环境净化。策略内省带 dry-run 模式。

### 6.5 本地沙箱对比表

| 工具 | 隔离 | 启动 | 挂载 | 网络 | 状态 | 支持的代理 |
|------|-----------|------|-------|------------|-------|--------|
| [smolvm](#smolvm) | 硬件（HVF/KVM） | <200ms | OCI 镜像、rootfs 目录 | 按需开启，宿主允许列表 | 持久 VM | 任意 CLI |
| [microsandbox](#microsandbox) | libkrun MicroVM | <100ms | OCI 卷 | 出站控制 | COW 快照 | 任意 CLI（SDK） |
| [CelestoAI/SmolVM](#celestoaismolvm) | Firecracker/QEMU/libkrun | ~500ms | 默认只读挂载，可选可写 | 出站控制 | 快照 | Claude Code、Codex、Pi |
| [agent-vm](#agent-vm) | libkrun MicroVM | ~2s | 按宿主路径 bind-mount | 出站分组、代理拦截 | 每项目 VM | Claude Code、Codex、OpenCode |
| [drydock](#drydock) | Apple container | VM 启动 | 一次性副本，仅输出 diff | 默认拒绝，允许列表 | 一次性 VM | Claude Code |
| [CubeSandbox](#cubesandbox) | KVM（RustVMM） | <60ms | API/SDK 文件上传 | eBPF（CubeVS） | COW 快照、克隆 | 兼容 E2B |
| [sand](#sand) | Apple container | VM 启动 | APFS COW 克隆 | 宿主默认 | 一次性 | Claude Code |
| [HyperAgent](#hyperagent) | Hyperlight microVM | 快 | 插件 fs-read/fs-write（路径受限） | 域名允许列表 + SSRF 检查 | 每沙箱 | Copilot SDK |
| [strangeClaw](#strangeclaw) | Firecracker | VM 启动 | 经请求 broker | 经 broker | 每会话 VM | 自主代理 |
| [matchlock](#matchlock) | Firecracker + VZ | 亚秒 | OCI 镜像、overlay 挂载 | MITM 代理、允许列表 | 临时，清理即消失 | Claude Code、Codex |
| [bromure](#bromure) | VZ.framework（macOS） | VM 启动 | 一次性 VM，关闭即销毁 | MITM 代理、域名允许列表 | 临时 | Claude Code、Codex |
| [agent-sandbox (thomaspeklak)](#agent-sandbox-thomaspeklak) | 无根 Podman | 秒级 | Bind-mount 仓库 | 可配置桥接 | 持久卷 | Claude、Codex、Gemini、Pi、OpenCode |
| [yolobox](#yolobox) | Docker | 秒级 | 仅项目目录，home 留宿主 | 可选（`--no-network`） | 持久卷 | Claude Code、Codex、Gemini、OpenCode、Copilot、Pi |
| [hort](#hort) | OCI 容器（用户命名空间） | 秒级 | Git worktree（一次性分支） | 出站允许列表 | 一次性 worktree | Claude Code、Aider、Gemini CLI |
| [agent-sandbox (mattolson)](#agent-sandbox-mattolson) | Docker + 代理 sidecar | 秒级 | 仓库目录，密钥仅留宿主 | 代理允许列表 + iptables | 持久卷 | Claude Code、Codex、Gemini、OpenCode |
| [agent-sandbox (marvincaspar)](#agent-sandbox-marvincaspar) | Docker（cap-drop=ALL） | 秒级 | Bind-mount 当前目录 | 可选代理允许列表 | 持久卷 | Claude Code、Codex、Gemini |
| [sandboxed.sh](#sandboxedsh) | systemd-nspawn | 容器级 | 每任务目录 | 宿主/托管 | 持久容器 | Claude Code、OpenCode、Codex、Gemini、Grok |
| [OpenShell](#nvidia-openshell) | 策略强制容器 | 秒级 | 项目目录，凭证走环境变量 | OPA 代理、策略热重载 | 默认临时 | 任意 CLI（YAML 策略） |
| [locki](#locki) | Lima VM + Incus | 分钟级 | Git worktree，即时同步宿主 | 桥接 | Git worktree | Claude、Codex、Gemini |
| [machine](#machine) | Lima VM（Apple VZ） | VM 启动 | 不挂载宿主文件系统，VM 内克隆 | 默认仅宿主 | 持久 VM | Claude Code、Codex |
| [nilbox](#nilbox) | 完整 VM（VZ/QEMU） | VM 启动 | FUSE-over-VSOCK | Agent Firewall（默认拒绝、域名门控） | 持久 VM | Claude Code、Codex、Gemini |
| [ai-jail](#ai-jail) | bwrap + Landlock + seccomp | 即时 | 仅项目目录，tmpfs home | 可选，锁定模式下不共享 | COW overlay | Claude Code、Codex、OpenCode |
| [nono](#nono) | Landlock / Seatbelt | 即时 | 仅当前目录，磁盘其余不可见 | 宿主允许列表 | 快照 | Claude Code、Codex、Copilot |
| [srt](#srt) | bwrap + seccomp / Seatbelt | 即时 | 路径允许/拒绝，支持 glob | 经代理按域名允许/拒绝 | 临时 | 任意 CLI |
| [isol8](#isol8) **[可疑](#10-风险警示)** | Landlock + 命名空间 / Seatbelt | 即时 | 默认拒绝，按路径 none/ro/rw | 暂缓 | 临时 home 替换 | 自动检测（约 70 配置文件） |

## 7. 凭证注入代理

沙箱能阻止代理触碰你的文件系统或进程树，但回答不了另一个问题：代理如何在不持有真实 API key 的情况下调用需要认证的 API？上文多个平台——[**Docker Sandboxes** ↓](#docker-sandboxes)、[**Vercel Sandbox** ↓](#vercel-sandbox)、[**AWS Bedrock AgentCore** ↓](#aws-bedrock-agentcore)、[**nono** ↓](#nono)、[**Deno Sandbox** ↓](#deno-sandbox)——给出的答案如出一辙：出站流量走代理，给沙箱代码一个占位令牌而非真实凭证，只有请求匹配允许的目的地时，代理才换上真值。沙箱即便被攻陷，能外泄的也只是一个离开代理就毫无用处的令牌。

下面两个项目把这一模式实现为独立的通用工具，而非捆绑在某个沙箱平台里的功能，因此可以放在你已有的任何沙箱、容器或 CI 任务前面。

### iron-proxy

* **概述：** iron-proxy 是一个带内置 DNS 服务器的 MITM 出站代理，位于不可信工作负载（CI 任务、AI 编码代理、沙箱容器）与互联网之间。它在网络边界执行默认拒绝：除非目的地匹配显式允许列表，否则每个出站请求都被阻断。工作负载使用代理令牌而非真实密钥，iron-proxy 在出站时换上真实凭证，被攻陷的工作负载只能外泄一个离开代理就毫无作用的令牌。
* **GitHub：** [paradigmxyz/iron-proxy](https://github.com/paradigmxyz/iron-proxy)（品牌名 `iron-proxy` / iron.sh；由 Paradigm 打造）
* **网站：** [docs.iron.sh](https://docs.iron.sh)
* **发布时间：** 2026 年 4 月首次发布。
* **GitHub Stars：** 约 600，本月仍有提交。
* **许可证：** **Apache-2.0**。
* **托管方式：**
  * **SaaS：** 否。
  * **自托管：** 是，且是唯一方式。单个二进制加单个 YAML 配置，另提供 Docker 镜像。
* **能力：**
  * **文件系统访问：** 不适用；iron-proxy 只中介网络流量，本身不做文件系统沙箱。
  * **网络访问：** 按域名/CIDR 允许列表默认拒绝出站，附上游 IP 拒绝列表，阻止允许列表中的主机名解析到云元数据端点或回环地址（堵住 SSRF/DNS 重绑定缺口）。还代理 WebSocket 和 Server-Sent Events 连接，并含可选的 PostgreSQL MITM 监听器，在共享服务账号连接上强制按租户的 `SET ROLE` 隔离。
  * **适用工作负载：** 设计用于伴随 CI 流水线、GitHub Actions 和 AI 编码代理（Claude Code、Cursor、Codex）运行，记录结构化的逐请求审计轨迹：什么被允许、什么被阻断、什么被替换。

### Infisical Agent Vault

* **概述：** Agent Vault 是 Infisical（广泛使用的开源密钥管理器背后的团队）为 AI 代理打造的本地正向代理。把代理的 `HTTPS_PROXY` 指向它即可。它不添加又一层代理专用抽象，而是在更底层的 HTTPS 层工作：用本地信任的证书颁发机构终止 TLS，把自己伪装成上游服务，剥掉代理附在明文请求上的任何凭证，注入正确的凭证，然后才向上游打开真实连接。
* **GitHub：** [Infisical/agent-vault](https://github.com/Infisical/agent-vault)
* **网站：** [infisical.com](https://infisical.com)
* **发布时间：** 以研究预览形式发布；仓库历史始于 **2026 年 3 月**。
* **GitHub Stars：** 约 2,060，本月仍有提交。
* **许可证：** 源码可得：核心 MIT，`ee/` 子集为企业许可，与 Infisical 主平台的拆分方式相同。
* **托管方式：**
  * **SaaS：** 否。
  * **自托管：** 是，且是唯一方式，作为本地 sidecar 运行在被保护代理旁边。
* **能力：**
  * **文件系统访问：** 不适用；它是网络代理，不是文件系统沙箱。
  * **网络访问：** 代理的所有 HTTPS 流量按设计都经过它（这就是全部机制）；凭证替换按匹配的请求进行，而非按允许列表域名。
  * **适用工作负载：** 专为代理运行框架打造，明确支持 Claude Code、OpenClaw、Hermes 和自定义代理，而不像 iron-proxy 那样是通用的 CI/工作负载出站工具。

## 8. Docker 与 MicroVM 对比

评估沙箱方案时，最根本的架构决策之一是在基于容器的隔离（Docker/OCI）与基于 MicroVM 的隔离之间做选择。这一选择显著影响性能、安全和运维复杂度。

### 性能特征

**容器（Docker）的性能优势：**
- **启动速度**：OCI 运行时创建容器比 Firecracker MicroVM 快几个数量级
- **资源开销**：共享内核和基础容器层时开销极小
- **内存效率**：共享内核与基础层降低整体内存占用
- **成熟生态**：面向长期部署的丰富工具与优化

**MicroVM 的性能考量：**
- **冷启动延迟**：初始启动成本高于容器
- **资源隔离**：每个 VM 需要自己的内核和内存空间
- **硬件要求**：依赖硬件虚拟化支持

### 安全取舍

**容器的安全模型：**
- 容器本质是"花哨的进程"，基于命名空间隔离
- 共享内核带来潜在攻击面
- 适合可信、同质的工作负载
- 可经 gVisor（应用内核）等技术增强安全
- 想知道某个部署实际隔离了什么，Edera 的 [am-i-isolated](https://github.com/edera-dev/am-i-isolated)（Apache-2.0）可在容器内运行，报告发现的安全缺口并给出修复建议

**真实世界的容器逃逸统计：**
- **94% 的组织**在过去 12 个月报告过严重容器安全事件
- **69% 的事件**源于配置错误而非漏洞
- **87% 的生产容器镜像**含严重或高危漏洞
- **60% 的组织**曾受 2024 年重大 "Leaky Vessels" 容器逃逸漏洞影响
- 多数容器逃逸经由**配置错误**（特权容器、敏感挂载）而非新型 CVE 漏洞利用

**MicroVM 的安全优势：**
- **硬件级隔离**：每沙箱独立客户内核
- **更强边界**：工作负载之间硬件强制隔离
- **更小攻击面**：客户代码无法直接访问宿主内核
- **多租户**：对不同来源的不可信代码隔离更优
- **逃逸缓解**：硬件虚拟化让容器逃逸手法失效

### 用例建议

**选容器，当：**
- 运行内部可信应用
- 部署可受益于共享基础层的同质工作负载
- 启动性能至关重要
- 在成熟容器生态内运作
- 管理长时运行的有状态服务

**选 MicroVM，当：**
- 执行来自外部的不可信代码
- 提供多租户沙箱服务
- 安全隔离至上
- 运行多样的操作系统/内核需求
- 构建托管平台或 Serverless 基础设施

### 混合路线

一些平台结合两种路线：
- **Kata Containers**：容器兼容 API + VM 级隔离
- **gVisor**：应用内核路线，提供中间级安全
- **平台特定**：许多云厂商用 MicroVM 做托管、用容器做应用部署

### 现实考量

多数组织目前偏爱容器，因为：
- 工具链和运维经验成熟
- 部署与管理工作流更简单
- 可信工作负载的资源利用更好
- 监控与调试能力更成熟

不过，Firecracker 这类快速启动 MicroVM 技术的出现已让性能差距不再显著，使安全考量在决策矩阵中权重更高。

**容器逃逸风险评估：**
- **低风险**：内部开发环境、可信 CI/CD 流水线、同质应用栈
- **中风险**：有认证用户的多租户 SaaS 平台、带代码审查的插件系统
- **高风险**：公共代码执行服务、AI 代理沙箱、不可信的用户生成代码

**缓解策略：**
- **容器侧**：使用安全导向配置、避免特权容器、实施最小权限访问、考虑 gVisor 增强隔离
- **MicroVM 侧**：接受更高资源开销换取更强隔离保证，零信任环境的理想选择

**核心结论**：内部可信应用、性能与生态成熟度优先时用容器；不可信代码执行、多租户平台，或安全隔离不可妥协时用 MicroVM。鉴于 69% 的容器事件源于配置错误而非漏洞，无论选哪种技术，正确的运维安全实践都至关重要。

## 9. 选型决策框架

选择合适的沙箱方案取决于你的具体需求。考虑项目的安全需要、工作负载类型、运维偏好和主要用例。本框架提供指导选型的决策标准。

### 维度一 安全 vs 性能 vs 兼容性

这是最重要的取舍，选择取决于你的威胁模型。

* **追求最高安全：** 如果应用运行来自公共互联网的高度不可信或潜在恶意代码，需要最强隔离，选**基于 MicroVM 的方案**。独立客户内核带来的硬件强制边界，是对容器逃逸漏洞的最佳防御。
  * **推荐：** **microsandbox**、**e2b**、**Daytona**（仅 SaaS，见其[档案](#daytona)）、**Vercel Sandbox**、**AWS Bedrock AgentCore**、**Docker Sandboxes**。全部构建于每会话 MicroVM 与独立客户内核之上。
* **兼顾安全与兼容：** 如果需要强于标准容器的隔离但无法使用硬件虚拟化，应用内核是好选择，无需硬件虚拟化即可缩小攻击面。
  * **推荐：** **gVisor**。
* **追求极致性能与速度：** 如果工作负载定义明确、代码有一定可信度、启动时间和资源开销最关键（如高并发短时边缘函数），基于语言运行时的沙箱最高效。
  * **推荐：** 构建于 **WebAssembly（WASM）** 或 **V8 Isolates** 之上的平台。

### 维度二 无状态函数 vs 有状态工作负载

工作负载的性质——一次性任务还是长时运行进程——很重要。

* **无状态/临时任务：** 如果需要运行快速、隔离、无需保留状态的任务（如评判代码提交、数据转换），多数方案都行，但为快速临时执行优化的更好。
  * **推荐：** **microsandbox** 的临时模式（msx）专为此设计。
    **e2b** 的快速启动也是有力竞争者。
    **Vercel Sandbox** 和 **AWS Bedrock AgentCore** 的 Code Interpreter 都为一次性、用完即毁的执行而生，**Docker Sandboxes** 则面向每个代理任务一个一次性沙箱而非持久环境。
* **有状态/长时运行进程：** 如果用例需要可修改文件系统、可安装依赖、状态跨多次交互保留的持久环境（如交互式 AI 编码助手、完整开发工作区、多步骤代理），需要有强大持久化特性的平台。
  * **推荐：** **Daytona**、**e2b**（Pro 计划）、**microsandbox**（项目模式）都明确支持长时运行、有状态工作负载。**Gitpod**、**Coder** 等 CDE 也擅长此类场景。

### 维度三 SaaS 便利 vs 自托管掌控

组织的运维模式和合规要求决定托管策略。

* **托管服务（SaaS）：** 想加速开发、卸掉管理沙箱基础设施的运维负担，SaaS 平台是最佳选择。按用量计费，底层基础设施的扩缩容、维护和安全全部代劳。
  * **推荐：** **e2b** 和 **Daytona** 提供成熟、功能丰富的 SaaS（Daytona 自 2026 年 6 月起仅 SaaS，见其[档案](#daytona)，不再属于下面的自托管清单）。**Vercel Sandbox**、**AWS Bedrock AgentCore**、**Koyeb Sandboxes**、**Deno Sandbox** 也仅 SaaS，如果你已分别在 Vercel、AWS、Koyeb、Deno Deploy 上构建，它们是自然之选。
* **完全掌控（自托管）：** 如果有严格的数据主权、监管合规（如 GDPR）或安全策略要求所有基础设施运行在自己的网络边界内，必须自托管。
  * **推荐：** **microsandbox** 天生自托管，是此模式最直接的选择。
    **e2b**、**Gitpod**、**Coder** 也提供完善的自托管选项，通常属于企业版（**Daytona** 曾提供但已不再支持；见其[档案](#daytona)）。**Docker Sandboxes** 和 **NVIDIA OpenShell** 天生自托管、面向本地代理沙箱，**Apple Containerization** 在 Apple Silicon Mac 上扮演同样角色，**Amazing Sandbox** 和 **nono** 都是包裹单条命令或工具调用的轻量选择，而非运行完整持久代理环境——其中 **nono** 还会对代理委托的每个工具单独沙箱化，而不只是代理进程本身。更多便携、自包含的本地代理沙箱（MicroVM、容器与进程隔离工具）见[第 6 节](#6-ai-编码代理本地沙箱)。

### 维度四 AI 代理专用 vs 通用

最后，考虑你需要的是特定领域定制的工具，还是更通用的平台。

* **AI 中心工作流：** 如果在构建 AI 代理、代码解释器或其他 LLM 驱动的应用，选择明确为此领域优化的平台会有显著优势，其 SDK 和特性往往针对代理式开发的常见问题设计。
  * **推荐：** **e2b** 和 **Daytona** 高度聚焦 AI 与代理用例。新入局者中，**Docker Sandboxes** 和 **Vercel Sandbox** 都为编码代理工作负载而生，**AWS Bedrock AgentCore** 面向更广义 AWS 代理平台栈中的代理，**NVIDIA OpenShell** 则为自主代理集群提供策略治理的沙箱。
* **通用执行/开发：** 如果需求更广，比如提供通用开发环境或多种应用的安全运行时，更通用的平台可能更合适。
  * **推荐：** **microsandbox** 是强大的通用安全执行引擎。
    **Coder** 和 **Gitpod** 是领先的通用云端开发环境。**Apple Containerization** 是 macOS 上 VM 支撑容器的通用之选。

## 10. 风险警示

**[isol8](#isol8)** 被标记为可疑，不推荐使用。理由：

- 声称 "v0.2.6"，但只有 2 个 release，且都在同一天（2026 年 6 月 23 日）。不存在 v0.1.x 系列。版本号是伪造的，为了显得成熟。
- 多数提交由 "Claude"（AI 生成代码）署名，由人类合并。这是一个安全沙箱工具——没有可审查来源的 AI 生成安全代码，本质上不可信。
- 整个提交历史仅约 48 小时。仓库在一次 AI 辅助冲刺中被创建、填充并"发布"。
- 对一个控制文件系统访问、网络策略和进程围堵的工具而言，无人审查的 AI 生成代码引入的攻击面是不可接受的。

## 11. 参与贡献

这是一份活文档。代码沙箱领域演进迅速。如果你发现不准确之处、有这些或其他平台的使用经验，或想建议新增条目，欢迎提 issue 或 pull request。期待你的贡献！

本地代理沙箱（[第 6 节](#6-ai-编码代理本地沙箱)）的收录标准：

- 自包含，不是 SaaS 平台
- 运行在开发者机器上
- 合理的资源占用
- 为 AI 编码代理用例打造或适用于该场景
- 近期仍在维护（最近几周内有提交）

格式：仓库链接、一段关于隔离模型的描述、关键特性、支持的代理。如果工具新增类别或改变关键维度，请更新[对比表](#65-本地沙箱对比表)。

编辑时请保持英文（[README.md](README.md)）与中文（[README.zh-CN.md](README.zh-CN.md)）两个版本同步。