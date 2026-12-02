#!/usr/bin/env python3
"""运行时级沙箱演示 1：WASM（wasmtime + WASI）能力授予模型。

要点：
  1. WASM 模块默认是"惰性"的：没有宿主授予的能力，它什么都做不了。
  2. 宿主通过 Linker/WASI 显式授予能力：这里只预开一个临时目录，
     不给网络、不给环境变量、不给其他路径。
  3. 模块的线性内存与宿主内存完全隔离，越界访问被运行时拦截。

依赖：pip install wasmtime
用法：python wasm_sandbox.py
"""

import sys
import tempfile

try:
    from wasmtime import Engine, Store, Module, Linker, WasiConfig
except ImportError:
    sys.exit("缺少依赖：pip install wasmtime")

# 一个最小的 WASM 模块（WAT 文本格式）：导出 add 函数。
# 它没有任何 import——即不需要宿主授予任何能力，只能纯计算。
WAT_ADD = """
(module
  (func (export "add") (param i32 i32) (result i32)
    local.get 0
    local.get 1
    i32.add))
"""

# 一个使用 WASI 的模块：向 stdout 写 "hello from wasm\\n"。
# 它显式 import wasi_snapshot_preview1.fd_write——能力由宿主决定给不给。
WAT_HELLO = r"""
(module
  (import "wasi_snapshot_preview1" "fd_write"
    (func $fd_write (param i32 i32 i32 i32) (result i32)))
  (memory (export "memory") 1)  ;; 1 页 = 64KiB 线性内存，模块只能访问这块内存
  (data (i32.const 8) "hello from wasm\n")
  (func (export "_start")
    ;; iovec: buf=8, len=16，放在内存 0 处
    (i32.store (i32.const 0) (i32.const 8))
    (i32.store (i32.const 4) (i32.const 16))
    (drop (call $fd_write
      (i32.const 1)   ;; fd 1 = stdout
      (i32.const 0)   ;; iovec 指针
      (i32.const 1)   ;; iovec 数量
      (i32.const 20))))) ;; 写入字节数的返回地址
"""


def demo_pure_compute():
    engine = Engine()
    store = Store(engine)
    module = Module(engine, WAT_ADD)
    linker = Linker(engine)
    # 实例化 = 分配独立线性内存；模块从此与宿主内存完全隔离
    instance = linker.instantiate(store, module)
    # 只能调用显式 export 的函数——这是模块对外的全部接口
    add = instance.exports(store)["add"]
    print("[wasm] 纯计算 add(2, 3) =", add(store, 2, 3))


def demo_wasi_capability():
    engine = Engine()
    store = Store(engine)

    # 能力授予：只给 stdout 和一个临时目录。没有 preopen 的路径，模块永远看不见。
    wasi = WasiConfig()
    wasi.inherit_stdout()
    with tempfile.TemporaryDirectory(prefix="wasm-sbx-") as sandbox_dir:
        wasi.preopen_dir(sandbox_dir, "/sandbox")  # 模块视角的 /sandbox
        store.set_wasi(wasi)  # 把能力配置绑到 store；未授予的能力模块永远拿不到

        module = Module(engine, WAT_HELLO)
        linker = Linker(engine)
        linker.define_wasi()  # 提供 WASI 实现；不 define 则 instantiate 直接失败
        instance = linker.instantiate(store, module)
        print("[wasm] WASI 模块输出: ", end="")
        instance.exports(store)["_start"](store)
        print(f"[wasm] 模块只能看见 /sandbox（宿主目录 {sandbox_dir}），无网络、无环境变量")


if __name__ == "__main__":
    demo_pure_compute()
    demo_wasi_capability()