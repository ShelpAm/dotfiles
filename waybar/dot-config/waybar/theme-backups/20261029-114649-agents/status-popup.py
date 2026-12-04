#!/usr/bin/env python3
import gi
import subprocess as sp
import threading
import sys
import re
import json
import socket
import os

gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gtk, Gdk, GLib, Pango, GtkLayerShell as Layer


def run(*args):
    return sp.run(args, text=True, capture_output=True)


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
#status-card { background: rgba(241,245,251,0.48); border: 1px solid rgba(255,255,255,0.70); border-radius: 12px; box-shadow: none; }
#popup-content { margin: 1px; padding: 10px 12px; }
#volume-row { padding: 0; margin: 0; }
button { background: transparent; border: none; box-shadow: none; color: #454b53; padding: 2px 8px; min-height: 20px; }
button:hover { background: rgba(207,220,235,0.55); }
label { color: #454b53; font-family: Cantarell; font-size: 13px; }
scale { padding: 8px; }
scale trough { min-height: 4px; background: #d9dee5; border: none; border-radius: 3px; }
scale highlight { background: #758fa9; border: none; border-radius: 3px; }
scale slider { background: white; border: 1px solid #aebac7; min-width: 12px; min-height: 12px; border-radius: 50%; }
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
card.set_visible_window(True)
card.set_app_paintable(True)
card.set_name("status-card")


def paint_card(widget, cr):
    from math import pi

    width, height = widget.get_allocated_width(), widget.get_allocated_height()
    radius = min(12, width / 2, height / 2)
    cr.save()
    cr.set_operator(0)  # CLEAR the rectangular backing window, including corners.
    cr.paint()
    cr.set_operator(2)  # OVER
    cr.new_sub_path()
    for x, y, start in [
        (width - radius, radius, -pi / 2),
        (width - radius, height - radius, 0),
        (radius, height - radius, pi / 2),
        (radius, radius, pi),
    ]:
        cr.arc(x, y, radius, start, start + pi / 2)
    cr.close_path()
    cr.set_source_rgba(241 / 255, 245 / 255, 251 / 255, 0.60)
    cr.fill_preserve()
    cr.set_source_rgba(1, 1, 1, 0.70)
    cr.set_line_width(1)
    cr.stroke()
    cr.restore()
    return False


card.connect("draw", paint_card)
card.add(box)
layout.put(card, left, top)
# Natural width changes after Wi-Fi rows load; align using the real allocation.
position_pending = [False]


def position_card(widget, allocation):
    target = max(
        8,
        min(
            round(anchor_x - allocation.width / 2), output_width - allocation.width - 8
        ),
    )
    if allocation.x != target and not position_pending[0]:
        position_pending[0] = True

        def move_card():
            layout.move(card, target, top)
            position_pending[0] = False
            return False

        GLib.idle_add(move_card)


card.connect("size-allocate", position_card)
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

    def add_volume_row(target, zh, en):
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        row.set_name("volume-row")
        label = Gtk.Label(label=translate(zh, en))
        label.set_width_chars(6)
        label.set_xalign(0)
        scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
        scale.set_size_request(150, 22)
        scale.set_draw_value(False)
        percent = Gtk.Label(label="—")
        percent.set_width_chars(5)
        percent.set_xalign(1)
        row.pack_start(label, False, False, 0)
        row.pack_start(scale, True, True, 0)
        row.pack_start(percent, False, False, 0)
        box.pack_start(row, False, False, 0)
        pending = [None]

        def changed(slider):
            value = round(slider.get_value())
            percent.set_text(str(value) + "%")
            if pending[0]:
                GLib.source_remove(pending[0])

            def apply():
                background(lambda: run("wpctl", "set-volume", target, str(value) + "%"))
                pending[0] = None
                return False

            pending[0] = GLib.timeout_add(35, apply)

        def initial():
            result = run("wpctl", "get-volume", target)
            match = re.search(r"Volume:\s*([\d.]+)", result.stdout)

            def bind():
                if match:
                    value = min(100, float(match[1]) * 100)
                    scale.set_value(value)
                    percent.set_text(str(round(value)) + "%")
                    scale.connect("value-changed", changed)
                else:
                    scale.set_sensitive(False)
                return False

            GLib.idle_add(bind)

        background(initial)

    add_volume_row("@DEFAULT_AUDIO_SINK@", "输出", "Output")
    add_volume_row("@DEFAULT_AUDIO_SOURCE@", "输入", "Input")

else:
    status = Gtk.Label(label=translate("正在加载 Wi-Fi…", "Loading Wi-Fi…"))
    box.pack_start(status, False, False, 0)
    networks = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
    scroll = Gtk.ScrolledWindow()
    scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    WIDTH = 300
    scroll.set_min_content_width(WIDTH)
    scroll.set_max_content_width(WIDTH)
    scroll.set_propagate_natural_width(False)
    scroll.set_min_content_height(160)
    scroll.set_max_content_height(760)
    scroll.set_propagate_natural_height(True)
    scroll.add(networks)
    box.pack_start(scroll, True, True, 0)

    def connect(ssid):
        status.set_text(translate("正在连接 ", "Connecting to ") + ssid + "…")

        def worker():
            result = run("nmcli", "--wait", "12", "device", "wifi", "connect", ssid)
            if result.returncode and any(
                x in result.stderr.lower() for x in ["password", "secrets"]
            ):
                GLib.idle_add(password, ssid)
            else:
                GLib.idle_add(
                    status.set_text,
                    translate("已连接 ", "Connected to ") + ssid
                    if result.returncode == 0
                    else result.stderr.strip(),
                )

        background(worker)

    def password(ssid):
        entry = Gtk.Entry()
        entry.set_visibility(False)
        entry.set_placeholder_text(
            translate("输入 Wi-Fi 密码后按回车", "Wi-Fi password · press Enter")
        )

        def submit(e):
            secret = e.get_text()
            entry.destroy()
            status.set_text(translate("正在连接…", "Connecting…"))

            def worker():
                result = run(
                    "nmcli",
                    "--wait",
                    "20",
                    "device",
                    "wifi",
                    "connect",
                    ssid,
                    "password",
                    secret,
                )
                GLib.idle_add(
                    status.set_text,
                    translate("已连接 ", "Connected to ") + ssid
                    if result.returncode == 0
                    else result.stderr.strip(),
                )

            background(worker)

        entry.connect("activate", submit)
        box.pack_start(entry, False, False, 0)
        entry.show()
        entry.grab_focus()

    def populate(result, scanning):
        if result.returncode:
            status.set_text(result.stderr.strip())
            return False
        for child in networks.get_children():
            child.destroy()
        for ssid in dict.fromkeys(s for s in result.stdout.splitlines() if s):
            button = Gtk.Button(label=ssid)
            button.set_halign(Gtk.Align.FILL)
            text = button.get_child()
            text.set_ellipsize(Pango.EllipsizeMode.END)
            text.set_max_width_chars(24)
            button.set_tooltip_text(ssid)
            button.connect("clicked", lambda b, s=ssid: connect(s))
            networks.pack_start(button, False, False, 0)
        networks.show_all()
        status.set_text(
            translate("Wi-Fi · 正在后台扫描…", "Wi-Fi · Scanning…")
            if scanning
            else translate("Wi-Fi · 列表已更新", "Wi-Fi · Updated")
        )
        return False

    def load():
        cached = run(
            "nmcli",
            "--escape",
            "no",
            "-g",
            "SSID",
            "device",
            "wifi",
            "list",
            "--rescan",
            "no",
        )
        GLib.idle_add(populate, cached, True)
        fresh = run(
            "nmcli",
            "--escape",
            "no",
            "-g",
            "SSID",
            "device",
            "wifi",
            "list",
            "--rescan",
            "yes",
        )
        GLib.idle_add(populate, fresh, False)

    background(load)


def set_arrows(widget):
    widget.connect("enter-notify-event", arrow_cursor)
    widget.connect("realize", arrow_cursor)
    if isinstance(widget, Gtk.Container):
        for child in widget.get_children():
            set_arrows(child)


set_arrows(box)
w.show_all()
Gtk.main()
