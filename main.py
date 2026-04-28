"""
main.py — Практическая работа 2: Анализ криптовалютного рынка
Этап 2 (Pandas аналитика) + Этап 3 (Matplotlib визуализация)
"""
import os, sys, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'crypto_django.settings')
sys.path.insert(0, os.path.dirname(__file__))
django.setup()

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from analytics.models import Transaction

# ── Загрузка данных через Django ORM ────────────────────────────────────────
print("📥 Загрузка данных из SQLite...")
qs = Transaction.objects.select_related('trader', 'asset').values(
    'dt', 'trader__name', 'asset__ticker', 'asset__name',
    'close_price', 'volume', 'daily_change', 'tx_count', 'status', 'tx_type'
)
df = pd.DataFrame(list(qs))
df.columns = ['dt','trader_name','ticker','asset_name','close_price','volume',
              'daily_change','tx_count','status','tx_type']
df['dt'] = pd.to_datetime(df['dt'])
df['close_price'] = df['close_price'].astype(float)
df['volume'] = df['volume'].astype(float)
df['daily_change'] = df['daily_change'].astype(float)

print(f"✅ Загружено {len(df)} строк\n")

# ── Pandas аналитика ─────────────────────────────────────────────────────────
print("📊 Pandas аналитика:")
print("\n1. Скользящее среднее BTC (30 дней):")
btc = df[df['ticker']=='BTC'].sort_values('dt').copy()
btc['ma_30'] = btc['close_price'].rolling(30).mean()
print(btc[['dt','close_price','ma_30']].tail(5).to_string(index=False))

print("\n2. Сводная таблица: объём по активу и статусу:")
pivot = pd.pivot_table(df, values='volume', index='ticker',
                       columns='status', aggfunc='sum', fill_value=0)
print(pivot.to_string())

print("\n3. Процентное изменение цены BTC (pct_change):")
btc['pct_change'] = btc['close_price'].pct_change() * 100
print(btc[['dt','close_price','pct_change']].tail(5).to_string(index=False))

print("\n4. Очистка: пустые значения:")
print(f"   Nulls: {df.isnull().sum().sum()} | dtypes ok: {df['dt'].dtype}")

print("\n5. Агрегация по активам:")
agg = df.groupby('ticker').agg(
    avg_price=('close_price','mean'),
    total_vol=('volume','sum'),
    tx_cnt=('tx_count','sum')
).round(2)
print(agg.to_string())

# ── Matplotlib визуализация ──────────────────────────────────────────────────
plt.style.use('dark_background')
COLORS = ['#3b82f6','#f59e0b','#22c55e','#ef4444','#a78bfa']

# 1 – Line Chart
fig, ax = plt.subplots(figsize=(12, 5))
fig.patch.set_facecolor('#0f172a'); ax.set_facecolor('#0f172a')
ax.plot(btc['dt'], btc['close_price'], color='#f59e0b', alpha=0.4, lw=1, label='BTC Price')
ax.plot(btc['dt'], btc['ma_30'], color='#ef4444', lw=2.5, label='30-day MA')
ax.set_title('1. BTC Price Dynamics — Line Chart', color='white', fontsize=14, pad=10)
ax.legend(facecolor='#1e293b', labelcolor='white')
ax.tick_params(colors='#94a3b8'); ax.spines[:].set_color('#334155')
plt.tight_layout(); plt.savefig('1_line_chart.png', dpi=150); plt.close()
print("\n✅ 1_line_chart.png")

# 2 – Bar Chart
vol = df.groupby('ticker')['volume'].sum().sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(9, 5))
fig.patch.set_facecolor('#0f172a'); ax.set_facecolor('#0f172a')
bars = ax.bar(vol.index, vol.values, color=COLORS, edgecolor='#0f172a', lw=0.8)
ax.set_title('2. Trading Volume by Asset — Bar Chart', color='white', fontsize=14, pad=10)
for b, v in zip(bars, vol.values):
    ax.text(b.get_x()+b.get_width()/2, v*1.01, f'${v/1e9:.2f}B',
            ha='center', va='bottom', color='white', fontsize=9)
ax.tick_params(colors='#94a3b8'); ax.spines[:].set_color('#334155')
plt.tight_layout(); plt.savefig('2_bar_chart.png', dpi=150); plt.close()
print("✅ 2_bar_chart.png")

# 3 – Pie Chart
sc = df['status'].value_counts()
fig, ax = plt.subplots(figsize=(7, 6))
fig.patch.set_facecolor('#0f172a'); ax.set_facecolor('#0f172a')
wcolors = {'Success':'#22c55e','Pending':'#f59e0b','Failed':'#ef4444'}
wc = [wcolors.get(l,'#94a3b8') for l in sc.index]
wedges, texts, autotexts = ax.pie(sc, labels=sc.index, autopct='%1.1f%%',
    colors=wc, startangle=140, wedgeprops={'edgecolor':'#0f172a','linewidth':2})
for t in texts: t.set_color('white')
for at in autotexts: at.set_color('white'); at.set_fontsize(11)
ax.set_title('3. Transaction Status — Pie Chart', color='white', fontsize=14, pad=10)
plt.tight_layout(); plt.savefig('3_pie_chart.png', dpi=150); plt.close()
print("✅ 3_pie_chart.png")

# 4 – Scatter Plot
fig, ax = plt.subplots(figsize=(9, 5))
fig.patch.set_facecolor('#0f172a'); ax.set_facecolor('#0f172a')
ax.scatter(df['close_price'], df['tx_count'], alpha=0.35, color='#a78bfa', s=20)
ax.set_title('4. Price vs Tx Count — Scatter Plot', color='white', fontsize=14, pad=10)
ax.set_xlabel('Close Price ($)', color='#94a3b8')
ax.set_ylabel('Transaction Count', color='#94a3b8')
ax.tick_params(colors='#94a3b8'); ax.spines[:].set_color('#334155')
plt.tight_layout(); plt.savefig('4_scatter_plot.png', dpi=150); plt.close()
print("✅ 4_scatter_plot.png")

# 5 – Histogram
fig, ax = plt.subplots(figsize=(9, 5))
fig.patch.set_facecolor('#0f172a'); ax.set_facecolor('#0f172a')
ax.hist(df['close_price'], bins=40, color='#34d399', edgecolor='#0f172a', lw=0.5)
ax.set_title('5. Price Distribution — Histogram', color='white', fontsize=14, pad=10)
ax.set_xlabel('Price ($)', color='#94a3b8')
ax.tick_params(colors='#94a3b8'); ax.spines[:].set_color('#334155')
plt.tight_layout(); plt.savefig('5_histogram.png', dpi=150); plt.close()
print("✅ 5_histogram.png")

print("\n🎉 Все 5 графиков сгенерированы успешно!")
