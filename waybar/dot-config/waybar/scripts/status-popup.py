#!/usr/bin/env python3
import gi
import subprocess as sp
import threading
import sys
import re
import json
import socket
import os
import atexit
import signal
import fcntl
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gtk, Gdk, GLib, Pango, GtkLayerShell as Layer


def run(*args):
    return sp.run(args, text=True, capture_output=True)


def status_icon(name):
    image = Gtk.Image.new_from_icon_name(name, Gtk.IconSize.BUTTON)
    image.set_pixel_size(16)
    image.set_size_request(20, 20)
    return image


def background(fn):
    threading.Thread(target=fn, daemon=True).start()


# Follow the desktop session's message locale, with English fallback.
def translate(zh, en):
    language = (
        os.environ.get("LC_ALL")
        or os.environ.get("LANGUAGE", "").split(":")[0]
        or os.environ.get("LC_MESSAGES")
        or os.environ.get("LANG", "en")
    )
    return zh if language.lower().startswith("zh") else en


mode = sys.argv[1]
# A second click toggles the existing popup instead of creating another.
address = os.path.join(
    os.environ.get("XDG_RUNTIME_DIR", "/run/user/" + str(os.getuid())),
    "waybar-status-" + mode + ".sock",
)
control = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
try:
    control.connect(address)
    control.send(b"close")
    sys.exit(0)
except OSError:
    control.close()
try:
    os.unlink(address)
except FileNotFoundError:
    pass
control = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
control.bind(address)
w = Gtk.Window()
# Waybar watches its stylesheet; keep each popup's rule separate and update
# under a lock so audio and Wi-Fi can close independently.
style_path = Path(__file__).resolve().parent.parent / "style.css"


def highlight_open(opened):
    marker = "/* popup-open-" + mode + " */"
    selector = "#pulseaudio" if mode == "audio" else "#network"
    with style_path.open("r+") as stylesheet:
        fcntl.flock(stylesheet, fcntl.LOCK_EX)
        lines = [line for line in stylesheet.read().splitlines()
                 if not line.startswith(marker)]
        if opened:
            lines.append(marker + " " + selector +
                         " { background: rgba(90, 111, 135, 0.12); color: #454b53; }")
        stylesheet.seek(0)
        stylesheet.write("\n".join(lines) + "\n")
        stylesheet.truncate()


atexit.register(highlight_open, False)


def stop_popup(signum, frame):
    w.destroy()


signal.signal(signal.SIGTERM, stop_popup)
signal.signal(signal.SIGINT, stop_popup)
w.set_resizable(False)
w.set_border_width(0)
Layer.init_for_window(w)
Layer.set_layer(w, Layer.Layer.OVERLAY)
Layer.set_namespace(w, "waybar-status-popup")
Layer.set_anchor(w, Layer.Edge.TOP, True)
Layer.set_anchor(w, Layer.Edge.LEFT, True)
width = 184 if mode == "audio" else 286
left = 1000
anchor_x = 1100
output_width = 1600
top = 34
try:
    cursor = json.loads(run("hyprctl", "-j", "cursorpos").stdout)
    monitors = json.loads(run("hyprctl", "-j", "monitors").stdout)
    monitor = next(
        m
        for m in monitors
        if m["x"] <= cursor["x"] < m["x"] + m["width"] / m["scale"]
        and m["y"] <= cursor["y"] < m["y"] + m["height"] / m["scale"]
    )
    display = Gdk.Display.get_default()
    for i in range(display.get_n_monitors()):
        gm = display.get_monitor(i)
        if gm.get_geometry().x == monitor["x"]:
            Layer.set_monitor(w, gm)
            break
    anchor_x = cursor["x"] - monitor["x"]
    output_width = int(monitor["width"] / monitor["scale"])
    left = max(8, min(int(anchor_x - width / 2), output_width - width - 8))
    top = int(monitor.get("reserved", [0, 30, 0, 0])[1]) + 4
except (ValueError, KeyError, StopIteration):
    pass
