#!/usr/bin/env bash
# Install the realism tester on an NES server, the way the network viewer is:
#   /opt/BrainGenix/RealismTester-<version>/   a release, with its own venv
#   /opt/BrainGenix/RealismTester              -> the release in use
#   /usr/local/bin/braingenix-realism-test     tests one stored item
# <version> is a release tag of the Brain Emulation Challenge repository.
# See "On an NES server" in the README.
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: sudo src/components/realism_tester/server/InstallOnServer.sh [--version <tag>] [options]

  --version <tag>        Release to install (default: the tag of this checkout)
  --from <url or path>   Where to get it (default: this checkout)
  --prefix <dir>         Install folder (default: /opt/BrainGenix)
  --bin <dir>            Where the command goes (default: /usr/local/bin)
  --nes-storage <dir>    NES's Output_BasePath (default: /var/lib/BrainGenix/NES)
  --python <python3>     Python to make the venv with (default: python3)

Installing a release again replaces it. The previous release stays in
<prefix>/RealismTester-<old version> until you remove it.
USAGE
}

component=src/components/realism_tester
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." && pwd)"
version="" from="$here" prefix=/opt/BrainGenix bin=/usr/local/bin storage=/var/lib/BrainGenix/NES python=python3
while [ $# -gt 0 ]; do
  case "$1" in
    --version) version="$2"; shift 2;;
    --from) from="$2"; shift 2;;
    --prefix) prefix="$2"; shift 2;;
    --bin) bin="$2"; shift 2;;
    --nes-storage) storage="$2"; shift 2;;
    --python) python="$2"; shift 2;;
    -h|--help) usage; exit 0;;
    *) usage >&2; exit 2;;
  esac
done
# Root reads a checkout that belongs to the user who runs sudo; git asks to be told that this is meant.
git=(git -c "safe.directory=$here" -c "safe.directory=$here/.git" -c advice.detachedHead=false)
[ -n "$version" ] || version="$("${git[@]}" -C "$here" describe --tags --exact-match 2>/dev/null || true)"
[ -n "$version" ] || { echo "This checkout is not at a release tag: give --version <tag>." >&2; exit 2; }
[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "Not a release tag: $version" >&2; exit 2; }

dest="$prefix/RealismTester-$version"
echo "Installing the realism tester of BrainEmulationChallenge $version from $from into $dest"
mkdir -p "$prefix"
work="$(mktemp -d "$prefix/.RealismTester.XXXXXX")"
trap 'rm -rf "$work"' EXIT
# Only the tester's folder of that release: the repository holds much more.
if [ -d "$from" ]; then
  "${git[@]}" -C "$from" rev-parse --quiet --verify "refs/tags/$version" > /dev/null \
    || { echo "No release $version in $from: check the number, or run: git fetch --tags" >&2; exit 1; }
  "${git[@]}" -C "$from" archive "refs/tags/$version" "$component" | tar -x -C "$work"
else
  "${git[@]}" clone --quiet --depth 1 --filter=blob:none --sparse --branch "$version" "$from" "$work/clone"
  "${git[@]}" -C "$work/clone" sparse-checkout set "$component"
  mkdir -p "$work/$(dirname "$component")"
  mv "$work/clone/$component" "$work/$component"
fi
new="$work/$component"
[ -f "$new/stored_item.py" ] || { echo "Release $version has no stored_item.py: it is too old for this." >&2; exit 1; }
rm -rf "$new/report"                       # demo reports
echo "$version" > "$new/VERSION"
rm -rf "$dest.new"
mv "$new" "$dest.new"
"$python" -m venv "$dest.new/venv"
"$dest.new/venv/bin/python" -m pip install --quiet --disable-pip-version-check -r "$dest.new/server/requirements.txt"
"$dest.new/venv/bin/python" -m compileall -q "$dest.new"/*.py "$dest.new/rt"   # users can't write __pycache__ here
chmod -R a+rX "$dest.new"
rm -rf "$dest"
mv "$dest.new" "$dest"
ln -sfn "$dest" "$prefix/RealismTester"

mkdir -p "$bin"
sed -e "s|@DIR@|$prefix/RealismTester|" -e "s|@NES_STORAGE@|$storage|" \
    "$dest/server/braingenix-realism-test" > "$bin/braingenix-realism-test.new"
chmod 755 "$bin/braingenix-realism-test.new"
mv "$bin/braingenix-realism-test.new" "$bin/braingenix-realism-test"

echo "Installed: $("$bin/braingenix-realism-test" --version)"
echo "  $prefix/RealismTester -> $dest"
echo "  $bin/braingenix-realism-test (items under $storage)"
