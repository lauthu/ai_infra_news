#!/usr/bin/env bash
# Keep the scheduler away from personal work, the working index and local inbox files.
set -euo pipefail
project=$(cd "$(dirname "$0")/.." && pwd -P)
name=$(git -C "$project" config --local --get user.name)
email=$(git -C "$project" config --local --get user.email)
if [[ -z "$name" || "$email" != ?*@users.noreply.github.com ]]; then
  echo 'Set a repository-local name and GitHub noreply address for public editions.' >&2
  exit 1
fi
run=$(mktemp -d)
git clone -q --depth=1 --single-branch --branch main git@github.com:lauthu/ai_infra_news.git "$run/news"
git -C "$run/news" config --local user.name "$name"
git -C "$run/news" config --local user.email "$email"
printf '%s\n' "$run/news"