# Cover this output with an invisible click catcher; only the card is painted.
Layer.set_exclusive_zone(w, -1)
Layer.set_anchor(w, Layer.Edge.BOTTOM, True)
Layer.set_anchor(w, Layer.Edge.RIGHT, True)
w.set_app_paintable(True)
visual = w.get_screen().get_rgba_visual()
if visual:
    w.set_visual(visual)
Layer.set_keyboard_mode(w, Layer.KeyboardMode.ON_DEMAND)
w.set_name("status-popup")
w.connect("destroy", Gtk.main_quit)
w.connect(
    "key-press-event",
    lambda win, e: (win.destroy() or True) if e.keyval == Gdk.KEY_Escape else False,
)


def close_requested(source, condition):
    control.recv(64)
    w.destroy()
    return False


GLib.io_add_watch(control, GLib.IO_IN, close_requested)


def cleanup(*args):
    control.close()
    try:
        os.unlink(address)
    except FileNotFoundError:
        pass


w.connect("destroy", cleanup)
css = Gtk.CssProvider()
css.load_from_data(b"""
#status-popup { background: transparent; }
#status-card { background: transparent; border: none; border-radius: 14px; box-shadow: none; }
#popup-content { margin: 1px; padding: 12px 14px; }
#volume-row, #network-row { padding: 0; margin: 0; }
.volume-percent { font-family: monospace; }
button { background: transparent; border: none; box-shadow: none; color: #454b53; padding: 2px 8px; min-height: 20px; }
button { border-radius: 7px; }
button:hover { background: rgba(90,111,135,0.12); }
label { color: #454b53; font-family: Cantarell; font-size: 13px; }
scale { padding: 8px; }
scale trough { min-height: 5px; background: rgba(80,90,108,0.18); border: none; border-radius: 4px; }
scale highlight { background: #8b9fb5; border: none; border-radius: 4px; }
scale slider { background: white; border: 1px solid rgba(80,90,108,0.20); box-shadow: 0 1px 3px rgba(20,25,35,0.16); min-width: 12px; min-height: 12px; border-radius: 50%; }
""")
Gtk.StyleContext.add_provider_for_screen(
    Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
)
box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
box.set_name("popup-content")
surface = Gtk.EventBox()
surface.set_visible_window(False)
surface.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
layout = Gtk.Fixed()
surface.add(layout)
card = Gtk.EventBox()
card.set_visible_window(False)
card.set_app_paintable(True)
card.set_name("status-card")


def paint_card(widget, cr):
    from math import exp, pi

    allocation = card.get_allocation()
    width, height = allocation.width, allocation.height
    radius = min(14, width / 2, height / 2)

    def rounded_rect(x, y, rect_width, rect_height, corner):
        cr.new_sub_path()
        for cx, cy, start in [
            (x + rect_width - corner, y + corner, -pi / 2),
            (x + rect_width - corner, y + rect_height - corner, 0),
            (x + corner, y + rect_height - corner, pi / 2),
            (x + corner, y + corner, pi),
        ]:
            cr.arc(cx, cy, corner, start, start + pi / 2)
        cr.close_path()

    cr.save()
    cr.set_operator(0)  # CLEAR the rectangular backing window, including corners.
    cr.paint()
    cr.set_operator(2)  # OVER
    cr.translate(allocation.x, allocation.y)
    # Smooth falloff; keep total shadow alpha below Hyprland's 0.08 blur
    # threshold so the compositor does not blur a second outline around it.
    previous_alpha = 0.0
    for step in range(48, -1, -1):
        spread = step / 2
        target_alpha = 0.065 * exp(-(spread * spread) / (2 * 7 * 7))
        layer_alpha = (target_alpha - previous_alpha) / (1 - previous_alpha)
        rounded_rect(-spread, 3 - spread, width + 2 * spread,
                     height + 2 * spread, radius + spread)
        cr.set_source_rgba(20 / 255, 28 / 255, 40 / 255, layer_alpha)
        cr.fill()
        previous_alpha = target_alpha
    rounded_rect(0.5, 0.5, width - 1, height - 1, radius)
    cr.set_source_rgba(246 / 255, 248 / 255, 252 / 255, 0.52)
    cr.fill_preserve()
    cr.set_source_rgba(45 / 255, 55 / 255, 70 / 255, 0.24)
    cr.set_line_width(1)
    cr.stroke()
    rounded_rect(1.5, 1.5, width - 3, height - 3, radius - 1)
    cr.set_source_rgba(1, 1, 1, 0.68)
    cr.stroke()
    cr.restore()
    return False


