#!/usr/bin/env bash
# Start the editor's inference process on a GitHub-hosted Ubuntu x64 runner.
set -euo pipefail

model_dir="${RUNNER_TEMP:?}/news-model"
mkdir -p "$model_dir"
cd "$model_dir"

fetch_verified() {
  local filename="$1" url="$2" sha="$3"
  if [[ -f "$filename" ]] && echo "$sha  $filename" | sha256sum --check --status; then
    return
  fi
  curl --fail --location --silent --show-error --retry 2 --retry-delay 2 \
    --connect-timeout 15 --max-time 150 --output "$filename.part" "$url"
  echo "$sha  $filename.part" | sha256sum --check --status
  mv -- "$filename.part" "$filename"
}

fetch_verified llama.tar.gz \
  https://github.com/ggml-org/llama.cpp/releases/download/b9000/llama-b9000-bin-ubuntu-x64.tar.gz \
  4cd8ffbb0425c49c50b56ff6b3d0a9add9ad1ae469611b9edd038e20d6cdab36
fetch_verified model.gguf \
  https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/91cad51170dc346986eccefdc2dd33a9da36ead9/qwen2.5-1.5b-instruct-q4_k_m.gguf \
  6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e

tar --extract --gzip --file llama.tar.gz
bin="$model_dir/llama-b9000"
env -i PATH="$PATH" HOME="$model_dir" LD_LIBRARY_PATH="$bin" \
  "$bin/llama-server" --model "$model_dir/model.gguf" --alias local --host 127.0.0.1 \
  --port 8080 --ctx-size 4096 --parallel 1 --threads "$(nproc)" \
  </dev/null >server.log 2>&1 &
server_pid=$!
for ((attempt=0; attempt<60; attempt++)); do
  if curl --fail --silent --max-time 2 http://127.0.0.1:8080/health >/dev/null; then
    echo 'NEWS_MODEL_URL=http://127.0.0.1:8080/v1/chat/completions' >> "${GITHUB_ENV:?}"
    echo "The English editor is ready on the runner."
    exit 0
  fi
  if ! kill -0 "$server_pid" 2>/dev/null; then
    tail -30 server.log >&2
    exit 1
  fi
  sleep 1
done
kill "$server_pid" || true
echo "Model startup timed out" >&2
exit 1
