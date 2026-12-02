# 02 · 运行时级沙箱（Runtime-Level）

> 返回 [实践索引](../README.md) · 对应主指南 [2.3 语言运行时](../../README.zh-CN.md#23-语言运行时)

## 概念

让**语言运行时本身**成为边界。代码不是直接跑在操作系统上，而是跑在一个虚拟机/解释器里：运行时决定它能调用什么。WASM 的"默认惰性 + 宿主显式授予能力"是这一层的教科书模型；V8 isolate 则把不可信 JS 关进独立堆。

**定位**：微秒级启动、极小开销、能力模型干净；代价是生态兼容性（不是任意语言/任意库都能跑）。

## 主流产品选型

| 方案 | 机制 | 适用场景 |
| :---- | :---- | :---- |
| **[Wasmtime](https://wasmtime.dev/) + WASI** | WASM 线性内存 + 能力授予 | 插件系统、边缘计算、确定性计算；Python 绑定 `wasmtime` |
| **[V8 Isolates](https://v8.dev/docs)**（Cloudflare Workers / Deno Deploy） | 独立堆 + 无默认 IO | 海量租户的短 JS/TS 函数 |
| **[PyMiniRacer](https://github.com/bpcreech/PyMiniRacer)** | 进程内嵌 V8 | Python 应用里安全执行不可信 JS 表达式 |
| **[Deno](https://deno.com/)** | V8 + 运行时权限开关（`--allow-read` 等） | 需要 Node 生态但要默认拒绝的脚本 |
| **[RestrictedPython](https://github.com/zopefoundation/RestrictedPython)** | 编译期 AST 限制 | ⚠️ 仅"防误用"，历史上多次逃逸，**不要**用于敌意代码 |
| **[isol8](https://github.com/mdnmdn/isol8)** | 进程内多语言 isolate | ⚠️ 可信度存疑，见主指南 [第 10 节](../../README.zh-CN.md#10-风险警示) |

选型建议：跑用户提交的**函数/表达式** → WASM 或 V8 isolate；跑**完整程序/任意 pip 包** → 这一层做不到，去 [05-docker](../05-docker/README.md) 或 [06-vm](../06-vm/README.md)。

## 快速上手

```bash
# 脚本 1：WASM 沙箱（wasmtime + WASI，能力授予模型）
pip install wasmtime
python src/wasm_sandbox.py

# 脚本 2：V8 isolate 执行不可信 JS（超时 + 无 IO）
pip install pymini-racer
python src/js_isolate.py
```

## 脚本说明

| 文件 | 演示内容 |
| :---- | :---- |
| [src/wasm_sandbox.py](src/wasm_sandbox.py) | 从 WAT 文本编译模块；宿主调用导出函数（模块碰不到宿主）；WASI 配置演示：只预开一个临时目录，无网络、无环境变量 |
| [src/js_isolate.py](src/js_isolate.py) | V8 isolate 里跑 JS：正常计算、`process`/`require` 不存在（无 Node API）、死循环被超时打断 |

## 边界与 Trade-off

- **能力模型是核心**：WASM 模块默认什么都做不了，宿主 `preopen_dir` 一个目录它才能看见一个目录。授权面 = 攻击面。
- **内存安全 ≠ 逻辑安全**：线性内存越界被运行时挡住，但业务逻辑漏洞（如死循环）仍需 fuel/epoch/超时机制。
- **兼容性税**：WASM 跑不了任意 CPython 扩展；V8 isolate 没有文件系统。需要完整生态就换层级。
- **Python 没有生产级进程内沙箱**：RestrictedPython 只是编译期限制，`eval` 沙箱方案在敌意代码面前基本都不可靠——这是语言特性决定的，别在这一层硬扛。
- **纵深防御**：Cloudflare 在 isolate 之外还加了 V8 Sandbox 与进程级兜底，单层运行时不被信任。

## 何时升级到下一层

需要真实文件系统/网络/子进程 → [03-os-native](../03-os-native/README.md)；需要完整语言生态与依赖安装 → [05-docker](../05-docker/README.md)。