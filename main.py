import time
import requests
import pandas as pd
import pandas_ta as ta
from telegram import Bot
from threading import Thread

# === تنظیمات اولیه ===
TELEGRAM_BOT_TOKEN = '8205588179:AAFsG5kpruTQbv9lPwmoZoz_Y9XL3ErTpCY'
CHAT_ID = '94618485'

bot = Bot(token=TELEGRAM_BOT_TOKEN)

# === توابع ===
def get_top_coins(limit=50):
    url = f"https://api.coingecko.com/api/v3/coins/markets"
    params = {
        'vs_currency': 'usd',
        'order': 'market_cap_desc',
        'per_page': limit,
        'page': 1,
        'sparkline': 'false'
    }
    response = requests.get(url, params=params)
    return response.json()

def get_ohlc(coin_id):
    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart"
    params = {
        'vs_currency': 'usd',
        'days': '7',
        'interval': 'hourly'
    }
    response = requests.get(url, params=params)
    prices = response.json().get('prices', [])
    df = pd.DataFrame(prices, columns=['time', 'price'])
    df['price'] = df['price'].astype(float)
    return df

def analyze_coin(coin_id, symbol):
    try:
        df = get_ohlc(coin_id)
        df['rsi'] = ta.rsi(df['price'], length=14)
        macd = ta.macd(df['price'])
        df = pd.concat([df, macd], axis=1)

        last = df.iloc[-1]

        signal = []
        if last['rsi'] < 30:
            signal.append('🔻 RSI پایین (اشباع فروش)')
        if last['MACD_12_26_9'] > last['MACDs_12_26_9']:
            signal.append('📈 کراس مثبت MACD')

        if signal:
            message = f"\n🚀 تحلیل ارز {symbol.upper()}\n"
            message += f"قیمت فعلی: ${round(last['price'], 4)}\n"
            message += f"سیگنال‌ها: {' | '.join(signal)}\n"
            return message
    except:
        return None

def analyze_all():
    coins = get_top_coins(limit=100)
    all_signals = []
    for coin in coins:
        coin_id = coin['id']
        symbol = coin['symbol']
        result = analyze_coin(coin_id, symbol)
        if result:
            all_signals.append(result)
            time.sleep(1)  # جلوگیری از بلاک شدن API

    if all_signals:
        message = '\n'.join(all_signals)
        bot.send_message(chat_id=CHAT_ID, text=f"📊 سیگنال‌های جدید:\n{message}")
    else:
        bot.send_message(chat_id=CHAT_ID, text="📉 سیگنالی پیدا نشد. (بازار خنثی)")

def run_every(hours=4):
    while True:
        analyze_all()
        time.sleep(hours * 3600)

# === اجرای تحلیل در بک‌گراند ===
th = Thread(target=run_every, args=(4,))  # هر ۴ ساعت یک بار تحلیل
th.start()
