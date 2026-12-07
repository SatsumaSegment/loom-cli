import subprocess
from pathlib import Path

WHITELIST_COMMANDS = (
    "ls",
    "pwd",
    "grep",
    "touch",
    "mkdir"`
)


def run_command(project_path: Path, command: list[str], allow_network: bool = True) -> str:
    workspace = str(project_path)
    home = str(Path.home())

    cmd = [ 
        "bwrap",
        "--ro-bind", "/", "/",
        "--tmpfs", home,
        "--bind", workspace, workspace,
        "--tmpfs", "/tmp",
        "--dev", "/dev",
        "--proc", "/proc",
        "--chdir", workspace,
        "--die-with-parent",
    ]

    if not allow_network:
        cmd.append("--unshare-net")

    cmd.append("--")

    warn = ""
    for c in command:
        if not c.startswith(WHITELIST_COMMANDS):
            cmd.append(c)
        else:
            warn += f"command: `{c.split(' ')[0]}` is not allowed. "

    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30, check=False)

    return f"stdout: {proc.stdout}\nstderr: {proc.stderr}\nwarn: {warn}"
