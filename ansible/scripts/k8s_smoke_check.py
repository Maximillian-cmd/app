#!/usr/bin/env python3
import subprocess
import sys

KUBECONFIG = "/etc/kubernetes/admin.conf"
IMAGE = "busybox:1.36"
IP = "8.8.8.8"
POD = "k8s-egress-test"


def run(command):
    print("\n$ " + " ".join(command))
    return subprocess.run(command).returncode


def kubectl(args):
    return run(["kubectl", f"--kubeconfig={KUBECONFIG}", *args])


def main():
    checks = [
        ["cluster-info"],
        ["get", "nodes", "-o", "wide"],
        ["get", "pods", "-A"],
    ]

    for check in checks:
        code = kubectl(check)
        if code != 0:
            return code

    kubectl(["delete", "pod", POD, "--ignore-not-found=true"])

    return kubectl([
        "run", POD,
        f"--image={IMAGE}",
        "--restart=Never",
        "--rm",
        "-i",
        "--command", "--",
        "sh", "-c", f"ping -c 3 {IP}",
    ])


if __name__ == "__main__":
    sys.exit(main())