# Starting environment for the "chardet markup sniffing edge cases" task.
#
# Base image, upstream commit and every Python package are pinned. Network is
# only needed while building the image; the task and the verifier run offline.
# The full (non-slim) Python image already ships git.
ARG BASE_IMAGE=python:3.12.16-bookworm
FROM ${BASE_IMAGE}

WORKDIR /workspace

COPY requirements.txt /workspace/requirements.txt
RUN pip install --no-cache-dir --no-deps -r /workspace/requirements.txt

# chardet at a pinned commit (4 December 2026, 7.x in development).
ARG CHARDET_COMMIT=2aa912f79680e3d9d27d9020a14a7bd50b27442c
RUN git clone https://github.com/chardet/chardet.git /workspace/repo \
    && cd /workspace/repo \
    && git reset --hard "$CHARDET_COMMIT"

# Bring the repository to the starting state, then drop its git history so the
# solver cannot read the upstream commits that fixed these bugs. Markdown files
# at the repository root other than the README are contributor and
# contributor-tool guidance and are removed; so is docs/changelog.rst, whose
# unreleased section describes the reverted fixes.
COPY starting_state.patch /workspace/starting_state.patch
RUN cd /workspace/repo \
    && git apply /workspace/starting_state.patch \
    && find . -maxdepth 1 -name '*.md' ! -name README.md -delete \
    && rm -f docs/changelog.rst \
    && rm -rf .git /workspace/starting_state.patch \
    && git init -q \
    && git -c user.name=task -c user.email=task@localhost add -A \
    && git -c user.name=task -c user.email=task@localhost commit -q -m "starting state"

# Pure-Python editable install (the optional Cython and mypyc build hooks are
# off by default). The version comes from git tags, which the fresh history
# doesn't have, so it is given explicitly.
ENV SETUPTOOLS_SCM_PRETEND_VERSION=7.4.0.dev0
RUN pip install --no-cache-dir --no-deps --no-build-isolation -e /workspace/repo \
    && python -c "import chardet; assert chardet.__file__.startswith('/workspace/repo'), chardet.__file__" \
    && test -z "$(find / -path /proc -prune -o -type d -name chardet -print 2>/dev/null | grep -v '^/workspace/repo' | grep -v '/_vendor/chardet$')"

WORKDIR /workspace/repo
