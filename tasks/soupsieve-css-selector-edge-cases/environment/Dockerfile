# Starting environment for the "Soup Sieve CSS selector edge cases" task.
#
# Base image, upstream commit and every Python package are pinned. Network is
# only needed while building the image; the task and the verifier run offline.
# The full (non-slim) Python image already ships git.
ARG BASE_IMAGE=python:3.12.16-bookworm
FROM ${BASE_IMAGE}

WORKDIR /workspace

# Beautiful Soup depends on soupsieve; it is installed without dependencies so
# that the only soupsieve in the image is the repository below.
COPY requirements.txt /workspace/requirements.txt
RUN pip install --no-cache-dir --no-deps -r /workspace/requirements.txt

# soupsieve at a pinned commit (15 December 2026).
ARG SOUPSIEVE_COMMIT=b2f5ad61d208fe13ac961146e26645777042595f
RUN git clone https://github.com/facelessuser/soupsieve.git /workspace/repo \
    && cd /workspace/repo \
    && git reset --hard "$SOUPSIEVE_COMMIT"

# Bring the repository to the starting state, then drop its git history so the
# solver cannot read the upstream commits that fixed these bugs. The changelog
# and the security notes describe the reverted fixes, so they are removed,
# together with CI and tool configuration directories.
COPY starting_state.patch /workspace/starting_state.patch
RUN cd /workspace/repo \
    && git apply /workspace/starting_state.patch \
    && rm -f SECURITY.md docs/src/markdown/about/changelog.md docs/src/markdown/about/security.md \
    && find . -mindepth 1 -maxdepth 1 -type d -name ".*" ! -name .git -exec rm -rf {} + \
    && rm -rf .git /workspace/starting_state.patch \
    && git init -q \
    && git -c user.name=task -c user.email=task@localhost add -A \
    && git -c user.name=task -c user.email=task@localhost commit -q -m "starting state"

RUN pip install --no-cache-dir --no-deps --no-build-isolation -e /workspace/repo \
    && python -c "import soupsieve; assert soupsieve.__file__.startswith('/workspace/repo'), soupsieve.__file__"

WORKDIR /workspace/repo
