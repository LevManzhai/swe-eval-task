# Starting environment for the "Python-Markdown extensions edge cases" task.
#
# Base image, upstream commit and every Python package are pinned. Network is
# only needed while building the image; the task and the verifier run offline.
# The full (non-slim) Python image already ships git.
ARG BASE_IMAGE=python:3.12.16-bookworm
FROM ${BASE_IMAGE}

WORKDIR /workspace

COPY requirements.txt /workspace/requirements.txt
RUN pip install --no-cache-dir --no-deps -r /workspace/requirements.txt

# Python-Markdown at a pinned commit (30 November 2026, 3.11.4 plus three fixes).
ARG MARKDOWN_COMMIT=3d2c99c929823dd87b2862f5320a7ac129e8fc9b
RUN git clone https://github.com/Python-Markdown/markdown.git /workspace/repo \
    && cd /workspace/repo \
    && git reset --hard "$MARKDOWN_COMMIT"

# Bring the repository to the starting state, then drop its git history so the
# solver cannot read the upstream commits that fixed these bugs. Markdown files
# at the repository root other than the README and the licence are contributor
# and install guidance and are removed.
COPY starting_state.patch /workspace/starting_state.patch
RUN cd /workspace/repo \
    && git apply /workspace/starting_state.patch \
    && find . -maxdepth 1 -name '*.md' ! -name README.md ! -name LICENSE.md -delete \
    && rm -rf .git /workspace/starting_state.patch \
    && git init -q \
    && git -c user.name=task -c user.email=task@localhost add -A \
    && git -c user.name=task -c user.email=task@localhost commit -q -m "starting state"

RUN pip install --no-cache-dir --no-deps --no-build-isolation -e /workspace/repo \
    && python -c "import markdown; assert markdown.__file__.startswith('/workspace/repo'), markdown.__file__" \
    && test -z "$(find / -path /proc -prune -o -type d -name markdown -path '*site-packages*' -print 2>/dev/null)"

WORKDIR /workspace/repo
