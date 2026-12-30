#!/usr/bin/env bash
# Install the claude-transcribe plugin (github.com/alicicek/claude-transcribe) on a Linux/cloud machine.
#
# The plugin's own installer needs Homebrew, and its model comes from a host that sandboxes often block.
# So this puts a small `whisper` command where the plugin looks for it. It runs the Whisper "small" model
# that tools/setup_asr.sh already installed. On a Mac, skip this file: the plugin sets itself up.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
[[ "$(uname)" == Linux ]] || { echo "Mac: just install the plugin, it sets itself up"; exit 0; }

[[ -f "${CLIP_COACH_ASR_MODEL:-$HOME/.cache/clip-coach/whisper-small-ct2}/model.bin" ]] || bash "$HERE/setup_asr.sh"
command -v yt-dlp >/dev/null || pip install -q yt-dlp

BIN="$HOME/.local/share/claude-transcribe/whisper-venv/bin"
mkdir -p "$BIN"
printf '#!/usr/bin/env bash\nexec python3 "%s/whisper_cli.py" "$@"\n' "$HERE" > "$BIN/whisper"
chmod +x "$BIN/whisper"
touch "$HOME/.local/share/claude-transcribe/.deps-installed"

if command -v claude >/dev/null && ! claude plugin list 2>/dev/null | grep -q claude-transcribe@; then
  claude plugin marketplace add alicicek/claude-transcribe
  claude plugin install claude-transcribe@alicicek-marketplace
fi
echo "claude-transcribe ready"
