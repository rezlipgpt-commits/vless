# -*- coding: utf-8 -*-
import base64
from urllib.parse import quote
import netutils as nu
import ipcache
from config import BRAND, SIGNATURE

WS_PATH = '/?ed=2560'

PROTOCOLS = {
    'vless-ws-tls':   {'name': 'VLESS',   'emoji': '\u26A1\uFE0F', 'tls': True},
    'vless-ws':       {'name': 'VLESS',   'emoji': '\U0001F7E1', 'tls': False},
}

def tag_for(proto_key, operator_code='auto', ms=None, colo=None, port=None, index=0):
    p = PROTOCOLS.get(proto_key, PROTOCOLS['vless-ws-tls'])
    op = nu.operator(operator_code)
    parts = [BRAND, p['emoji'] + ' ' + p['name'], op['emoji'] + ' ' + op['label']]
    if ms:
        parts.append(str(int(ms)) + 'ms')
    if colo:
        parts.append(colo)
    if port and port != 443:
        parts.append('\U0001F50C' + str(port))
        
    # اضافه کردن شماره برای یونیک شدن اسم کانفیگ و جلوگیری از حذف در v2rayNG
    parts.append(f"#{index}")
    return ' | '.join(parts)

def build_vless(user_uuid, host, address=None, port=443, tls=True, operator_code='auto', ms=None, colo=None, path=None, index=0):
    q = ['encryption=none', 'type=ws', 'host=' + host, 'path=' + quote(path or WS_PATH, safe='')]
    if tls:
        q += ['security=tls', 'sni=' + host, 'fp=chrome', 'alpn=http%2F1.1', 'allowInsecure=0']
    else:
        q += ['security=none']
    tag = tag_for('vless-ws-tls' if tls else 'vless-ws', operator_code, ms, colo, port, index)
    return f"vless://{user_uuid}@{address or host}:{port}?{'&'.join(q)}#{quote(tag)}"

def build_all(user_uuid, host, endpoints, operator_code='auto', trojan_password=None, include_direct=True):
    # خواندن در لحظه از دیتابیس لوکال برای سرعت جت
    real_ips = ipcache.best(limit=8)
    
    if not real_ips:
        real_ips = [
            {'address': '188.114.97.1', 'ms': 100, 'colo': 'CF'},
            {'address': '104.28.11.1', 'ms': 110, 'colo': 'CF'}
        ]
        
    while len(real_ips) < 8:
        real_ips.append(real_ips[-1].copy())
        
    out = []
    
    # ساخت 4 کانفیگ TLS (پورت 443) با شماره‌های 1 تا 4
    for i in range(4):
        e = real_ips[i]
        out.append(build_vless(user_uuid, host, e['address'], 443, True, operator_code, e.get('ms'), e.get('colo'), index=i+1))
        
    # ساخت 4 کانفیگ Non-TLS (پورت 80) با شماره‌های 5 تا 8
    for i in range(4, 8):
        e = real_ips[i]
        out.append(build_vless(user_uuid, host, e['address'], 80, False, operator_code, e.get('ms'), e.get('colo'), index=i+1))
            
    return out

def to_subscription(links):
    return base64.b64encode(chr(10).join(links).encode('utf-8')).decode('ascii')

def clash_yaml(links_meta, host):
    return "proxies: []\n# Clash output disabled for custom IP mode"
import urllib.parse
import json
import base64

def parse_link(link):
    try:
        link = link.strip()
        if not (link.startswith('vless://') or link.startswith('trojan://')):
            return None
        proto, rest = link.split('://', 1)
        main_part, tag = rest.split('#', 1) if '#' in rest else (rest, 'Config')
        tag = urllib.parse.unquote(tag)
        
        auth_host_port, query_str = main_part.split('?', 1) if '?' in main_part else (main_part, '')
        uuid_pwd, host_port = auth_host_port.split('@', 1) if '@' in auth_host_port else ('', auth_host_port)
        if ':' in host_port:
            server, port = host_port.split(':', 1)
        else:
            server, port = host_port, '443'
            
        query = dict(urllib.parse.parse_qsl(query_str))
        tls = query.get('security') == 'tls' or query.get('tls') == '1' or query.get('type') == 'tls'
        
        return {
            'proto': proto, 'tag': tag, 'server': server, 'port': int(port) if port.isdigit() else 443,
            'auth': uuid_pwd, 'tls': tls, 'sni': query.get('sni', server),
            'path': query.get('path', '/'), 'host': query.get('host', server)
        }
    except Exception:
        return None

