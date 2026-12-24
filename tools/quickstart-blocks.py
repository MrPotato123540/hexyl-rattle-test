#!/usr/bin/env python3
"""Writes each bash block of README.md's Quick start to quickstart/stepN.sh, N counting from 1.

Used by .github/workflows/quickstart.yml, so that the workflow runs the commands exactly as the
README gives them.
"""
import os
import re
import textwrap

text = open("README.md", encoding="utf-8").read()
start = text.index("## Quick start")
end = text.index("\n## ", start + 1)
blocks = re.findall(r"^( *)```bash\n(.*?)^\1```", text[start:end], re.S | re.M)
os.makedirs("quickstart", exist_ok=True)
for n, (indent, body) in enumerate(blocks, 1):
    with open(f"quickstart/step{n}.sh", "w", encoding="utf-8") as f:
        f.write(textwrap.dedent(body))
    print(f"step {n}:\n{textwrap.dedent(body)}")
