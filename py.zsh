#!/bin/zsh
set -eu
root=${0:A:h}
if (( $# == 0 )) || [[ ! -f "$1" ]]; then
    print -u2 '用法：./py.zsh studio/脚本名.py [参数...]'
    exit 2
fi
if [[ ! -x "$root/.venv/bin/python" ]]; then
    print -u2 '请先按 README 的 macOS 说明创建 .venv 并安装依赖。'
    exit 1
fi
script=${1:A}
shift

# macOS 把生成器中的 C:/Windows/Fonts 当作相对路径。只在缓存中映射字体。
mkdir -p "$root/cache/macos/C:/Windows/Fonts"
cd "$root/cache/macos"
font() {
    local dest="C:/Windows/Fonts/$1"
    if [[ ! -e "$dest" && ! -L "$dest" ]]; then
        ln -s "/System/Library/Fonts/$2" "$dest"
    fi
}
font arial.ttf 'Supplemental/Arial.ttf'
font arialbd.ttf 'Supplemental/Arial Bold.ttf'
font msyh.ttc 'STHeiti Light.ttc'
font msyhbd.ttc 'STHeiti Medium.ttc'
font simsun.ttc 'Supplemental/Songti.ttc'
font times.ttf 'Supplemental/Times New Roman.ttf'

exec "$root/.venv/bin/python" -Es "$script" "$@"
