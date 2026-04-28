"""
generate_data.py — генерация 500 трейдеров + ~500 транзакций в SQLite через Django ORM
"""
import os, sys, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'crypto_django.settings')
sys.path.insert(0, '/home/claude/crypto_django')
django.setup()

import numpy as np
from datetime import datetime, timedelta
from faker import Faker
from analytics.models import Asset, Trader, Transaction

fake = Faker(['ru_RU', 'en_US', 'de_DE', 'zh_CN', 'ja_JP'])
np.random.seed(42)

print("🗑  Очистка старых данных...")
Transaction.objects.all().delete()
Trader.objects.all().delete()
Asset.objects.all().delete()

# ── Assets ──────────────────────────────────────────────────────────────────
ASSETS = [
    ('BTC', 'Bitcoin'),
    ('ETH', 'Ethereum'),
    ('SOL', 'Solana'),
    ('ADA', 'Cardano'),
    ('DOGE', 'Dogecoin'),
]
assets = []
for ticker, name in ASSETS:
    a = Asset.objects.create(ticker=ticker, name=name)
    assets.append(a)
print(f"✅ Создано {len(assets)} активов")

# ── 500 Traders ──────────────────────────────────────────────────────────────
COUNTRIES = ['Kazakhstan', 'Russia', 'USA', 'Germany', 'UAE', 'UK',
             'Turkey', 'China', 'Japan', 'Brazil']
traders = []
emails_used = set()
print("⏳ Генерация 500 трейдеров...")
while len(traders) < 500:
    email = fake.unique.email()
    if email in emails_used:
        continue
    emails_used.add(email)
    reg_date = fake.date_between(start_date='-3y', end_date='today')
    balance = round(float(np.random.lognormal(9, 1.5)), 2)  # realistic spread
    t = Trader(
        name=fake.name(),
        email=email,
        country=np.random.choice(COUNTRIES),
        registered_at=reg_date,
        is_active=np.random.choice([True, False], p=[0.85, 0.15]),
        balance_usd=balance,
    )
    traders.append(t)

Trader.objects.bulk_create(traders, batch_size=200)
traders = list(Trader.objects.all())
print(f"✅ Создано {len(traders)} трейдеров")

# ── Transactions (~500 rows, realistic price simulation) ────────────────────
# Base prices & walk parameters per asset
BASE_PRICES = {'BTC': 35000, 'ETH': 2000, 'SOL': 80, 'ADA': 0.45, 'DOGE': 0.08}
VOLS       = {'BTC': 300,   'ETH': 50,   'SOL': 4,  'ADA': 0.03, 'DOGE': 0.005}

start = datetime.now() - timedelta(days=500)
statuses = ['Success', 'Pending', 'Failed']
status_p  = [0.80, 0.15, 0.05]
tx_types  = ['Buy', 'Sell']

print("⏳ Генерация транзакций...")
txs = []
for asset in assets:
    price = BASE_PRICES[asset.ticker]
    vol_sd = VOLS[asset.ticker]
    for i in range(100):  # 100 per asset = 500 total
        dt = start + timedelta(days=i * (500 / 100))
        price += np.random.normal(0, vol_sd)
        price = max(price, vol_sd * 0.5)
        daily_ch = round(float(np.random.normal(0, 3)), 2)
        volume   = round(float(np.random.uniform(1e6, 5e7)), 2)
        trader   = traders[np.random.randint(0, len(traders))]
        txs.append(Transaction(
            trader=trader,
            asset=asset,
            dt=dt,
            tx_type=np.random.choice(tx_types),
            close_price=round(price, 2),
            volume=volume,
            daily_change=daily_ch,
            tx_count=int(np.random.poisson(500)),
            status=np.random.choice(statuses, p=status_p),
        ))

Transaction.objects.bulk_create(txs, batch_size=200)
print(f"✅ Создано {Transaction.objects.count()} транзакций")
print("\n🎉 База данных успешно заполнена!")
