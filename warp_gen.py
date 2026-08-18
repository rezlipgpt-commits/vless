# -*- coding: utf-8 -*-
import subprocess
import urllib.request
import json
import datetime
import random
import string

def generate_keys():
    """تولید کلیدهای پرایوت و پابلیک با استفاده از هسته وایرگارد"""
    privkey = subprocess.check_output(['wg', 'genkey']).decode('utf-8').strip()
    pubkey = subprocess.check_output(['wg', 'pubkey'], input=privkey.encode('utf-8')).decode('utf-8').strip()
    return privkey, pubkey

def generate_random_string(length=22):
    letters_and_digits = string.ascii_letters + string.digits
    return ''.join(random.choice(letters_and_digits) for i in range(length))

def get_clean_endpoint():
    """الگوریتم انتخاب تصادفی آی‌پی‌های پنهان کلودفلر و پورت‌های فرعی"""
    subnets = ['188.114.96', '188.114.97', '188.114.98', '188.114.99', 
               '162.159.192', '162.159.193', '162.159.195']
    ports = [500, 854, 1701, 3138, 4500]
    
    ip = f"{random.choice(subnets)}.{random.randint(1, 250)}"
    port = random.choice(ports)
    return f"{ip}:{port}"

def create_warp_config():
    """ارتباط با API کلودفلر و ساخت کانفیگ اختصاصی و بهینه‌شده"""
    try:
        privkey, pubkey = generate_keys()
    except Exception as e:
        return None, "خطا: ابزار wireguard-tools روی سرور نصب نیست."

    url = "https://api.cloudflareclient.com/v0a884/reg"
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "okhttp/3.12.1",
        "CF-Client-Version": "a-6.11-2223"
    }
    
    data = {
        "key": pubkey,
        "install_id": generate_random_string(22),
        "fcm_token": generate_random_string(22),
        "tos": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S.000Z"),
        "model": "Android",
        "serial_number": generate_random_string(16),
        "locale": "en_US"
    }
    
    req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers, method='POST')
    try:
        with urllib.request.urlopen(req) as response:
            res_data = json.loads(response.read().decode('utf-8'))
            
        v4 = res_data['config']['interface']['addresses']['v4']
        v6 = res_data['config']['interface']['addresses']['v6']
        peer_pub = res_data['config']['peers'][0]['public_key']
        
        # استفاده از الگوریتم ما به جای اندپوینت مسدودِ کلودفلر
        clean_endpoint = get_clean_endpoint()
        
        config = f"""[Interface]
PrivateKey = {privkey}
Address = {v4}/32, {v6}/128
DNS = 1.1.1.1, 1.0.0.1
MTU = 1120

[Peer]
PublicKey = {peer_pub}
AllowedIPs = 0.0.0.0/0, ::/0
Endpoint = {clean_endpoint}
PersistentKeepalive = 15
"""
        return config, None
    except Exception as e:
        return None, f"خطا در ارتباط با سرور کلودفلر: {str(e)}"
