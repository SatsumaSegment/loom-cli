# Loom CLI

Loom CLI is a coding harness built specifically for local models. It's also under development - feel free to add to it but I wouldn't use it for anything real yet.


## How to Run

**Get Bubblewrap**

Lets the agent run shell commands inside a lightweight Linux sandbox on Debian/Ubuntu.

```bash
sudo apt update && sudo apt install -y bubblewrap
bwrap --version
```


**Install Loom CLI**

```bash
pip install -e .
```


**Run Loom CLI**

Use `loom` to run in you CWD

OR
 
```bash
loom --workspace <path/to/your/workspace>
```