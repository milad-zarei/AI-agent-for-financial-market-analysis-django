import os, re, json, time
from datetime import datetime
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from openai import OpenAI
from django.utils.dateparse import parse_datetime
from .models import Bulletin
load_dotenv()

KEYWORDS = ["طلای 18", "سکه امامی", "اونس", "بهار آزادی", "نیم سکه", "ربع سکه", "تتر"]
AD_WORDS = ["تخفیف", "ثبت نام", "ثبت‌نام", "عضویت", "کلیک", "t.me/+", "بیعانه"]
DIGIT_MAP = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩","01234567890123456789")
CHAR_MAP = str.maketrans({
    "ي": "ی",
    "ى": "ی",
    "ك": "ک",
    "ة": "ه",
    "ۀ": "ه",
    "ؤ": "و",
    "إ": "ا",
    "أ": "ا",
    "ٱ": "ا",
})

PRICE_KEYS = ["gold_18k_toman", "tether_toman", "bahar_azadi_toman", "emami_toman",
               "half_toman", "quarter_toman", "ounce_usd", "silver_toman"]
LABELS = {
    "gold_18k_toman":"طلای ۱۸ عیار", "emami_toman":"سکه امامی",
    "bahar_azadi_toman":"بهار آزادی", "half_toman":"نیم‌سکه",
    "quarter_toman":"ربع‌سکه", "tether_toman":"تتر", "ounce_usd":"اونس (USD)",
    "silver_toman":"نقره"
}
def normalize(txt):
    return (txt or "").translate(DIGIT_MAP).translate(CHAR_MAP)
def is_price_post(text):
    text = normalize(text)
    if any(w in text for w in AD_WORDS): return False
    return sum(k in text for k in KEYWORDS) >= 3 and len(re.findall(r"\d[\d,٬.]{3,}", text)) >= 4
def get_client():
    key = os.getenv("OPENROUTER_API_KEY")
    if not key: raise RuntimeError("کلید OPENROUTER_API_KEY را در .env تنظیم کنید.")
    return OpenAI(base_url="https://openrouter.ai/api/v1", api_key=key)
def fetch_posts():
    channel = os.getenv("TELEGRAM_CHANNEL", "ecogold_ir")
    url = f"https://t.me/s/{channel}"
    resp = requests.get(url, headers={"User-Agent":"Mozilla/5.0"}, timeout=25)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    result = []
    limit = int(os.getenv("POST_LIMIT", "20"))
    for msg in soup.select("div.tgme_widget_message")[-limit:]:
        el = msg.select_one("div.tgme_widget_message_text")
        if not el: continue
        text = el.get_text("\n", strip=True)
        if not is_price_post(text): continue
        date_el = msg.select_one("a.tgme_widget_message_date time")
        result.append({"id":msg.get("data-post"), "datetime":date_el.get("datetime") if date_el else None, "text":text})
    return result
def extract(text, client):
    prompt = """Extract prices from this Persian gold/coin/tether bulletin. Return JSON object only with keys:
gold_18k_toman,tether_toman,bahar_azadi_toman,emami_toman,half_toman,quarter_toman,ounce_usd,silver_toman,time_24h,date_jalali.
Price values must be strings with digits only and optional comma separators. Missing/ambiguous values are null.
Never guess. Do not convert Rial to Toman. If currency/unit is unclear, return null."""
    response = client.chat.completions.create(
        model=os.getenv("OPENROUTER_MODEL","openai/gpt-oss-20b"),
        messages=[{"role":"system","content":prompt},{"role":"user","content":text}],
        response_format={"type":"json_object"}, temperature=0
    )
    obj = json.loads(response.choices[0].message.content)
    if isinstance(obj, list): obj = next((x for x in obj if isinstance(x,dict)), {})
    if not isinstance(obj, dict): return {}
    return {k:obj.get(k) for k in PRICE_KEYS + ["time_24h","date_jalali"]}
def numeric(value):
    if value is None: return None
    s=normalize(str(value)).replace(",", "").replace("٬","").replace(" ","")
    s=re.sub(r"[^0-9.]", "", s)
    try: return float(s)
    except (ValueError, TypeError): return None
def sync_channel():
    posts = fetch_posts()
    client = get_client()
    created = 0
    for p in posts:
        post_id = p.get("id")
        if post_id and Bulletin.objects.filter(post_id=post_id).exists(): continue
        try: prices = extract(p["text"], client)
        except Exception: continue
        if sum(bool(prices.get(k)) for k in ["gold_18k_toman","emami_toman","tether_toman"]) < 2: continue
        dt = parse_datetime(p.get("datetime") or "")
        Bulletin.objects.create(post_id=post_id, published_at=dt, source_text=p["text"], prices=prices)
        created += 1
    return created
def price_trend(queryset):
    data = list(queryset.order_by("published_at"))
    trend={}
    for key,label in LABELS.items():
        vals=[numeric(b.prices.get(key)) for b in data]
        vals=[v for v in vals if v is not None]
        if len(vals)<2 or not vals[0]: continue
        trend[key]={"label":label,"first":vals[0],"last":vals[-1],"change":round((vals[-1]-vals[0])/vals[0]*100,2),"min":min(vals),"max":max(vals),"n":len(vals)}
    return trend
def advice_for_latest(queryset):
    latest=queryset.last()
    if not latest: return "هنوز داده‌ای ثبت نشده است. ابتدا دکمه دریافت/به‌روزرسانی را بزنید."
    try:
        client=get_client()
        trends=price_trend(queryset)
        prompt="""You are a cautious market commentary assistant, not a financial adviser.
Summarize in Persian in a concise format. Use only supplied values, do not invent facts or certainty.
Explain the trend period is limited to collected Telegram bulletins. Avoid definitive buy/sell commands and state key risks.
"""
        payload={"latest":latest.prices,"trend":trends,"bulletin_count":queryset.count()}
        r=client.chat.completions.create(model=os.getenv("OPENROUTER_MODEL","openai/gpt-oss-20b"),
            messages=[{"role":"system","content":prompt},{"role":"user","content":json.dumps(payload,ensure_ascii=False)}],
            temperature=0.25)
        return r.choices[0].message.content.strip()
    except Exception as ex:
        return f"تحلیل خودکار در دسترس نیست: {ex}"
