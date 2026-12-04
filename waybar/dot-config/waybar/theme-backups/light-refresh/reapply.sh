#!/usr/bin/env bash
set -euo pipefail
export HOME=/home/shelpam
BACKUP_DIR="$HOME/.config/waybar/theme-backups/light-refresh"
STYLE="$HOME/.dotfiles/waybar/dot-config/waybar/style.css"
HIPCONF="$HOME/.dotfiles/hyprpaper/dot-config/hypr/hyprpaper.conf"
HYPRLAND="$HOME/.dotfiles/hyprland/dot-config/hypr/hyprland.lua"
WALLPAPER="$HOME/Pictures/Wallpapers/zfy-soft-light.png"

mkdir -p "$BACKUP_DIR"
# 只保存一次原始状态，避免重复应用时覆盖真正的还原点
[ -f "$BACKUP_DIR/waybar-style.css" ] || cp "$STYLE" "$BACKUP_DIR/waybar-style.css"
[ -f "$BACKUP_DIR/hyprpaper.conf" ] || cp "$HIPCONF" "$BACKUP_DIR/hyprpaper.conf"

cat >"$STYLE" <<'WAYBAR_STYLE'
/* ── Blulco light theme ── */
* {
    border: none;
    font-size: 13px;
    font-family: "Monaspace Neon", "Symbols Nerd Font";
}

window#waybar {
    background: transparent;
    margin: 4px 6px 0 6px;
}

/* ── Module containers ── */
.modules-left,
.modules-center,
.modules-right {
    border-radius: 14px;
    margin: 6px 12px 0 12px;
    padding: 1px 0;
    background: rgba(250, 251, 253, 0.92);
    box-shadow: inset 0 0 0 1px rgba(15, 23, 42, 0.05),
                0 2px 8px rgba(15, 23, 42, 0.06),
                0 8px 24px rgba(15, 23, 42, 0.08);
}

.modules-left  { padding-left: 1px; padding-right: 1px; }
.modules-center { padding-left: 16px; padding-right: 16px; }
.modules-right { padding-left: 8px; padding-right: 4px; }

/* ── Module item base ── */
#battery,
#custom-clipboard,
#custom-colorpicker,
#custom-powerDraw,
#bluetooth,
#pulseaudio,
#network,
#disk,
#memory,
#backlight,
#cpu,
#temperature,
#custom-weather,
#idle_inhibitor,
#jack,
#tray,
#custom-audio,
#window,
#workspaces,
#clock {
    padding: 1px 7px;
    margin: 0 1px;
    color: #334155;
    border-radius: 12px;
    transition: background 0.2s ease, color 0.2s ease, box-shadow 0.2s ease;
}

/* ── Workspaces ── */
#workspaces {
    padding: 0;
    margin: 0;
}

#workspaces button {
    padding: 0;
    margin: 1px 1px;
    border-radius: 50%;
    min-width: 24px;
    min-height: 24px;
    color: #94a3b8;
    background: transparent;
    transition: background 0.2s ease, color 0.2s ease, box-shadow 0.2s ease;
}

#workspaces button:hover {
    background: rgba(37, 99, 235, 0.08);
    color: #2563eb;
}

#workspaces button.active {
    background: #2563eb;
    color: #ffffff;
    box-shadow: 0 2px 8px rgba(37, 99, 235, 0.28);
}

#workspaces button.empty {
    color: #cbd5e1;
}

/* ── Window title ── */
#window {
    color: #1d4ed8;
    font-weight: 600;
    font-size: 12.5px;
    padding: 1px 10px;
    margin-left: 2px;
    background: #eaf2ff;
    box-shadow: inset 0 0 0 1px rgba(37, 99, 235, 0.10);
    border-radius: 12px;
}

/* ── Clock ── */
#clock {
    color: #0f172a;
    font-weight: 700;
    font-size: 14px;
    padding: 1px 10px;
}

