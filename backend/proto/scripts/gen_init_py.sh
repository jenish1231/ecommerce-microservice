#!/usr/bin/env bash
# Generates __init__.py files for every package under src/gen/ecommerce.
# - Leaf packages containing *_pb2.py / *_pb2_grpc.py get wildcard imports.
# - Intermediate packages get an empty __init__.py (created if absent).

set -euo pipefail

GEN_DIR="${1:-src/gen/ecommerce}"

if [ ! -d "$GEN_DIR" ]; then
  echo "Error: directory '$GEN_DIR' not found. Run from repo root." >&2
  exit 1
fi

find "$GEN_DIR" -type d | sort | while read -r dir; do
  init_file="$dir/__init__.py"

  # Collect *_pb2.py files (exclude *_pb2_grpc.py)
  pb2_modules=()
  for f in "$dir"/*_pb2.py; do
    [ -f "$f" ] || continue
    pb2_modules+=("$(basename "$f" .py)")
  done

  # Collect *_pb2_grpc.py files
  grpc_modules=()
  for f in "$dir"/*_pb2_grpc.py; do
    [ -f "$f" ] || continue
    grpc_modules+=("$(basename "$f" .py)")
  done

  if [ "${#pb2_modules[@]}" -eq 0 ] && [ "${#grpc_modules[@]}" -eq 0 ]; then
    if [ ! -f "$init_file" ]; then
      touch "$init_file"
      echo "Created  (empty): $init_file"
    fi
  else
    {
      for module in "${pb2_modules[@]}"; do
        echo "from .${module} import *"
      done
      for module in "${grpc_modules[@]}"; do
        echo "from .${module} import *"
      done
    } > "$init_file"
    echo "Updated         : $init_file"
  fi
done

echo "Done."
