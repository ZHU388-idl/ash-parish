#!/bin/zsh
set -eu
cd "${0:A:h}"
godot="$PWD/tools/Godot.app/Contents/MacOS/Godot"

if [[ ! -x "$godot" ]]; then
    print -u2 "请按 README 的 macOS 说明，将 Godot 4.5.1 放在 tools/Godot.app。"
    exit 1
fi
if [[ ! -s world/geometry/parish.bin ]]; then
    print -u2 "缺少 world/geometry/parish.bin，请从 v0.9.0 发行包中提取该文件。"
    exit 1
fi

ready=world/.godot/ash-parish-ready-macos-v09
if [[ ! -s "$ready" || ! -d world/.godot/imported || ! -s world/.godot/uid_cache.bin ]]; then
    print "正在导入灰潮镇素材……"
    mkdir -p cache world/.godot
    : > "$ready"
    log="$PWD/cache/import-macos.log"
    if ! "$godot" --headless --path world --import > "$log" 2>&1 ||
        grep -q 'ERROR:' "$log" ||
        [[ ! -d world/.godot/imported || ! -s world/.godot/uid_cache.bin ]]; then
        print -u2 "素材导入失败，请查看 $log"
        exit 1
    fi
    print ready > "$ready"
fi

if (( $# == 0 )); then
    set -- --windowed --resolution 1280x720
fi
exec "$godot" --path world "$@"
