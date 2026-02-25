from __future__ import annotations

import subprocess


def inject_latency(interface: str, latency_ms: int, duration_seconds: int) -> None:
    subprocess.run(
        [
            "sudo",
            "tc",
            "qdisc",
            "add",
            "dev",
            interface,
            "root",
            "netem",
            "delay",
            f"{latency_ms}ms",
        ],
        check=True,
    )

    subprocess.run(["sleep", str(duration_seconds)], check=True)


def clear_latency(interface: str) -> None:
    subprocess.run(
        ["sudo", "tc", "qdisc", "del", "dev", interface, "root"],
        check=True,
    )

