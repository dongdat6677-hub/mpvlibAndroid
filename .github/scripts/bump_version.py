#!/usr/bin/env python3
"""Pick a release version that is newer than the fork's and upstream's and not yet tagged."""
import os
import re
import subprocess

FILE = "app/build.gradle"
NAME = re.compile(r'^(version\s*=\s*")(\d+\.\d+\.\d+\.\d+)(")', re.M)
CODE = re.compile(r"^(\s*versionCode\s+)(\d+)", re.M)


def git(*args):
    return subprocess.check_output(["git", *args], text=True)


def parts(version):
    return [int(x) for x in version.split(".")]


text = open(FILE).read()
upstream = open(".github/upstream-base").read().strip()
upstream_text = git("show", f"{upstream}:{FILE}")
tags = set(git("tag", "--list", "v*").split())

released = [parts(t[1:]) for t in tags if re.fullmatch(r"v\d+\.\d+\.\d+\.\d+", t)]
current = max(released + [parts(NAME.search(text)[2])])
candidate = parts(NAME.search(upstream_text)[2])
if candidate <= current:
    candidate = current[:3] + [current[3] + 1]
version = ".".join(map(str, candidate))
code = max(int(CODE.search(text)[2]), int(CODE.search(upstream_text)[2])) + 1

text = NAME.sub(lambda m: m[1] + version + m[3], text, count=1)
text = CODE.sub(lambda m: m[1] + str(code), text, count=1)
open(FILE, "w").write(text)

print(f"version={version} versionCode={code}")
if os.environ.get("GITHUB_OUTPUT"):
    with open(os.environ["GITHUB_OUTPUT"], "a") as f:
        f.write(f"tag=v{version}\n")
