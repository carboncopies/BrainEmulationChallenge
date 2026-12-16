#!/bin/bash
# compress_netmorph_outputs.sh
# Compress finished Netmorph output directories with zstd to save disk space,
# e.g. alongside a long batch run. Each *_net.txt.*, *_stats.m and *_report
# file becomes <name>.zst (read with `zstd -dc`, restore with `zstd -d --rm`).
# netmorph_inspect.py reads both forms. When the directory has NES metadata
# (metadata.json, NES 1.9.0 and later), its file list is updated: each entry
# gets the .zst name and size, "compressed": "zstd" and "uncompressed_bytes";
# its sha256 stays that of the uncompressed content.
#
# A directory counts as finished when it has a *_net.txt.synapses file (written
# when Netmorph completes) and none of its files changed for QUIETMIN minutes.
# Only directories owned by the current user are touched.
#
# Usage:
#   compress_netmorph_outputs.sh [-since MARKERFILE] [-quiet MIN] [-whilepid PID] [-every SEC] [OUTPUTROOT]
#     -since    only directories newer than this file (e.g. one touched at batch start)
#     -quiet    minutes without changes before compressing (def: 30)
#     -whilepid keep repeating while this process runs, then do a last pass after QUIETMIN
#     -every    seconds between passes when repeating (def: 600)
#   OUTPUTROOT defaults to /var/lib/BrainGenix/NES/Admonishing/NetmorphOutput

ROOT=/var/lib/BrainGenix/NES/Admonishing/NetmorphOutput
SINCE=""; QUIETMIN=30; WHILEPID=""; EVERY=600
while [ $# -gt 0 ]; do
  case "$1" in
    -since) SINCE="$2"; shift 2;;
    -quiet) QUIETMIN="$2"; shift 2;;
    -whilepid) WHILEPID="$2"; shift 2;;
    -every) EVERY="$2"; shift 2;;
    -h|--help) sed -n 2,19p "$0"; exit 0;;
    *) ROOT="$1"; shift;;
  esac
done
command -v zstd >/dev/null || { echo "zstd not found"; exit 1; }

update_metadata() {
  # Rename compressed files in the NES metadata file list (written atomically).
  python3 - "$1" <<'PY'
import datetime, json, os, pwd, socket, sys
d = sys.argv[1]
path = os.path.join(d, "metadata.json")
with open(path) as f:
    doc = json.load(f)
nes = doc.get("nes", {})
changed = 0
for e in nes.get("files", []):
    name = e.get("name", "")
    if name.endswith(".zst") or not os.path.isfile(os.path.join(d, name + ".zst")) or os.path.exists(os.path.join(d, name)):
        continue
    e["uncompressed_bytes"] = e.get("bytes")
    e["name"] = name + ".zst"
    e["bytes"] = os.path.getsize(os.path.join(d, name + ".zst"))
    e["compressed"] = "zstd"
    changed += 1
if not changed:
    sys.exit(0)
nes["total_bytes"] = sum(e.get("bytes", 0) for e in nes.get("files", []))
when = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
who = "%s@%s" % (pwd.getpwuid(os.getuid()).pw_name, socket.gethostname())
doc.setdefault("changes", []).append({"who": who, "when": when,
    "what": "%d files compressed with zstd by compress_netmorph_outputs.sh" % changed})
tmp = "%s.tmp.%d.0" % (path, os.getpid())
with open(tmp, "w") as f:
    json.dump(doc, f, indent=2)
    f.write("\n")
os.chmod(tmp, 0o666)
os.replace(tmp, path)
PY
}

one_pass() {
  local n=0 saved=0
  local findargs=(-mindepth 1 -maxdepth 1 -type d -user "$(id -un)")
  [ -n "$SINCE" ] && findargs+=(-newer "$SINCE")
  while IFS= read -r d; do
    ls "$d"/*_net.txt.synapses >/dev/null 2>&1 || continue          # not finished (or already compressed)
    [ -n "$(find "$d" -type f -mmin -"$QUIETMIN" -print -quit)" ] && continue   # still changing
    local before after
    before=$(du -sk "$d" | cut -f1)
    for f in "$d"/*_net.txt.* "$d"/*_stats.m "$d"/*_report; do
      [ -f "$f" ] || continue
      case "$f" in *.zst) continue;; esac
      zstd -q --rm -T1 "$f" || echo "$(date '+%F %T') failed to compress $f"
    done
    [ -f "$d/metadata.json" ] && ! [ -L "$d/metadata.json" ] && { update_metadata "$d" || echo "$(date '+%F %T') failed to update $d/metadata.json"; }
    after=$(du -sk "$d" | cut -f1)
    n=$((n+1)); saved=$((saved+before-after))
  done < <(find "$ROOT" "${findargs[@]}")
  echo "$(date '+%F %T') compressed $n directories, saved $((saved/1024)) MB; $(df -h / | awk 'NR==2{print $4" free on /"}')"
}

if [ -z "$WHILEPID" ]; then
  one_pass
  exit 0
fi
while kill -0 "$WHILEPID" 2>/dev/null; do
  one_pass
  sleep "$EVERY"
done
echo "$(date '+%F %T') process $WHILEPID ended; final pass after $QUIETMIN minutes"
sleep $((QUIETMIN*60+60))
one_pass
