#!/bin/bash
# PostToolUse hook for Edit|Write: run `claude plugin validate --strict` when a file
# under .claude-plugin/ or a SKILL.md changes.
# --no-strict: fail on errors only (client repos carry fields we don't control).
# Optional dir: act only on files under it.
strict="--strict"
if [ "${1:-}" = "--no-strict" ]; then strict=""; shift; fi
file="$(jq -r '.tool_input.file_path // empty')"
[ -z "$file" ] && exit 0

if [ -n "${1:-}" ]; then
  only="${1%/}"
  case "$file" in "$only"/*) ;; *) exit 0 ;; esac
fi

case "$file" in
  */.claude-plugin/*|*/SKILL.md) ;;
  *) exit 0 ;;
esac

dir="$(dirname "$file")"
[ -d "$dir" ] || exit 0
root="$(git -C "$dir" rev-parse --show-toplevel 2>/dev/null || echo /)"

target="$root"
[ "$root" = / ] && target="$dir"
d="$dir"
while :; do
  if [ -d "$d/.claude-plugin" ]; then target="$d"; break; fi
  [ "$d" = "$root" ] || [ "$d" = "/" ] && break
  d="$(dirname "$d")"
done

if ! out="$(claude plugin validate "$target" $strict 2>&1)"; then
  echo "claude plugin validate $target $strict failed:" >&2
  echo "$out" >&2
  exit 2
fi
exit 0