w.connect("draw", paint_card)
card.add(box)
layout.put(card, left, top)
w.add(surface)


def outside_press(widget, event):
    # Coordinates are relative to the full-output input surface.
    x, y = event.x_root, event.y_root
    origin = w.get_window().get_origin()
    alloc = card.get_allocation()
    if not (
        origin[-2] + alloc.x <= x < origin[-2] + alloc.x + alloc.width
        and origin[-1] + alloc.y <= y < origin[-1] + alloc.y + alloc.height
    ):
        w.destroy()
        return True
    return False


surface.connect("button-press-event", outside_press)


def arrow_cursor(widget, *args):
    if widget.get_window():
        widget.get_window().set_cursor(
            Gdk.Cursor.new_from_name(Gdk.Display.get_default(), "default")
        )
    return False


w.connect("realize", arrow_cursor)
w.connect("enter-notify-event", arrow_cursor)
card.connect("realize", arrow_cursor)
if mode == "audio":
    # Read both endpoints before mapping: the first visible frame is complete.
    def read_initial(target):
        try:
            return sp.run(
                ["wpctl", "get-volume", target],
                text=True,
                capture_output=True,
                timeout=2,
            ).stdout
        except (OSError, sp.TimeoutExpired):
            return ""

    targets = ("@DEFAULT_AUDIO_SINK@", "@DEFAULT_AUDIO_SOURCE@")
    with ThreadPoolExecutor(max_workers=2) as pool:
        initial_volumes = dict(zip(targets, pool.map(read_initial, targets)))

    def add_volume_row(target, kind):
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        row.set_name("volume-row")
        icon = Gtk.Button()
        icon.set_size_request(32, 24)
        icon.set_image(
            status_icon("audio-volume-medium-symbolic"
                if kind == "output"
                else "audio-input-microphone-symbolic")
        )
        icon.set_tooltip_text(translate("点击切换静音", "Click to toggle mute"))
        scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
        scale.set_size_request(150, 22)
        scale.set_draw_value(False)
        scale.set_tooltip_text(
            translate("输出音量", "Output volume")
            if kind == "output"
            else translate("输入音量", "Input volume")
        )
        percent = Gtk.Label(label="—")
        percent.get_style_context().add_class("volume-percent")
        percent.set_width_chars(5)
        percent.set_xalign(1)
        row.pack_start(icon, False, False, 0)
        row.pack_start(scale, True, True, 0)
        row.pack_start(percent, False, False, 0)
        box.pack_start(row, False, False, 0)
        state = {
            "sync": False,
            "drag": False,
            "pending": None,
            "busy": False,
            "writing": False,
        }

        def refresh():
            if state["busy"] or state["writing"] or state["pending"] or state["drag"]:
                return True
            state["busy"] = True

            def worker():
                result = run("wpctl", "get-volume", target)
                match = re.search(r"Volume:\s*([\d.]+)", result.stdout)

                def apply():
                    state["busy"] = False
                    if not w.get_visible():
                        return False
                    if state["writing"] or state["pending"] or state["drag"]:
                        return False
                    if match:
                        value = float(match[1]) * 100
                        muted = "[MUTED]" in result.stdout
                        state["sync"] = True
                        scale.set_range(0, max(100, value))
                        scale.set_value(value)
                        state["sync"] = False
                        percent.set_text(str(round(value)) + "%")
                        name = (
                            (
                                "microphone-sensitivity-muted-symbolic"
                                if muted
                                else "audio-input-microphone-symbolic"
                            )
                            if kind == "input"
                            else (
                                "audio-volume-muted-symbolic"
                                if muted
                                else "audio-volume-low-symbolic"
                                if value < 34
                                else "audio-volume-medium-symbolic"
                                if value < 67
                                else "audio-volume-high-symbolic"
                            )
                        )
                        icon.set_image(
                            status_icon(name)
                        )
                        scale.set_sensitive(True)
                    else:
                        percent.set_text("—")
                        scale.set_sensitive(False)
                    return False

                GLib.idle_add(apply)

            background(worker)
            return True

        def changed(slider):
            if state["sync"]:
                return
            value = round(slider.get_value())
            percent.set_text(str(value) + "%")
            if state["pending"]:
                GLib.source_remove(state["pending"])

            def apply():
                state["pending"] = None
                state["writing"] = True

                def worker():
                    result = run("wpctl", "set-volume", target, str(value) + "%")

                    def done():
                        state["writing"] = False
                        if result.returncode:
                            icon.set_tooltip_text(result.stderr.strip())
                        refresh()
                        return False

                    GLib.idle_add(done)

                background(worker)
                return False

            state["pending"] = GLib.timeout_add(45, apply)

        def toggle(button):
            def worker():
                run("wpctl", "set-mute", target, "toggle")
                GLib.idle_add(lambda: (refresh(), False)[1])

            background(worker)

        icon.connect("clicked", toggle)
        scale.connect("value-changed", changed)
        scale.connect(
            "button-press-event", lambda *args: state.update(drag=True) or False
        )
        scale.connect(
            "button-release-event", lambda *args: state.update(drag=False) or False
        )
        initial_text = initial_volumes[target]
        initial_match = re.search(r"Volume:\s*([\d.]+)", initial_text)
        if initial_match:
            value = float(initial_match[1]) * 100
            muted = "[MUTED]" in initial_text
            state["sync"] = True
            scale.set_range(0, max(100, value))
            scale.set_value(value)
            state["sync"] = False
            percent.set_text(str(round(value)) + "%")
            name = (
                (
                    "microphone-sensitivity-muted-symbolic"
                    if muted
                    else "audio-input-microphone-symbolic"
                )
                if kind == "input"
                else (
                    "audio-volume-muted-symbolic"
                    if muted
                    else "audio-volume-low-symbolic"
                    if value < 34
                    else "audio-volume-medium-symbolic"
                    if value < 67
                    else "audio-volume-high-symbolic"
                )
            )
            icon.set_image(status_icon(name))
        else:
            scale.set_sensitive(False)
        timer = GLib.timeout_add(350, refresh)
        w.connect("destroy", lambda *args: GLib.source_remove(timer))

    add_volume_row("@DEFAULT_AUDIO_SINK@", "output")
    add_volume_row("@DEFAULT_AUDIO_SOURCE@", "input")
