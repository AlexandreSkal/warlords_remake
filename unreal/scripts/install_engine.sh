#!/usr/bin/env bash
# Install the precompiled Unreal Engine 5.9 Linux build from Epic's zip.
# Usage: install_engine.sh <path to Linux_Unreal_Engine_5.9*.zip>
# Overrides (tests): INSTALL_ROOT, UE_CONFIG_HOME, APPS_DIR.
set -euo pipefail

zip_path="${1:-}"
version="5.9"
install_root="${INSTALL_ROOT:-$HOME/UnrealEngine}"
config_home="${UE_CONFIG_HOME:-${XDG_CONFIG_HOME:-$HOME/.config}}"
apps_dir="${APPS_DIR:-$HOME/.local/share/applications}"
target="$install_root/UE_$version"
editor_rel="Engine/Binaries/Linux/UnrealEditor"

die() { echo "install_engine: $*" >&2; exit 1; }

[ -n "$zip_path" ] || die "usage: $0 <engine zip>"
[ -f "$zip_path" ] || die "zip not found: $zip_path"
[ ! -e "$target" ] || die "$target already exists; remove it first to reinstall"

mkdir -p "$install_root"
staging="$(mktemp -d "$install_root/.staging.XXXXXX")"
trap 'rm -rf "$staging"' EXIT

echo "Extracting $zip_path (this takes a while)..."
unzip -q "$zip_path" -d "$staging"

# The zip holds Engine/ either at the top or inside one folder.
if [ -x "$staging/$editor_rel" ]; then
  root="$staging"
else
  root="$(find "$staging" -mindepth 1 -maxdepth 1 -type d -print -quit)"
  [ -n "$root" ] && [ -x "$root/$editor_rel" ] || die "no $editor_rel in the zip"
fi

mv "$root" "$target"
editor="$target/$editor_rel"

# Keep C++ compiles inside 32 GB RAM: 16 parallel actions instead of 32.
ubt_dir="$config_home/Unreal Engine/UnrealBuildTool"
mkdir -p "$ubt_dir"
cat > "$ubt_dir/BuildConfiguration.xml" <<'XML'
<?xml version="1.0" encoding="utf-8" ?>
<Configuration xmlns="https://www.unrealengine.com/BuildConfiguration">
  <BuildConfiguration>
    <MaxParallelActions>16</MaxParallelActions>
  </BuildConfiguration>
  <ParallelExecutor>
    <MemoryPerActionBytes>1610612736</MemoryPerActionBytes>
  </ParallelExecutor>
</Configuration>
XML

mkdir -p "$apps_dir"
cat > "$apps_dir/unreal-engine-$version.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Unreal Engine $version
Exec=$editor %f
Icon=$target/Engine/Content/Editor/Slate/Icons/EditorAppIcon.png
Terminal=false
Categories=Development;Graphics;
DESKTOP

echo "Installed: $editor"
