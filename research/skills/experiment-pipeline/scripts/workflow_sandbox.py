"""Linux-only execution boundary for unattended jobs. No fallback to a host shell."""
from pathlib import Path
import os
import shutil
import sys

from workflow_state import local, require


def base_command():
    binary = shutil.which("bwrap")
    require(sys.platform == "linux" and binary, "unattended execution requires Linux bubblewrap")
    cmd = [binary, "--die-with-parent", "--new-session", "--unshare-all", "--clearenv",
           "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp", "--dir", "/tmp/home",
           "--setenv", "HOME", "/tmp/home", "--setenv", "PATH", "/usr/bin:/bin",
           "--setenv", "LANG", "C.UTF-8", "--setenv", "PYTHONDONTWRITEBYTECODE", "1",
           "--setenv", "PYTHONNOUSERSITE", "1"]
    for name in ("/usr", "/bin", "/lib", "/lib64", "/etc/ld.so.cache", "/etc/fonts", "/var/lib/texmf",
                 "/etc/texmf", "/var/cache/fontconfig"):
        if Path(name).exists():
            cmd += ["--ro-bind", name, name]
    for name in sorted({sys.prefix, sys.base_prefix}):
        path = Path(name).resolve()
        if not str(path).startswith("/usr/") and path != Path("/usr"):
            require(len(path.parts) > 2 and path != Path.home(), "use a dedicated Python installation")
            cmd += ["--ro-bind", name, name]
    return cmd


def isolate(root, batch, job, args, output):
    cmd = base_command()
    if batch["gpu"]:
        gpu = int(os.environ["CUDA_VISIBLE_DEVICES"])
        for name in ("nvidiactl", "nvidia-uvm", "nvidia-uvm-tools", f"nvidia{gpu}"):
            node = "/dev/" + name
            if Path(node).exists():
                cmd += ["--dev-bind", node, node]
        cmd += ["--ro-bind", "/sys", "/sys", "--setenv", "CUDA_VISIBLE_DEVICES", str(gpu)]
    source = local(root, batch["snapshot"]["path"])
    for ref in [batch["data"], *job.get("inputs", [])]:
        name = str(local(root, ref["path"]))
        cmd += ["--ro-bind", name, name]
    out = local(root, output)
    args.product_dir = out / "products"
    args.child_env = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"}
    args.runtime_command = cmd + ["--ro-bind", str(source), str(source), "--chdir", str(source),
                                  "--bind", str(args.product_dir), str(out), "--", *args.command]
