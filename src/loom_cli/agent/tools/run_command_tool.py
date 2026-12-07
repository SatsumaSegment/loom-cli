import subprocess
from pathlib import Path

WHITELIST_COMMANDS = (
    "ls",
    "pwd",
    "grep",
    "touch",
    "mkdir"
)


def run_command(project_path: Path, command: list[str], allow_network: bool = True) -> str:
    if not command or not isinstance(command, list) or not all(isinstance(item, str) for item in command):
        return "error: argument command must be a valid list of strings."
    try:
        exe = Path(command[0]).name
        if exe not in WHITELIST_COMMANDS:
            return f"stdout: \nstderr: \nwarn: command: `{exe}` is not allowed."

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

        cmd.extend(command)

        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30, check=False)

        return f"stdout: {proc.stdout}\nstderr: {proc.stderr}\nwarn: "
    except Exception as e:
        return f"error: failed to run command: {e}."
