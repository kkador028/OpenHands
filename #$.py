import requests
from bs4 import BeautifulSoup
import json
import time
import os
from datetime import datetime

# ══════════════════════════════════════
#  إعدادات
# ══════════════════════════════════════
BOT_TOKEN   = "7623483738:AAFmpBlNAMkorfexu9auY91IePB5HxK6Fg0"
CHAT_IDS    = [6285454698, 0000000000]  # ضع ID صاحبك بدل الأصفار
DATA_FILE   = "bugcrowd_programs.json"
CHECK_EVERY = 3600

# ══════════════════════════════════════

def send_telegram(text):
    for chat_id in CHAT_IDS:
        try:
            requests.post(
                f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                json={
                    "chat_id": chat_id,
                    "text": text,
                    "parse_mode": "HTML"
                }
            )
        except Exception as e:
            print(f"خطأ: {e}")

def get_programs():
    programs = []
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        r = requests.get(
            "https://bugcrowd.com/programs",
            headers=headers,
            timeout=15
        )
        soup = BeautifulSoup(r.text, "html.parser")
        
        # سحب كل البرامج من الصفحة
        items = soup.find_all("div", class_="bc-panel")
        
        for item in items:
            link = item.find("a", href=True)
            name = item.find("h2") or item.find("h3") or item.find("strong")
            
            if link and name:
                programs.append({
                    "name": name.text.strip(),
                    "url": "https://bugcrowd.com" + link["href"]
                })
    except Exception as e:
        print(f"خطأ في السحب: {e}")
    
    return programs

def load_saved():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def check():
    print(f"[{datetime.now().strftime('%H:%M:%S')}] جاري الفحص...")
    
    current  = get_programs()
    saved    = load_saved()
    new_list = []

    for p in current:
        url = p.get("url", "")
        if url and url not in saved:
            new_list.append(p)
            saved[url] = True

    if new_list:
        for p in new_list:
            msg = (
                f"🚨 <b>برنامج جديد على Bugcrowd!</b>\n\n"
                f"📌 <b>الاسم:</b> {p['name']}\n"
                f"🔗 <b>الرابط:</b> {p['url']}\n"
                f"🕐 <b>الوقت:</b> {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            )
            send_telegram(msg)
            print(f"✅ جديد: {p['name']}")
        save_data(saved)
    else:
        print("لا يوجد برامج جديدة.")

def main():
    print("🚀 البوت شغّال!")
    send_telegram("✅ بوت مراقبة Bugcrowd شغّال!\nسأرسل لكم فور إضافة برنامج جديد 🎯")

    # أول تشغيل — حفظ القائمة الحالية
    if not os.path.exists(DATA_FILE):
        print("📥 حفظ القائمة الحالية...")
        programs = get_programs()
        saved = {p["url"]: True for p in programs if p.get("url")}
        save_data(saved)
        print(f"✅ تم حفظ {len(saved)} برنامج.")
        send_telegram(f"📊 تم رصد <b>{len(saved)}</b> برنامج موجود حالياً.\nأراقب من الآن ⚡️")

    while True:
        check()
        print(f"⏳ انتظار ساعة...")
        time.sleep(CHECK_EVERY)

main()
