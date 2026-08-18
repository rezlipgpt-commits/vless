# -*- coding: utf-8 -*-
import os

folder = '/opt/autovless'
for filename in os.listdir(folder):
    if filename.endswith('.py'):
        filepath = os.path.join(folder, filename)
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # شکار انواع حالت‌های نوشته شده با یا بدون نیم‌فاصله
        if 'ثانیه' in content:
            content = content.replace('میلی‌ثانیه', 'میلی‌ثانیه')
            content = content.replace('میلی ثانیه', 'میلی ثانیه')
            content = content.replace('ثانیه', 'ثانیه')
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ غلط املایی در فایل {filename} اصلاح شد!")

