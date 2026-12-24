#!/usr/bin/env bash
# Tests install_engine.sh against fake engine zips. No real engine needed.
set -u
here="$(cd "$(dirname "$0")" && pwd)"
script="$here/install_engine.sh"
fails=0
check() { if eval "$2"; then echo "ok   - $1"; else echo "FAIL - $1"; fails=$((fails+1)); fi; }

make_zip() { # $1 zip path, $2 prefix inside zip ("" or "Folder/"), $3 with editor (1/0)
  local src; src="$(mktemp -d)"
  mkdir -p "$src/${2}Engine/Binaries/Linux" "$src/${2}Templates"
  if [ "$3" = 1 ]; then printf '#!/bin/sh\necho fake\n' > "$src/${2}Engine/Binaries/Linux/UnrealEditor"; chmod +x "$src/${2}Engine/Binaries/Linux/UnrealEditor"; fi
  (cd "$src" && bsdtar --format zip -cf "$1" .)
  rm -rf "$src"
}

run_case() { # $1 name, $2 prefix
  local t; t="$(mktemp -d)"
  make_zip "$t/ue.zip" "$2" 1
  INSTALL_ROOT="$t/UnrealEngine" UE_CONFIG_HOME="$t/config" APPS_DIR="$t/apps" \
    bash "$script" "$t/ue.zip" > "$t/out" 2>&1
  local rc=$?
  check "$1: exits 0" "[ $rc -eq 0 ]"
  check "$1: editor installed and executable" "[ -x '$t/UnrealEngine/UE_5.9/Engine/Binaries/Linux/UnrealEditor' ]"
  check "$1: build config limits parallel actions to 16" "grep -q '<MaxParallelActions>16</MaxParallelActions>' '$t/config/Unreal Engine/UnrealBuildTool/BuildConfiguration.xml'"
  check "$1: desktop launcher points at editor" "grep -q 'Exec=$t/UnrealEngine/UE_5.9/Engine/Binaries/Linux/UnrealEditor' '$t/apps/unreal-engine-5.9.desktop'"
  # second run must refuse to overwrite
  INSTALL_ROOT="$t/UnrealEngine" UE_CONFIG_HOME="$t/config" APPS_DIR="$t/apps" bash "$script" "$t/ue.zip" > /dev/null 2>&1
  check "$1: refuses to overwrite an existing install" "[ $? -ne 0 ]"
  rm -rf "$t"
}

run_case "flat zip" ""
run_case "nested zip" "Linux_Unreal_Engine_5.9.0/"

t="$(mktemp -d)"; make_zip "$t/bad.zip" "" 0
INSTALL_ROOT="$t/UnrealEngine" UE_CONFIG_HOME="$t/config" APPS_DIR="$t/apps" bash "$script" "$t/bad.zip" > /dev/null 2>&1
check "zip without editor: exits non-zero" "[ $? -ne 0 ]"
check "zip without editor: leaves no install" "[ ! -e '$t/UnrealEngine/UE_5.9' ]"
rm -rf "$t"

INSTALL_ROOT="$(mktemp -d)" bash "$script" /nonexistent.zip > /dev/null 2>&1
check "missing zip: exits non-zero" "[ $? -ne 0 ]"

[ $fails -eq 0 ] && echo "all passed" || { echo "$fails failed"; exit 1; }
