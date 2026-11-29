# Starting environment for the "wcwidth terminal edge cases" task.
#
# Base image, upstream commit and every Python package are pinned. Network is
# only needed while building the image; the task and the verifier run offline.
# The full (non-slim) Python image already ships git.
ARG BASE_IMAGE=python:3.12.16-bookworm
FROM ${BASE_IMAGE}

WORKDIR /workspace

COPY requirements.txt /workspace/requirements.txt
RUN pip install --no-cache-dir --no-deps -r /workspace/requirements.txt

# wcwidth at a pinned commit (21 November 2026, 0.9.5 unreleased).
ARG WCWIDTH_COMMIT=9991855736721e0bf722c76ca843bc32e63c5561
RUN git clone https://github.com/jquast/wcwidth.git /workspace/repo \
    && cd /workspace/repo \
    && git reset --hard "$WCWIDTH_COMMIT"

# Bring the repository to the starting state, then drop its git history so the
# solver cannot read the upstream commits that fixed these bugs.
#
# The task is about the pure-Python package. The optional C extension and the
# C11 port it wraps (libwcwidth/) are a second implementation that already has
# some of these fixes, so both are removed; the package falls back to Python
# when the extension is missing, as it does on PyPy. The ucs-detect submodule
# is not checked out.
COPY starting_state.patch /workspace/starting_state.patch
RUN cd /workspace/repo \
    && git apply /workspace/starting_state.patch \
    && rm -rf libwcwidth ucs-detect .gitmodules wcwidth/_wcwidth_c.c wcwidth/_wcwidth_c.pyi docs/libwcwidth.rst docs/api_c.rst \
    && find . -maxdepth 1 -name '*.md' ! -name README.md -delete \
    && rm -rf .git /workspace/starting_state.patch \
    && git init -q \
    && git -c user.name=task -c user.email=task@localhost add -A \
    && git -c user.name=task -c user.email=task@localhost commit -q -m "starting state"

# Pure-Python install; WCWIDTH_PYTHON=1 tells the test suite to expect the
# Python implementation, and tox.ini sets the other variables. pytest has
# its own small _pytest/_io/wcwidth.py helper, unrelated to this package.
ENV WCWIDTH_NO_EXTENSION=1 WCWIDTH_PYTHON=1 TERM= TERM_PROGRAM= WCWIDTH_ENABLE_ASSERTS=1
RUN pip install --no-cache-dir --no-deps --no-build-isolation -e /workspace/repo \
    && python -c "import wcwidth; assert wcwidth.__file__.startswith('/workspace/repo'), wcwidth.__file__; assert not wcwidth.HAS_C_EXTENSION" \
    && test -z "$(find / -path /proc -prune -o \( -type d -name wcwidth -o -name 'wcwidth*.py' \) -print 2>/dev/null | grep -v '^/workspace/repo' | grep -v '/_pytest/_io/wcwidth.py$')"

WORKDIR /workspace/repo
