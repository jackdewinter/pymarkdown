"""Generator module that creates a Markdown document with Arg[1] sections like:

```
## Section #

Paragraph # with some *emphasis* and `code`.",

```
"""

import sys

n = int(sys.argv[1])
out = ["# Large document", ""]
for i in range(n):
    out += [
        f"## Section {i}",
        "",
        f"Paragraph {i} with some *emphasis* and `code`.",
        "",
    ]
sys.stdout.write("\n".join(out))
