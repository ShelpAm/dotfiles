#!/usr/bin/env python3
import gi
import subprocess as sp
import threading
import sys
import re
import json
import socket
import os
gi.require_version('Gtk','3.0')
gi.require_version('GtkLayerShell','0.1')
from gi.repository import Gtk, Gdk, GLib, GtkLayerShell as Layer

def run(*args):
    return sp.run(args,text=True,capture_output=True)
def background(fn): threading.Thread(target=fn,daemon=True).start()


# Follow the desktop session's message locale, with English fallback.
def translate(zh, en):
    language = (os.environ.get('LC_ALL') or os.environ.get('LANGUAGE', '').split(':')[0]
                or os.environ.get('LC_MESSAGES') or os.environ.get('LANG', 'en'))
    return zh if language.lower().startswith('zh') else en

mode=sys.argv[1]
# A second click toggles the existing popup instead of creating another.
address=os.path.join(os.environ.get('XDG_RUNTIME_DIR','/run/user/'+str(os.getuid())), 'waybar-status-'+mode+'.sock')
control=socket.socket(socket.AF_UNIX,socket.SOCK_DGRAM)
try:
    control.connect(address)
    control.send(b'close')
    sys.exit(0)
except OSError:
    control.close()
try: os.unlink(address)
except FileNotFoundError: pass
control=socket.socket(socket.AF_UNIX,socket.SOCK_DGRAM)
control.bind(address)
w=Gtk.Window()
w.set_resizable(False)
w.set_border_width(0)
Layer.init_for_window(w)
Layer.set_layer(w,Layer.Layer.OVERLAY)
Layer.set_anchor(w,Layer.Edge.TOP,True)
Layer.set_anchor(w,Layer.Edge.LEFT,True)
width=184 if mode=='audio' else 286
left=1000
top=34
try:
    cursor=json.loads(run('hyprctl','-j','cursorpos').stdout)
    monitors=json.loads(run('hyprctl','-j','monitors').stdout)
    monitor=next(m for m in monitors if m['x'] <= cursor['x'] < m['x']+m['width']/m['scale'] and m['y'] <= cursor['y'] < m['y']+m['height']/m['scale'])
    display=Gdk.Display.get_default()
    for i in range(display.get_n_monitors()):
        gm=display.get_monitor(i)
        if gm.get_geometry().x==monitor['x']:
            Layer.set_monitor(w,gm)
            break
    left=max(8,min(int(cursor['x']-monitor['x']-width/2),int(monitor['width']/monitor['scale'])-width-8))
    top=int(monitor.get('reserved',[0,30,0,0])[1])+4
except (ValueError,KeyError,StopIteration): pass
Layer.set_margin(w,Layer.Edge.TOP,top)
Layer.set_margin(w,Layer.Edge.LEFT,left)
Layer.set_keyboard_mode(w,Layer.KeyboardMode.ON_DEMAND)
w.set_name('status-popup')
w.connect('destroy',Gtk.main_quit)
w.connect('key-press-event',lambda win,e: (win.destroy() or True) if e.keyval==Gdk.KEY_Escape else False)
def close_requested(source,condition):
    control.recv(64)
    w.destroy()
    return False
GLib.io_add_watch(control,GLib.IO_IN,close_requested)
def cleanup(*args):
    control.close()
    try: os.unlink(address)
    except FileNotFoundError: pass