/* ── Right module hover ── */
#cpu:hover,
#memory:hover,
#disk:hover,
#temperature:hover,
#network:hover,
#battery:hover,
#tray:hover,
#custom-audio:hover,
#window:hover {
    background: rgba(37, 99, 235, 0.06);
}

/* ── System monitors ── */
#cpu,
#memory,
#disk,
#temperature {
    color: #475569;
    font-size: 12.5px;
    padding: 1px 7px;
}

#temperature.critical {
    color: #ffffff;
    background: #dc2626;
    font-weight: 700;
    border-radius: 12px;
    padding: 1px 8px;
}

/* ── Network ── */
#network {
    color: #2563eb;
    font-size: 12.5px;
}

#network.disconnected {
    color: #94a3b8;
}

/* ── Battery ── */
#battery {
    font-size: 12.5px;
}

#battery.charging,
#battery.plugged {
    color: #15803d;
    font-weight: 600;
}

#battery.warning:not(.charging) {
    color: #b45309;
    font-weight: 600;
}

#battery.critical:not(.charging) {
    color: #ffffff;
    background: #dc2626;
    font-weight: 700;
    border-radius: 12px;
    padding: 1px 8px;
}

/* ── Tray ── */
#tray {
    padding: 1px 4px;
}

#tray > .passive {
    -gtk-icon-effect: dim;
}

#tray > .needs-attention {
    -gtk-icon-effect: highlight;
}

#tray menu {
    background: #ffffff;
    border: 1px solid #dbe3ee;
    border-radius: 12px;
    padding: 6px;
}

#tray menuitem {
    border-radius: 8px;
    padding: 4px 8px;
}

#tray menuitem:hover {
    background: rgba(37, 99, 235, 0.08);
}

/* ── Audio ── */
#custom-audio {
    font-size: 12.5px;
}

#custom-audio.muted {
    color: #dc2626;
    font-weight: 600;
}

/* ── Tooltips ── */
tooltip {
    background: rgba(255, 255, 255, 0.98);
    border: 1px solid #dbe3ee;
    border-radius: 14px;
    padding: 10px 14px;
    text-shadow: none;
    box-shadow: 0 8px 24px rgba(15, 23, 42, 0.12);
}

tooltip label {
    color: #334155;
    font-size: 12px;
    text-shadow: none;
}

/* ── Right module spacing ── */
.modules-right > * {
    margin-right: 4px;
}

.modules-right > *:last-child {
    margin-right: 0;
}
WAYBAR_STYLE

cat >"$HIPCONF" <<'HYPRPAPER_CONF'
wallpaper {
    monitor = eDP-1
    path = /home/shelpam/Pictures/Wallpapers/zfy-soft-light.png
    fit_mode = cover
}
HYPRPAPER_CONF

cat >"$BACKUP_DIR/restore.sh" <<'RESTORE_SCRIPT'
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

RESTORE_SCRIPT
chmod +x "$BACKUP_DIR/restore.sh"

# 生成一张略压暗、偏蓝灰的壁纸，保留原图不覆盖
magick "$HOME/Pictures/Wallpapers/zfy.png" \
    -resize '2560x1600^' -gravity center -extent 2560x1600 \
    -colorspace sRGB -modulate 93,90,100 \
    -fill '#dfe8f4' -colorize 24% \
    -quality 95 "$WALLPAPER"

cp "$BACKUP_DIR/hyprland.lua.new" "$HYPRLAND"
hyprctl reload >/dev/null 2>&1 || true

pkill -x waybar 2>/dev/null || true
pkill -x hyprpaper 2>/dev/null || true
sleep 1
nohup waybar >"$BACKUP_DIR/waybar-apply.log" 2>&1 </dev/null &
nohup hyprpaper >"$BACKUP_DIR/hyprpaper-apply.log" 2>&1 </dev/null &
sleep 1
echo "亮色主题已应用。"
echo "恢复命令: ~/.config/theme-backups/light-refresh/restore.sh"
