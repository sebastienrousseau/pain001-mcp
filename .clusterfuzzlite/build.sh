#!/bin/bash -eu
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau <sebastienrousseau@users.noreply.github.com>
# SPDX-License-Identifier: Apache-2.0 OR MIT
# ClusterFuzzLite build script: compile every fuzz/fuzz_*.py harness into $OUT.

pip3 install --require-hashes -r "$SRC/pain001-mcp/requirements/runtime.txt"
export PYTHONPATH="$SRC/pain001-mcp:${PYTHONPATH:-}"

for harness in "$SRC"/pain001-mcp/fuzz/fuzz_*.py; do
  name="$(basename "$harness" .py)"
  compile_python_fuzzer "$harness" \
    --collect-data pain001 \
    --paths "$SRC/pain001-mcp"
  if [ -d "$SRC/pain001-mcp/fuzz/corpus" ]; then
    zip -j "$OUT/${name}_seed_corpus.zip" "$SRC"/pain001-mcp/fuzz/corpus/*
  fi
done