def build_clash_yaml(links):
    lines = [
        "mode: rule", "ipv6: false", "allow-lan: false",
        "dns:", "  enable: true", "  enhanced-mode: fake-ip",
        "  nameserver: [1.1.1.1, 8.8.8.8]", "proxies:"
    ]
    names = []
    for link in links:
        p = parse_link(link)
        if not p: continue
        names.append(p['tag'])
        lines.append(f"  - name: '{p['tag']}'")
        lines.append(f"    type: {p['proto']}")
        lines.append(f"    server: {p['server']}")
        lines.append(f"    port: {p['port']}")
        if p['proto'] == 'vless':
            lines.append(f"    uuid: {p['auth']}")
        else:
            lines.append(f"    password: {p['auth']}")
        lines.append("    udp: true")
        lines.append(f"    tls: {'true' if p['tls'] else 'false'}")
        if p['tls']:
            lines.append("    skip-cert-verify: true")
            lines.append(f"    servername: {p['sni']}")
        lines.append("    network: ws")
        lines.append("    ws-opts:")
        lines.append(f"      path: \"{p['path']}\"")
        lines.append("      headers:")
        lines.append(f"        Host: {p['host']}")
        
    lines.append("proxy-groups:")
    lines.append("  - name: 🚀 AutoVless Smart")
    lines.append("    type: url-test")
    lines.append("    url: http://cp.cloudflare.com/generate_204")
    lines.append("    interval: 300")
    lines.append("    proxies:")
    for n in names: lines.append(f"      - '{n}'")
    lines.append("rules:")
    lines.append("  - DOMAIN-SUFFIX,ir,DIRECT")
    lines.append("  - GEOIP,IR,DIRECT")
    lines.append("  - MATCH,🚀 AutoVless Smart")
    return "\n".join(lines)

def build_singbox_json(links):
    outbounds = [
        {"type": "direct", "tag": "direct"},
        {"type": "block", "tag": "block"},
        {"type": "selector", "tag": "🚀 AutoVless Smart", "outbounds": []}
    ]
    names = []
    for link in links:
        p = parse_link(link)
        if not p: continue
        names.append(p['tag'])
        out = {
            "type": p['proto'],
            "tag": p['tag'],
            "server": p['server'],
            "server_port": p['port'],
            "transport": {
                "type": "ws", "path": p['path'], "headers": {"Host": p['host']}
            }
        }
        if p['proto'] == 'vless':
            out["uuid"] = p['auth']
        else:
            out["password"] = p['auth']
        if p['tls']:
            out["tls"] = {"enabled": True, "server_name": p['sni'], "insecure": True}
        outbounds.append(out)
        
    outbounds[2]["outbounds"] = names
    route = {"rules": [{"domain_suffix": [".ir"], "geoip": ["ir"], "outbound": "direct"}], "auto_detect_interface": True}
    return json.dumps({"outbounds": outbounds, "route": route}, indent=2)

def build_xray_json(links):
    outbounds = [{"protocol": "freedom", "tag": "direct"}, {"protocol": "blackhole", "tag": "block"}]
    for link in links:
        p = parse_link(link)
        if not p: continue
        out = {
            "tag": p['tag'],
            "protocol": p['proto'],
            "settings": {
                "vnext": [{"address": p['server'], "port": p['port'], "users": [{"id": p['auth'], "encryption": "none"}]}] if p['proto']=='vless' else {"servers": [{"address": p['server'], "port": p['port'], "password": p['auth']}]}
            },
            "streamSettings": {
                "network": "ws",
                "security": "tls" if p['tls'] else "none",
                "wsSettings": {"path": p['path'], "headers": {"Host": p['host']}}
            }
        }
        if p['tls']: out["streamSettings"]["tlsSettings"] = {"serverName": p['sni'], "allowInsecure": True}
        outbounds.append(out)
    
    routing = {"domainStrategy": "AsIs", "rules": [{"type": "field", "outboundTag": "direct", "domain": ["ext:geosite.dat:ir", "domain:ir"]}]}
    return json.dumps({"outbounds": outbounds, "routing": routing}, indent=2)

def build_sub_b64(links):
    joined = "\n".join(links)
    return base64.b64encode(joined.encode('utf-8')).decode('utf-8')
