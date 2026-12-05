# A throwaway Linux machine for one evaluation build. evals/run_builds.py starts one container per build, mounts
# only that build's work/ folder, and removes the container when the build ends.
#
# Build (the Claude Code version is pinned so every build in a batch runs the same one; match it to `claude --version`):
#   docker build -t wcwd-builder --build-arg CLAUDE_CODE_VERSION=2.1.332 evals/docker
#
# What a builder gets: Bash, Python 3 with Playwright and Chromium (so the skill's scripts/check_site.py runs),
# Node.js, git, and internet access. What it does not get: your files, your ~/.claude (no CLAUDE.md, user skills,
# plugins, or MCP servers), or this repository.
FROM mcr.microsoft.com/playwright/python:v1.65.2-noble

ARG CLAUDE_CODE_VERSION=2.1.332

RUN apt-get update \
 && apt-get install -y --no-install-recommends nodejs python3-pip ca-certificates \
 && rm -rf /var/lib/apt/lists/* \
 && python3 -m pip install --no-cache-dir --break-system-packages playwright==1.65.2

USER pwuser
ENV HOME=/home/pwuser PATH=/home/pwuser/.local/bin:$PATH
RUN curl -fsSL https://claude.ai/install.sh | bash -s "${CLAUDE_CODE_VERSION}" \
 && claude --version

WORKDIR /work
