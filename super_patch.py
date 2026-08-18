import re

with open('/opt/autovless/bot.py', 'r', encoding='utf-8') as f:
    code = f.read()

# کدهای موتور v2rayNG (بدون هیچ کاراکتر n\ دردسرساز)
opt_lines = [
    "@app.on_callback_query(filters.regex(r'^opt_speed$'))",
    "async def optimize_speed_callback(client, cq):",
    "    try:",
    "        text = cq.message.text or cq.message.caption",
    "        import re, asyncio",
    "        configs = re.findall(r'vless://\\S+', text)",
    "        if not configs:",
    "            return await cq.answer('هیچ کانفیگی پیدا نشد!', show_alert=True)",
    "        await cq.answer('⏳ در حال بهینه‌سازی...', show_alert=False)",
    "        messages_to_send = []",
    "        current_msg = '🚀 <b>کانفیگ‌های سازگار با v2rayNG:</b>' + chr(10) + chr(10)",
    "        for conf in configs:",
    "            clean_conf = re.sub(r'&fp=[^&#]*', '', conf)",
    "            clean_conf = re.sub(r'&alpn=[^&#]*', '', clean_conf)",
    "            payload = 'fp=random&alpn=h2,http%2F1.1'",
    "            new_url = clean_conf.replace('?', f'?{payload}&') if '?' in clean_conf else clean_conf",
    "            safe_url = new_url.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')",
    "            chunk = f'<code>{safe_url}</code>' + chr(10) + chr(10)",
    "            if len(current_msg) + len(chunk) > 3800:",
    "                messages_to_send.append(current_msg)",
    "                current_msg = chunk",
    "            else:",
    "                current_msg += chunk",
    "        current_msg += '✅ <i>پینگ و سرعت بهینه‌سازی شد.</i>' + chr(10) + '💡 <b>نکته مهم:</b> برای ضد فیلتر در v2rayNG گزینه Enable Fragment را روشن کنید.'",
    "        messages_to_send.append(current_msg)",
    "        try:",
    "            await cq.message.edit_reply_markup(reply_markup=None)",
    "        except:",
    "            pass",
    "        for msg in messages_to_send:",
    "            await client.send_message(cq.from_user.id, msg, parse_mode=enums.ParseMode.HTML)",
    "            await asyncio.sleep(0.3)",
    "    except Exception as e:",
    "        await client.send_message(cq.from_user.id, f'❌ خطا:' + chr(10) + f'<code>{str(e)}</code>', parse_mode=enums.ParseMode.HTML)"
]

if "optimize_speed_callback" not in code:
    code = code.replace("# ------------------------------------------------------------- navigation", "# ------------------------------------------------------------- navigation\n" + chr(10).join(opt_lines) + "\n")

# نصب دکمه‌های بهینه‌ساز
old_btn1 = "kb = InlineKeyboardMarkup([[InlineKeyboardButton(b['back'], callback_data='panel')]])\n        await edit(cq.message, tx.sign(chunk), kb)"
new_btn1 = "kb = InlineKeyboardMarkup([[InlineKeyboardButton('🚀 بهینه‌سازی v2rayNG', callback_data='opt_speed')], [InlineKeyboardButton(b['back'], callback_data='panel')]])\n        await edit(cq.message, tx.sign(chunk), kb)"
code = code.replace(old_btn1, new_btn1)

old_btn2 = "await client.send_message(uid, tx.sign('\\n'.join(tail)),\n                              parse_mode=enums.ParseMode.HTML,\n                              disable_web_page_preview=True)"
new_btn2 = "kb_opt = InlineKeyboardMarkup([[InlineKeyboardButton('🚀 بهینه‌سازی v2rayNG', callback_data='opt_speed')]])\n    await client.send_message(uid, tx.sign('\\n'.join(tail)), reply_markup=kb_opt, parse_mode=enums.ParseMode.HTML, disable_web_page_preview=True)"
code = code.replace(old_btn2, new_btn2)

# موتور واقعیِ ارسال همگانی (بدون کاراکتر دردسرساز)
broadcast_lines = [
    "        if mode == 'await_adm_broadcast':",
    "            states.pop(uid, None)",
    "            m = await message.reply_text('⏳ <b>در حال استخراج لیست...</b>', parse_mode=enums.ParseMode.HTML)",
    "            import sqlite3, asyncio",
    "            try:",
    "                conn = sqlite3.connect('/opt/autovless/db.sqlite3')",
    "                cursor = conn.cursor()",
    "                users = []",
    "                for table in ['users', 'user', 'panel', 'profiles']:",
    "                    try:",
    "                        for col in ['uid', 'user_id', 'id']:",
    "                            try:",
    "                                res = cursor.execute(f'SELECT {col} FROM {table}').fetchall()",
    "                                if res: users.extend([r[0] for r in res])",
    "                            except: pass",
    "                    except: pass",
    "                conn.close()",
    "                users = list(set(users))",
    "                if not users:",
    "                    return await m.edit_text('❌ لیست کاربران خالی است.')",
    "                await m.edit_text(f'⏳ <b>ارسال به {len(users)} کاربر...</b>' + chr(10) + 'صبور باشید...', parse_mode=enums.ParseMode.HTML)",
    "                success, failed = 0, 0",
    "                for user_id in users:",
    "                    try:",
    "                        await client.copy_message(chat_id=user_id, from_chat_id=message.chat.id, message_id=message.id)",
    "                        success += 1",
    "                        await asyncio.sleep(0.05)",
    "                    except:",
    "                        failed += 1",
    "                await m.edit_text(f'✅ <b>پایان!</b>' + chr(10) + f'🎯 دریافت: {success}' + chr(10) + f'❌ بلاک: {failed}' + chr(10) + f'👥 کل: {len(users)}', parse_mode=enums.ParseMode.HTML)",
    "            except Exception as e:",
    "                await m.edit_text(f'❌ خطا:' + chr(10) + f'<code>{str(e)}</code>', parse_mode=enums.ParseMode.HTML)",
    "            return"
]

code = re.sub(r"        if mode == 'await_adm_broadcast':.*?return", chr(10).join(broadcast_lines), code, flags=re.DOTALL)

with open('/opt/autovless/bot.py', 'w', encoding='utf-8') as f:
    f.write(code)
