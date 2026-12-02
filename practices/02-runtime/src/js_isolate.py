#!/usr/bin/env python3
"""运行时级沙箱演示 2：V8 isolate 执行不可信 JavaScript。

要点：
  1. isolate 是独立堆：JS 代码碰不到 Python 进程的对象。
  2. 裸 V8 没有 Node API：process / require / fetch 都不存在，默认无 IO。
  3. 超时打断死循环（CPU 保护）；生产环境还应加堆内存上限。

依赖：pip install pymini-racer
      （旧包名 PyMiniRacer 也兼容，见下方 import 回退）
用法：python js_isolate.py
"""

import sys

try:
    from pymini_racer import MiniRacer  # 维护中的新包
except ImportError:
    try:
        from PyMiniRacer import MiniRacer  # 旧包名回退
    except ImportError:
        sys.exit("缺少依赖：pip install pymini-racer")


def evaluate(ctx, code: str, timeout_ms: int = 1000):
    try:
        return ctx.eval(code, timeout=timeout_ms)
    except TypeError:
        # 个别版本 eval 不接受 timeout 关键字
        return ctx.eval(code)


def main():
    ctx = MiniRacer()  # 一个 isolate = 独立堆 + 独立 GC，与 Python 对象互不可见

    print("[v8] 正常计算:", evaluate(ctx, "1 + 2 * 3"))
    print("[v8] JSON 处理:", evaluate(ctx, "JSON.stringify({ok: true, n: 42})"))

    # 裸 isolate 没有 Node/浏览器 API —— 默认无文件、无网络、无进程
    # typeof 对不存在的变量返回 "undefined" 而非抛错，适合探测 API 面
    for probe in ("typeof process", "typeof require", "typeof fetch"):
        print(f"[v8] {probe} ->", evaluate(ctx, probe))

    # 死循环被超时打断（超时由 V8 终止执行，不是杀进程）
    try:
        evaluate(ctx, "while (true) {}", timeout_ms=500)
        print("[v8] !! 死循环没有被打断——请检查超时支持")
    except Exception as exc:  # 超时异常类型随版本不同
        print(f"[v8] 死循环被超时打断 ✓ ({type(exc).__name__})")

    # isolate 之间互不可见：新 ctx 是全新全局环境
    ctx2 = MiniRacer()  # 全新全局环境：上一个 isolate 的变量在这里不存在
    evaluate(ctx, "var secret = 'host-side'")
    print("[v8] 新 isolate 里 typeof secret ->", evaluate(ctx2, "typeof secret"))


if __name__ == "__main__":
    main()