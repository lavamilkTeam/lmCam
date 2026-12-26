#!/bin/sh
# Fetch only pinned releases. Never update or clean a developer's checkout.
set -eu
cd "$(dirname "$0")"
dest=${DEPS:-.deps}
mkdir -p "$dest"
while read -r name repo tag revision; do
    out="$dest/$name"
    if [ ! -e "$out" ]; then
        tmp=$(mktemp -d "$dest/.$name.XXXXXX")
        trap 'rm -rf "$tmp"' EXIT
        git clone --depth 1 --branch "$tag" "https://github.com/$repo.git" "$tmp"
        test "$(git -C "$tmp" rev-parse HEAD)" = "$revision"
        mv "$tmp" "$out"
        trap - EXIT
    fi
    test "$(git -C "$out" rev-parse HEAD)" = "$revision" || {
        echo "$out is not at pinned revision $revision" >&2
        exit 1
    }
done < dependencies.lock
