# Starting environment for the "Babel CLDR and gettext edge cases" task.
#
# Base image, upstream commit and every Python package are pinned. Network is
# only needed while building the image; the task and the verifier run offline.
# The full (non-slim) Python image already ships git.
ARG BASE_IMAGE=python:3.12.16-bookworm
FROM ${BASE_IMAGE}

WORKDIR /workspace

COPY requirements.txt /workspace/requirements.txt
RUN pip install --no-cache-dir --no-deps -r /workspace/requirements.txt

# Babel at a pinned commit (29 November 2026, a few commits after 2.19.0).
ARG BABEL_COMMIT=dbba351b386a33dc7e5640904c8cb03c3405cb3b
RUN git clone https://github.com/python-babel/babel.git /workspace/repo \
    && cd /workspace/repo \
    && git reset --hard "$BABEL_COMMIT"

# Bring the repository to the starting state, then drop its git history so the
# solver cannot read the upstream commits that fixed these bugs. Markdown files
# at the repository root other than the README are contributor guidance and
# are removed.
COPY starting_state.patch /workspace/starting_state.patch
RUN cd /workspace/repo \
    && git apply /workspace/starting_state.patch \
    && find . -maxdepth 1 -name '*.md' ! -name README.md -delete \
    && rm -rf .git /workspace/starting_state.patch \
    && git init -q \
    && git -c user.name=task -c user.email=task@localhost add -A \
    && git -c user.name=task -c user.email=task@localhost commit -q -m "starting state"

# Babel's locale data (babel/global.dat and babel/locale-data/*.dat) is
# generated from CLDR by scripts/import_cldr.py and is not in git. unicode.org
# is not reachable from every build machine, so the data is taken from the
# Babel 2.19.0 wheel, which was built from the same CLDR release with the same
# import script (unchanged since the v2.19.0 tag). Only the .dat files are
# kept; the wheel's Python code is discarded. The data files are git-ignored.
ARG BABEL_WHEEL_SHA256=6d49734aed1d595b2c065d012174df8c83964692f26fc461702281634dd7555b
RUN cd /tmp \
    && pip download --no-cache-dir --no-deps babel==2.19.0 -d /tmp/wheel \
    && echo "$BABEL_WHEEL_SHA256  /tmp/wheel/babel-2.19.0-py3-none-any.whl" | sha256sum -c - \
    && python -c "import zipfile; z = zipfile.ZipFile('/tmp/wheel/babel-2.19.0-py3-none-any.whl'); [z.extract(n, '/tmp/dat') for n in z.namelist() if n.endswith('.dat')]" \
    && cp /tmp/dat/babel/global.dat /workspace/repo/babel/ \
    && mkdir -p /workspace/repo/babel/locale-data \
    && cp /tmp/dat/babel/locale-data/*.dat /workspace/repo/babel/locale-data/ \
    && rm -rf /tmp/wheel /tmp/dat \
    && cd /workspace/repo && test -z "$(git status --porcelain)"

RUN pip install --no-cache-dir --no-deps --no-build-isolation -e /workspace/repo \
    && python -c "import babel; assert babel.__file__.startswith('/workspace/repo'), babel.__file__" \
    && test -z "$(find / -path /proc -prune -o -type d -name babel -print 2>/dev/null | grep -v '^/workspace/repo')"

WORKDIR /workspace/repo
