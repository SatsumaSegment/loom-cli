import os
from pathlib import Path



def get_file_tree(project_path: Path) -> str:
    tree = {}
    for root, dirs, files in os.walk(project_path):
        tree[root] = {"directories": [dir for dir in dirs],
                      "files": [f for f in files]}
    return str(tree)