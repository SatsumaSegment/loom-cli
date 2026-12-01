from pathlib import Path
import os



def get_file_tree(project) -> str:
    tree = {}
    for root, dirs, files in os.walk(project.path):
        tree[root] = {"directories": [dir for dir in dirs],
                      "files": [f for f in files]}
    return str(tree)