#!/usr/bin/env python3
import subprocess as sp
import sys

def run(*args):
    return sp.run(args, text=True, capture_output=True)

def menu(prompt, items=(), password=False):
    args=['fuzzel','--dmenu','--anchor=top-right','--x-margin=12','--y-margin=36',
          '--width=34','--lines='+str(min(len(items),10)), '--font=Cantarell:size=11',
          '--background-color=f7f8faf8','--text-color=454b53ff',
          '--selection-color=e0e9f2ff','--selection-text-color=334b63ff',
          '--border-color=dce0e5ff','--border-width=1','--border-radius=10',
          '--horizontal-pad=14','--vertical-pad=10','--prompt='+prompt]
    if password: args+=['--password']
    elif items: args+=['--only-match']
    result=sp.run(args,input='\n'.join(items),text=True,capture_output=True)
    return result.stdout.strip() if result.returncode==0 else ''

def notify(text): run('notify-send','Waybar',text)

if sys.argv[1]=='audio':
    state=run('wpctl','get-volume','@DEFAULT_AUDIO_SINK@').stdout.strip()
    action=menu('音量  '+state+'  ',['增加 5%','降低 5%','静音 / 取消静音','25%','50%','75%','100%'])
    if action=='增加 5%': result=run('wpctl','set-volume','-l','1','@DEFAULT_AUDIO_SINK@','5%+')
    elif action=='降低 5%': result=run('wpctl','set-volume','@DEFAULT_AUDIO_SINK@','5%-')
    elif action=='静音 / 取消静音': result=run('wpctl','set-mute','@DEFAULT_AUDIO_SINK@','toggle')
    elif action: result=run('wpctl','set-volume','@DEFAULT_AUDIO_SINK@',action)
    else: sys.exit()
    if result.returncode: notify(result.stderr.strip())
else:
    result=run('nmcli','--escape','no','-g','SSID','device','wifi','list','--rescan','auto')
    if result.returncode: notify(result.stderr.strip()); sys.exit(1)
    ssids=list(dict.fromkeys(s for s in result.stdout.splitlines() if s))
    off='关闭 Wi-Fi'; on='开启 Wi-Fi'
    action=menu('Wi-Fi  ',[on,off]+ssids)
    if not action: sys.exit()
    if action in (on,off): result=run('nmcli','radio','wifi','on' if action==on else 'off')
    else:
        result=run('nmcli','--wait','12','device','wifi','connect',action)
        if result.returncode and ('password' in result.stderr.lower() or 'secrets' in result.stderr.lower()):
            password=menu('Wi-Fi 密码  ',password=True)
            if not password: sys.exit()
            result=run('nmcli','--wait','20','device','wifi','connect',action,'password',password)
    notify('已连接 '+action if result.returncode==0 and action in ssids else ('已更新 Wi-Fi 状态' if result.returncode==0 else result.stderr.strip()))
