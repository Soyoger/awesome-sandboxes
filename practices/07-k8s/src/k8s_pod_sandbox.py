#!/usr/bin/env python3
"""K8s 编排级演示 1：原生 Pod 硬化沙箱（一次性执行）。

用 kubernetes Python client 创建一个"用完即毁"的 Pod：
  - securityContext：非 root、drop ALL caps、禁提权、seccomp RuntimeDefault
  - resources.limits：CPU/内存上限
  - activeDeadlineSeconds：集群级超时兜底
  - automountServiceAccountToken=False：不给 Pod 访问 API 的凭证
  - restartPolicy=Never：一次性语义
  - 可选 runtimeClassName=gvisor/kata 提升隔离强度

依赖：pip install kubernetes；kubectl 已配置可用集群。
用法：
    python k8s_pod_sandbox.py "print('hello from k8s')"
    python k8s_pod_sandbox.py "print('gvisor')" --runtime-class gvisor
"""

import argparse
import sys
import time
import uuid

try:
    from kubernetes import client, config
except ImportError:
    sys.exit("缺少依赖：pip install kubernetes")


def run_sandboxed(code: str, namespace: str = "default", timeout: int = 60,
                  runtime_class: str | None = None,
                  image: str = "python:3.12-slim") -> int:
    config.load_kube_config()  # 集群内运行改用 config.load_incluster_config()
    core = client.CoreV1Api()
    name = f"sbx-{uuid.uuid4().hex[:10]}"  # 随机名避免冲突；标签便于统一回收/审计

    pod = client.V1Pod(
        metadata=client.V1ObjectMeta(name=name, labels={"app": "sandbox-demo"}),
        spec=client.V1PodSpec(
            restart_policy="Never",
            active_deadline_seconds=timeout,  # 集群级兜底：超时由 kubelet 杀 Pod
            automount_service_account_token=False,  # 不给 Pod 访问 API server 的凭证
            runtime_class_name=runtime_class,
            containers=[client.V1Container(
                name="runner",
                image=image,
                command=["python", "-c", code],
                security_context=client.V1SecurityContext(
                    run_as_non_root=True,
                    run_as_user=65534,
                    allow_privilege_escalation=False,
                    read_only_root_filesystem=True,
                    capabilities=client.V1Capabilities(drop=["ALL"]),
                    # RuntimeDefault = 容器运行时自带的 seccomp 白名单
                    seccomp_profile=client.V1SeccompProfile(type="RuntimeDefault"),
                ),
                resources=client.V1ResourceRequirements(
                    limits={"cpu": "1", "memory": "512Mi"},
                    requests={"cpu": "100m", "memory": "64Mi"},
                ),
                volume_mounts=[client.V1VolumeMount(name="tmp", mount_path="/tmp")],
            )],
            volumes=[client.V1Volume(
                name="tmp",
                # medium=Memory：tmpfs 式 emptyDir，Pod 删除即消失
                empty_dir=client.V1EmptyDirVolumeSource(medium="Memory", size_limit="64Mi"),
            )],
        ),
    )

    core.create_namespaced_pod(namespace, pod)
    print(f"[k8s] Pod {name} 已创建 (runtimeClass={runtime_class or 'default'})", file=sys.stderr)
    try:
        deadline = time.monotonic() + timeout + 30
        while time.monotonic() < deadline:
            status = core.read_namespaced_pod_status(name, namespace)
            if status.status.phase in ("Succeeded", "Failed"):
                logs = core.read_namespaced_pod_log(name, namespace)
                print(logs, end="" if logs.endswith("\n") else "\n")
                return 0 if status.status.phase == "Succeeded" else 1
            time.sleep(1)
        print("[k8s] 等待超时", file=sys.stderr)
        return 124
    finally:
        # grace=0：立即删除，不留优雅退出窗口
        core.delete_namespaced_pod(name, namespace,
                                   body=client.V1DeleteOptions(grace_period_seconds=0))
        print(f"[k8s] Pod {name} 已删除", file=sys.stderr)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="K8s 一次性硬化 Pod 沙箱")
    parser.add_argument("code", help="要运行的不可信 Python 代码")
    parser.add_argument("--namespace", default="default")
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--runtime-class", default=None, help="gvisor / kata（需集群已装）")
    parser.add_argument("--image", default="python:3.12-slim")
    args = parser.parse_args()
    sys.exit(run_sandboxed(args.code, namespace=args.namespace, timeout=args.timeout,
                           runtime_class=args.runtime_class, image=args.image))