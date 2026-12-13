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
  # This function also runs in an if condition, where Bash disables errexit.
  curl --fail --location --silent --show-error --retry 1 --retry-delay 2 \
    --connect-timeout 15 --max-time 240 --output "$filename.part" "$url" || return 1
  echo "$sha  $filename.part" | sha256sum --check --quiet || return 1
  mv -- "$filename.part" "$filename"
}

start_editor() {
  local filename="$1" context="$2" server_pid attempt
  shift 2
  env -i PATH="$PATH" HOME="$model_dir" LD_LIBRARY_PATH="$bin" \
    "$bin/llama-server" --model "$model_dir/$filename" --alias local --host 127.0.0.1 \
    --port 8080 --ctx-size "$context" --parallel 1 --threads "$(nproc)" "$@" \
    </dev/null >server.log 2>&1 &
  server_pid=$!
  for ((attempt=0; attempt<60; attempt++)); do
    sleep 1
    if ! kill -0 "$server_pid" 2>/dev/null; then
      tail -30 server.log >&2
      return 1
    fi
    if curl --fail --silent --max-time 2 http://127.0.0.1:8080/health >/dev/null; then
      return 0
    fi
  done
  kill "$server_pid" || true
  wait "$server_pid" || true
  echo "Model startup timed out" >&2
  return 1
}

fetch_verified llama.tar.gz \
  https://github.com/ggml-org/llama.cpp/releases/download/b9000/llama-b9000-bin-ubuntu-x64.tar.gz \
  4cd8ffbb0425c49c50b56ff6b3d0a9add9ad1ae469611b9edd038e20d6cdab36
tar --extract --gzip --file llama.tar.gz
bin="$model_dir/llama-b9000"

# Use text weights only. The default 8 GiB prompt cache is excessive for
# unrelated sources on a 16 GiB runner.
if fetch_verified qwen35.gguf \
    https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/resolve/e87f176479d0855a907a41277aca2f8ee7a09523/Qwen3.5-4B-Q4_K_M.gguf \
    00fe7986ff5f6b463e62455821146049db6f9313603938a70800d1fb69ef11a4 &&
    start_editor qwen35.gguf 16384 --jinja --reasoning off --cache-ram 512; then
  model_name=Qwen3.5-4B-Q4_K_M
  echo 'NEWS_DEEP_MODEL=1' >> "${GITHUB_ENV:?}"
else
  echo "::warning::Qwen3.5-4B unavailable. Trying the smaller English editor."
  fetch_verified qwen25.gguf \
    https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/91cad51170dc346986eccefdc2dd33a9da36ead9/qwen2.5-1.5b-instruct-q4_k_m.gguf \
    6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e
  start_editor qwen25.gguf 4096
  model_name=Qwen2.5-1.5B-Instruct-Q4_K_M
fi
echo "NEWS_MODEL_NAME=$model_name" >> "${GITHUB_ENV:?}"
echo 'NEWS_MODEL_URL=http://127.0.0.1:8080/v1/chat/completions' >> "$GITHUB_ENV"
echo "The English editor is ready on the runner with $model_name."
