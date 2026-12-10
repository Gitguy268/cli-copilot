#!/usr/bin/env bash
# Saves each tool's --help per subcommand into help/<tool>/<sub>.txt; schemas.json is built from these captures.
# Binaries come from PATH, or from SKYHOLD/NEEDLE/CONTAINER env vars.
set -u
cd "$(dirname "$0")/.."
SKYHOLD=${SKYHOLD:-skyhold}; CONTAINER=${CONTAINER:-container}
cap() { # tool file cmd...
  mkdir -p "help/$1"; local f="help/$1/$2.txt"; shift 2
  # home paths and the user name in defaults are replaced, so captures can be published
  "$@" 2>&1 | grep -v -e 'Running debug build' -e 'CLI plugins not available' \
    | sed -e "s#$HOME#~#g" -e "s#\"$USER\"#\"user\"#g" > "$f" || true
}
cap skyhold _root "$SKYHOLD" --help
for c in init "remote add" "remote list" "remote rm" "remote config" add forget push verify status release restore recover cloud-key passwd serve; do
  cap skyhold "${c// /_}" "$SKYHOLD" ${c} --help; done
cap container _root "$CONTAINER" --help
for c in here dash run create exec list stop start kill delete logs inspect stats prune export commit copy wait clean \
  "image list" "image pull" "image push" "image delete" "image prune" "image save" "image load" "image tag" "image inspect" \
  "system start" "system stop" "system status" "system df" "system logs" "system version" \
  "volume create" "volume list" "volume delete" "volume inspect" "volume prune" \
  "network create" "network list" "network delete" "network inspect" "network prune" \
  "registry login" "registry logout" "registry list" "machine list" "machine create" "machine run" "machine stop" "machine delete"; do
  cap container "${c// /_}" "$CONTAINER" ${c} --help; done
cap pakket _root pakket --help
for c in compress extract list test encrypt decrypt; do cap pakket "$c" pakket "$c" -h; done
cap rclone _root rclone help flags  # global flags; they apply to every command
for c in copy sync move check ls lsd lsf lsl size delete purge mkdir rmdirs about tree dedupe copyto moveto cat config bisync ncdu serve; do
  cap rclone "$c" rclone "$c" --help; done
cap fd _root fd --help
cap rg _root rg --help
for c in status add commit push pull fetch log diff branch switch checkout restore reset stash clean tag merge rebase clone init remote show rm mv cherry-pick grep blame worktree "stash push"; do
  cap git "${c// /_}" git $c -h; done
cap tar _root tar --help
cap ffmpeg _root ffmpeg -hide_banner -h
