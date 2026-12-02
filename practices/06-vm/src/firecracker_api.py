#!/usr/bin/env python3
"""VM 级沙箱演示 3：Firecracker REST API 裸驱动（纯标准库）。

Firecracker 的控制面是一个 Unix socket 上的 REST API。
本脚本演示启动一个 microVM 的最小调用序列：
    PUT /machine-config   vCPU / 内存
    PUT /boot-source      内核镜像 + 启动参数
    PUT /drives/rootfs    根文件系统
    PUT /actions          InstanceStart

前置条件（自备）：
  - Linux + /dev/kvm
  - firecracker 二进制已监听 socket：firecracker --api-sock /tmp/firecracker.sock
  - 一个 vmlinux 内核与 ext4 rootfs（官方 getting-started 提供下载）
生产环境请用 jailer 包裹 firecracker（chroot + seccomp + cgroup），
不要直接裸跑——本脚本仅演示控制面。

用法：
    python firecracker_api.py --socket /tmp/firecracker.sock \
        --kernel ./vmlinux --rootfs ./rootfs.ext4
"""

import argparse
import http.client
import json
import socket
import sys


class UnixHTTPConnection(http.client.HTTPConnection):
    """把 HTTP 请求发到 Unix domain socket。"""

    def __init__(self, socket_path: str):
        super().__init__("localhost")
        self.socket_path = socket_path

    def connect(self):
        # API 只监听 Unix socket：不暴露 TCP 端口，缩小控制面攻击面
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.connect(self.socket_path)


def put(conn: UnixHTTPConnection, path: str, payload: dict):
    body = json.dumps(payload)
    conn.request("PUT", path, body=body, headers={"Content-Type": "application/json"})
    resp = conn.getresponse()
    data = resp.read().decode()
    if resp.status >= 300:
        sys.exit(f"PUT {path} 失败 [{resp.status}]: {data}")
    print(f"[fc] PUT {path} -> {resp.status}")


def main():
    parser = argparse.ArgumentParser(description="Firecracker REST API 最小启动序列")
    parser.add_argument("--socket", default="/tmp/firecracker.sock")
    parser.add_argument("--kernel", required=True, help="vmlinux 内核镜像路径（宿主路径）")
    parser.add_argument("--rootfs", required=True, help="ext4 rootfs 路径（宿主路径）")
    parser.add_argument("--vcpus", type=int, default=2)
    parser.add_argument("--mem", type=int, default=512, help="MiB")
    args = parser.parse_args()

    conn = UnixHTTPConnection(args.socket)

    # 配置必须在 InstanceStart 之前完成；启动后大部分字段不可改
    put(conn, "/machine-config", {
        "vcpu_count": args.vcpus,
        "mem_size_mib": args.mem,
        "smt": False,
    })
    put(conn, "/boot-source", {
        "kernel_image_path": args.kernel,
        # pci=off：无 PCI 总线（microVM 只用 virtio-mmio）；panic=1：guest 崩溃即退出
        "boot_args": "console=ttyS0 reboot=k panic=1 pci=off",
    })
    # rootfs 是宿主上的 ext4 文件，以 virtio-block 设备暴露给 guest
    put(conn, "/drives/rootfs", {
        "drive_id": "rootfs",
        "path_on_host": args.rootfs,
        "is_root_device": True,
        "is_read_only": False,
    })
    # 唯一的"开机按钮"；此后 guest 内核开始执行
    put(conn, "/actions", {"action_type": "InstanceStart"})
    print("[fc] microVM 已启动。串口输出见 firecracker 进程 stdout；")
    print("[fc] 生产请叠加 jailer、网络 tap 设备与出口代理策略。")


if __name__ == "__main__":
    main()