else:
    networks = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
    scroll = Gtk.ScrolledWindow()
    scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    scroll.set_size_request(220, 160)
    scroll.set_min_content_width(220)
    scroll.set_max_content_width(220)
    scroll.set_propagate_natural_width(False)
    scroll.set_min_content_height(160)
    scroll.set_max_content_height(760)
    scroll.set_propagate_natural_height(True)
    scroll.add(networks)
    box.pack_start(scroll, True, True, 0)
    message = Gtk.Label()
    message.set_line_wrap(True)
    message.set_max_width_chars(30)
    message.set_no_show_all(True)
    box.pack_start(message, False, False, 0)

    def show_message(text):
        message.set_text(text)
        message.set_visible(bool(text))
        return False

    connecting = [False]
    password_panel = [None]

    def finish(result, ssid):
        connecting[0] = False
        if not w.get_visible():
            return False
        if result.returncode == 0:
            show_message(translate("已连接 ", "Connected to ") + ssid)
            background(load)
        elif any(
            word in result.stderr.lower()
            for word in ("password", "secrets", "authentication")
        ):
            ask_password(ssid)
        else:
            show_message(result.stderr.strip())
        return False

    def connect(ssid, secret=None):
        if connecting[0]:
            return
        connecting[0] = True
        show_message(translate("正在连接 ", "Connecting to ") + ssid + "…")

        def worker():
            args = ["nmcli", "--wait", "20", "device", "wifi", "connect", ssid]
            if secret is not None:
                args += ["password", secret]
            # Stable error detection, while UI strings follow the session language.
            result = sp.run(
                args, text=True, capture_output=True, env={**os.environ, "LC_ALL": "C"}
            )
            GLib.idle_add(finish, result, ssid)

        background(worker)

    def ask_password(ssid):
        if password_panel[0]:
            password_panel[0].destroy()
        panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        title = Gtk.Label(label=ssid)
        title.set_ellipsize(Pango.EllipsizeMode.END)
        panel.pack_start(title, False, False, 0)
        entry = Gtk.Entry()
        entry.set_visibility(False)
        entry.set_placeholder_text(translate("Wi-Fi 密码", "Wi-Fi password"))
        panel.pack_start(entry, False, False, 0)
        submit = Gtk.Button(label=translate("连接", "Connect"))
        panel.pack_start(submit, False, False, 0)

        def send(*args):
            secret = entry.get_text()
            if not secret:
                return
            panel.destroy()
            password_panel[0] = None
            connect(ssid, secret)

        entry.connect("activate", send)
        submit.connect("clicked", send)
        box.pack_start(panel, False, False, 0)
        password_panel[0] = panel
        panel.show_all()
        entry.grab_focus()
        show_message(translate("该网络需要密码", "This network needs a password"))

    snapshot = [None]

    def populate(result):
        if not w.get_visible():
            return False
        if result.returncode:
            show_message(result.stderr.strip())
            return False
        # Split only the status field: SSIDs may themselves contain colons.
        available = {}
        for line in result.stdout.splitlines():
            active, separator, ssid = line.partition(":")
            if separator and ssid:
                available[ssid] = available.get(ssid, False) or active == "*"
        entries = tuple(sorted(available.items(), key=lambda item: not item[1]))
        if snapshot[0] == entries:
            return False
        snapshot[0] = entries
        for child in networks.get_children():
            child.destroy()
        for ssid, connected in entries:
            button = Gtk.Button()
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
            row.set_name("network-row")
            row.pack_start(
                status_icon("network-wireless-symbolic"),
                False,
                False,
                0,
            )
            text = Gtk.Label(label=ssid)
            text.set_xalign(0)
            text.set_ellipsize(Pango.EllipsizeMode.END)
            text.set_max_width_chars(24)
            row.pack_start(text, True, True, 0)
            if connected:
                marker = status_icon("object-select-symbolic")
                marker.set_tooltip_text(translate("已连接", "Connected"))
                row.pack_end(marker, False, False, 0)
            button.add(row)
            button.set_tooltip_text(
                ssid + (translate(" · 已连接", " · Connected") if connected else "")
            )
            if not connected:
                button.connect("clicked", lambda b, name=ssid: connect(name))
            networks.pack_start(button, False, False, 0)
        if not entries:
            networks.pack_start(
                Gtk.Label(label=translate("未发现网络", "No networks found")),
                False,
                False,
                0,
            )
        set_arrows(networks)
        networks.show_all()
        return False

    def load():
        for rescan in ("no", "yes"):
            result = run(
                "nmcli",
                "--escape",
                "no",
                "-g",
                "IN-USE,SSID",
                "device",
                "wifi",
                "list",
                "--rescan",
                rescan,
            )
            GLib.idle_add(populate, result)

    background(load)


def set_arrows(widget):
    widget.connect("enter-notify-event", arrow_cursor)
    widget.connect("realize", arrow_cursor)
    if isinstance(widget, Gtk.Container):
        for child in widget.get_children():
            set_arrows(child)


set_arrows(box)
# Measure complete controls before mapping the surface; never reposition a visible card.
card.show_all()
minimum, natural = card.get_preferred_width()
card_width = max(minimum, natural)
card.set_size_request(card_width, -1)
left = max(8, min(round(anchor_x - card_width / 2), output_width - card_width - 8))
layout.move(card, left, top)
w.show_all()
highlight_open(True)
Gtk.main()
