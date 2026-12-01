from loom_cli.agent.tools.read_file_tool import read_file
from loom_cli.agent.tools.write_file_tool import write_file


TOOL_REGISTER = {
    "read_file": read_file,
    "write_file": write_file
}