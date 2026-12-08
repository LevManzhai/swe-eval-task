# Starting environment for the "pyparsing edge cases" task.
#
# Base image, upstream commit and every Python package are pinned. Network is
# only needed while building the image; the task and the verifier run offline.
# The full (non-slim) Python image already ships git.
ARG BASE_IMAGE=python:3.12.16-bookworm
FROM ${BASE_IMAGE}

WORKDIR /workspace

COPY requirements.txt /workspace/requirements.txt
RUN pip install --no-cache-dir --no-deps -r /workspace/requirements.txt

# pyparsing at a pinned commit (1 December 2026, 3.3.3 in development).
ARG PYPARSING_COMMIT=2b41a32f2e9a3ee322d44d65b415547a2e64b569
RUN git clone https://github.com/pyparsing/pyparsing.git /workspace/repo \
    && cd /workspace/repo \
    && git reset --hard "$PYPARSING_COMMIT"

# Bring the repository to the starting state, then drop its git history so the
# solver cannot read the upstream commits that fixed these bugs. Markdown files
# at the repository root other than the README are contributor and
# build guidance and are removed.
COPY starting_state.patch /workspace/starting_state.patch
RUN cd /workspace/repo \
    && git apply /workspace/starting_state.patch \
    && find . -maxdepth 1 -name '*.md' ! -name README.md -delete \
    && rm -rf .git /workspace/starting_state.patch \
    && git init -q \
    && git -c user.name=task -c user.email=task@localhost add -A \
    && git -c user.name=task -c user.email=task@localhost commit -q -m "starting state"

RUN pip install --no-cache-dir --no-deps --no-build-isolation -e /workspace/repo \
    && python -c "import pyparsing; assert pyparsing.__file__.startswith('/workspace/repo'), pyparsing.__file__" \
    && test -z "$(find / -path /proc -prune -o -type d -name pyparsing -print 2>/dev/null | grep -v '^/workspace/repo')"

WORKDIR /workspace/repo
