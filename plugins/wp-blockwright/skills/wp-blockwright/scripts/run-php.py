#!/usr/bin/env python3
"""Run a PHP file on a WordPress site through the Novamira CLI.

  run-php.py --site <profile> "<what it does>" <file.php> [--attention 0-10]

The file is ordinary PHP; whatever it returns is printed as JSON. The summary and attention level
are what the owner sees under Novamira's AI Activity (0 = only reads, 10 = look closely). The site
can also come from the NOVAMIRA_SITE environment variable.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("summary")
ap.add_argument("file", type=Path)
ap.add_argument("--site", default=os.environ.get("NOVAMIRA_SITE"))
ap.add_argument("--attention", type=int, default=3, choices=range(11), metavar="0-10")
args = ap.parse_args()
if not args.site:
    ap.error("name the site: --site <profile> (see AGENTS.md)")

# execute-php takes code without the opening tag.
code = re.sub(r"\A\s*<\?php\b", "", args.file.read_text(encoding="utf-8")).strip()
call = {"code": code, "novamira_review": {"attention": args.attention, "summary": args.summary}}

fd, path = tempfile.mkstemp(suffix=".json")
try:
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(call, f)
    done = subprocess.run(
        ["novamira", "--site", args.site, "run", "novamira/execute-php",
         "--input", "@" + path, "--yes", "--json", "--timeout", "120000"],
        capture_output=True, text=True)
finally:
    os.unlink(path)

print(done.stdout or done.stderr)
sys.exit(done.returncode)
