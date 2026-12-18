# Starting environment for the "backrefs regex preprocessor edge cases" task.
#
# Base image, upstream commit and every Python package are pinned. Network is
# only needed while building the image; the task and the verifier run offline.
# The full (non-slim) Python image already ships git.
ARG BASE_IMAGE=python:3.12.16-bookworm
FROM ${BASE_IMAGE}

WORKDIR /workspace

COPY requirements.txt /workspace/requirements.txt
RUN pip install --no-cache-dir --no-deps -r /workspace/requirements.txt

# backrefs at a pinned commit (16 December 2026).
ARG BACKREFS_COMMIT=d365131d62de0cec650d9bf340a8011cbfe7b662
RUN git clone https://github.com/facelessuser/backrefs.git /workspace/repo \
    && cd /workspace/repo \
    && git reset --hard "$BACKREFS_COMMIT"

# Bring the repository to the starting state, then drop its git history so the
# solver cannot read the upstream commits that fixed these bugs. The changelog
# and the security notes describe the reverted fixes, so they are removed,
# together with CI and tool configuration directories.
COPY starting_state.patch /workspace/starting_state.patch
RUN cd /workspace/repo \
    && git apply /workspace/starting_state.patch \
    && rm -f SECURITY.md docs/src/markdown/about/changelog.md \
    && find . -mindepth 1 -maxdepth 1 -type d -name ".*" ! -name .git -exec rm -rf {} + \
    && rm -rf .git /workspace/starting_state.patch \
    && git init -q \
    && git -c user.name=task -c user.email=task@localhost add -A \
    && git -c user.name=task -c user.email=task@localhost commit -q -m "starting state"

# The Unicode property tables in backrefs/uniprops/unidata are generated from
# tools/unipropgen.py and the bundled Unicode data (no network needed).
RUN pip install --no-cache-dir --no-deps --no-build-isolation -e /workspace/repo \
    && cd /workspace/repo \
    && python -c "import hatch_build; hatch_build.generate_unicode_table()" > /dev/null \
    && python -c "import backrefs; assert backrefs.__file__.startswith('/workspace/repo'), backrefs.__file__"

WORKDIR /workspace/repo
