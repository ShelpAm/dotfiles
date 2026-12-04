#!/usr/bin/env bash
set -euo pipefail
BACKUP_DIR="$(cd -- "$(dirname -- "$0")" && pwd)"
STYLE="$HOME/.dotfiles/waybar/dot-config/waybar/style.css"
HIPCONF="$HOME/.dotfiles/hyprpaper/dot-config/hypr/hyprpaper.conf"
HYPRLAND="$HOME/.dotfiles/hyprland/dot-config/hypr/hyprland.lua"

cp "$BACKUP_DIR/waybar-style.css" "$STYLE"
cp "$BACKUP_DIR/hyprpaper.conf" "$HIPCONF"
if [ -f "$BACKUP_DIR/hyprland.lua" ]; then
    cp "$BACKUP_DIR/hyprland.lua" "$HYPRLAND"
    hyprctl reload >/dev/null 2>&1 || true
fi

pkill -x waybar 2>/dev/null || true
pkill -x hyprpaper 2>/dev/null || true
sleep 1
nohup waybar >"$BACKUP_DIR/waybar-restore.log" 2>&1 </dev/null &
nohup hyprpaper >"$BACKUP_DIR/hyprpaper-restore.log" 2>&1 </dev/null &
sleep 1
echo "已恢复主题修改前的 Waybar、壁纸和窗口边框/阴影配置。"

