#!/usr/bin/env bash
# Install everything handmade-motion uses. Safe to re-run.
set -euo pipefail
cd "$(dirname "$0")/.."
need() { command -v "$1" >/dev/null || { echo "missing: $1 ($2)"; exit 1; }; }
need node "brew install node"; need ffmpeg "brew install ffmpeg"; need uv "brew install uv"; need git "xcode-select --install"
[ -x "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" ] || echo "note: Remotion renders with Google Chrome; install it or set REMOTION_BROWSER"

echo "== agent skills (pinned in skills-lock.json)"
npx -y skills@1.9.1 experimental_install --agent claude-code
claude plugin list 2>/dev/null | grep -q unslop || echo "note: unslop is a global plugin: claude plugin install unslop --marketplace heydamir/unslop"

echo "== npm: remotion, lottie, three, hyperframes"
npm install --no-fund --no-audit

echo "== rembg"
uv venv -q -p 3.12 --allow-existing
uv pip install -q "rembg[cpu,cli]==2.0.88"

echo "== narration and painting (models download on first use)"
# torch 2.16 removed torch.jit.script, which Kokoro's text front end still uses
uv pip install -q "torch==2.15.0" "spacy==3.8.18" "kokoro==0.9.4" "faster-whisper==1.2.1" "soundfile==0.14.0" "scipy==1.18.1" "mflux==0.24.0" \
  "en-core-web-sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl"

echo "== Real-ESRGAN (ncnn build, Metal via MoltenVK)"
if [ ! -x tools/realesrgan/realesrgan-ncnn-vulkan ]; then
  tmp=$(mktemp -d)
  curl -sL -o "$tmp/z.zip" https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesrgan-ncnn-vulkan-20220424-macos.zip
  mkdir -p tools/realesrgan && unzip -q -o "$tmp/z.zip" -d tools/realesrgan && rm -rf "$tmp"
  rm -f tools/realesrgan/*.jpg tools/realesrgan/*.mp4
  xattr -dr com.apple.quarantine tools/realesrgan 2>/dev/null || true
  chmod +x tools/realesrgan/realesrgan-ncnn-vulkan
fi

# the project Python: macOS ships 3.9, which has no tomllib
pin() { .venv/bin/python -c "import tomllib,sys;d=tomllib.load(open('crew.toml','rb'));print(d[sys.argv[1]][sys.argv[2]]['ref'])" "$1" "$2"; }
clone() { # repo dest ref
  [ -d "$2/.git" ] || git clone -q --filter=blob:none "https://github.com/$1" "$2"
  git -C "$2" fetch -q --depth 1 origin "$3" 2>/dev/null || git -C "$2" fetch -q origin
  git -C "$2" -c advice.detachedHead=false checkout -q "$3" 2>/dev/null || git -C "$2" -c advice.detachedHead=false checkout -q FETCH_HEAD
}

echo "== ComfyUI (PyTorch on Apple GPU)"
clone Comfy-Org/ComfyUI vendor/ComfyUI "$(pin style comfyui)"
(cd vendor/ComfyUI && uv venv -q -p 3.12 --allow-existing && uv pip install -q torch torchvision torchaudio && uv pip install -q -r requirements.txt)

echo "== Open Design"
clone nexu-io/open-design vendor/open-design "$(pin style open-design)"
mkdir -p tools/bin && printf '#!/bin/sh\nexec corepack pnpm "$@"\n' > tools/bin/pnpm && chmod +x tools/bin/pnpm
(cd vendor/open-design && PATH="$PWD/../../tools/bin:$PATH" pnpm install --frozen-lockfile)

echo "== mg-styles-15 reference (without its videos)"
if [ ! -d vendor/mg-styles-15 ]; then
  git clone -q --filter=blob:none --sparse https://github.com/Vincentwei1021/mg-styles-15 vendor/mg-styles-15
  git -C vendor/mg-styles-15 sparse-checkout set --no-cone '/*' '!/videos/' '!/assets/'
fi
git -C vendor/mg-styles-15 -c advice.detachedHead=false checkout -q "$(pin draw mg-styles-15)" 2>/dev/null || true

echo "== Blender MCP"
if command -v blender >/dev/null && [ ! -f "$HOME/Library/Application Support/Blender/$(blender --version | head -1 | grep -oE '[0-9]+\.[0-9]+')/scripts/addons/addon.py" ]; then
  echo "note: install the add-on: download addon.py from github.com/ahujasid/blender-mcp, then Blender > Preferences > Add-ons > Install"
fi

echo; bin/motion doctor