w.connect('destroy',cleanup)
css=Gtk.CssProvider()
css.load_from_data(b'''
#status-popup { background: #f7f8fa; border: 1px solid #dce0e5; border-radius: 10px; }
#popup-content { padding: 8px 10px; }
button { background: transparent; border: none; box-shadow: none; color: #454b53; padding: 8px; }
button:hover { background: #e0e9f2; }
label { color: #454b53; font-family: Cantarell; font-size: 13px; }
scale { padding: 8px; }
scale trough { min-height: 4px; background: #d9dee5; border: none; border-radius: 3px; }
scale highlight { background: #7a94ae; border: none; border-radius: 3px; }
scale slider { background: white; border: 1px solid #aebac7; min-width: 12px; min-height: 12px; border-radius: 50%; }
''')
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(),css,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=2)
box.set_name('popup-content')
w.add(box)
if mode=='audio':
    scale=Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL,0,100,1)
    scale.set_size_request(162,24)
    scale.set_draw_value(False)
    box.pack_start(scale,False,False,0)
    def initial():
        result=run('wpctl','get-volume','@DEFAULT_AUDIO_SINK@')
        match=re.search(r'Volume:\s*([\d.]+)',result.stdout)
        if match: GLib.idle_add(scale.set_value,min(100,float(match[1])*100))
        def bind_changes():
            scale.connect('value-changed',changed)
            return False
        GLib.idle_add(bind_changes)
    pending=[None]
    def changed(slider):
        if pending[0]: GLib.source_remove(pending[0])
        def apply():
            value=round(slider.get_value())
            background(lambda: run('wpctl','set-volume','@DEFAULT_AUDIO_SINK@',str(value)+'%'))
            pending[0]=None
            return False
        pending[0]=GLib.timeout_add(35,apply)
    background(initial)
else:
    status=Gtk.Label(label=translate('正在加载 Wi-Fi…', 'Loading Wi-Fi…'))
    box.pack_start(status,False,False,0)
    networks=Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
    scroll=Gtk.ScrolledWindow()
    scroll.set_policy(Gtk.PolicyType.NEVER,Gtk.PolicyType.AUTOMATIC)
    scroll.set_min_content_width(260)
    scroll.set_max_content_height(380)
    scroll.set_propagate_natural_height(True)
    scroll.add(networks)
    box.pack_start(scroll,True,True,0)
    def connect(ssid):
        status.set_text(translate('正在连接 ', 'Connecting to ')+ssid+'…')
        def worker():
            result=run('nmcli','--wait','12','device','wifi','connect',ssid)
            if result.returncode and any(x in result.stderr.lower() for x in ['password','secrets']):
                GLib.idle_add(password,ssid)
            else: GLib.idle_add(status.set_text,translate('已连接 ', 'Connected to ')+ssid if result.returncode==0 else result.stderr.strip())
        background(worker)
    def password(ssid):
        entry=Gtk.Entry();entry.set_visibility(False);entry.set_placeholder_text(translate('输入 Wi-Fi 密码后按回车', 'Wi-Fi password · press Enter'))
        def submit(e):
            secret=e.get_text();entry.destroy();status.set_text(translate('正在连接…', 'Connecting…'))
            def worker():
                result=run('nmcli','--wait','20','device','wifi','connect',ssid,'password',secret)
                GLib.idle_add(status.set_text,translate('已连接 ', 'Connected to ')+ssid if result.returncode==0 else result.stderr.strip())
            background(worker)
        entry.connect('activate',submit);box.pack_start(entry,False,False,0);entry.show();entry.grab_focus()
    def populate(result,scanning):
        if result.returncode: status.set_text(result.stderr.strip());return False
        for child in networks.get_children(): child.destroy()
        for ssid in dict.fromkeys(s for s in result.stdout.splitlines() if s):
            button=Gtk.Button(label=ssid);button.set_halign(Gtk.Align.FILL)
            button.connect('clicked',lambda b,s=ssid:connect(s))
            networks.pack_start(button,False,False,0)
        networks.show_all()
        status.set_text(translate('Wi-Fi · 正在后台扫描…', 'Wi-Fi · Scanning…') if scanning else translate('Wi-Fi · 列表已更新', 'Wi-Fi · Updated'))
        return False
    def load():
        cached=run('nmcli','--escape','no','-g','SSID','device','wifi','list','--rescan','no')
        GLib.idle_add(populate,cached,True)
        fresh=run('nmcli','--escape','no','-g','SSID','device','wifi','list','--rescan','yes')
        GLib.idle_add(populate,fresh,False)
    background(load)
w.show_all()
Gtk.main()
