import json
import base64
import io
from datetime import datetime, timedelta
from decimal import Decimal

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np
import pandas as pd

from django.db.models import Sum, Avg, Count, Max, Min
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Asset, Trader, Transaction


# ─── helpers ────────────────────────────────────────────────────────────────

def fig_to_b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=130, bbox_inches='tight',
                facecolor=fig.get_facecolor())
    buf.seek(0)
    return base64.b64encode(buf.read()).decode()


# ─── Dashboard ──────────────────────────────────────────────────────────────

def dashboard(request):
    total_traders = Trader.objects.count()
    active_traders = Trader.objects.filter(is_active=True).count()
    total_tx = Transaction.objects.count()
    total_volume = Transaction.objects.aggregate(s=Sum('volume'))['s'] or 0
    success_rate = Transaction.objects.filter(status='Success').count()
    success_pct = round(success_rate / total_tx * 100, 1) if total_tx else 0

    # Chart 1 – Line: price dynamics + 30-day MA
    qs = (Transaction.objects
          .filter(asset__ticker='BTC')
          .order_by('dt')
          .values('dt', 'close_price'))
    df = pd.DataFrame(list(qs))
    chart1 = ''
    if not df.empty:
        df['dt'] = pd.to_datetime(df['dt'])
        df = df.sort_values('dt')
        df['ma30'] = df['close_price'].astype(float).rolling(30).mean()
        fig, ax = plt.subplots(figsize=(10, 4), facecolor='#0f172a')
        ax.set_facecolor('#0f172a')
        ax.plot(df['dt'], df['close_price'].astype(float),
                color='#f59e0b', alpha=0.35, lw=1, label='BTC Price')
        ax.plot(df['dt'], df['ma30'],
                color='#ef4444', lw=2.5, label='30-day MA')
        ax.set_title('BTC Price Dynamics + 30-day Moving Average',
                     color='white', fontsize=13, pad=10)
        ax.tick_params(colors='#94a3b8')
        ax.spines[:].set_color('#334155')
        ax.legend(facecolor='#1e293b', labelcolor='white')
        chart1 = fig_to_b64(fig)
        plt.close(fig)

    # Chart 2 – Bar: volume by asset
    vol_qs = (Transaction.objects
              .values('asset__ticker')
              .annotate(total=Sum('volume'))
              .order_by('-total'))
    labels = [x['asset__ticker'] for x in vol_qs]
    vals = [float(x['total']) for x in vol_qs]
    fig, ax = plt.subplots(figsize=(8, 4), facecolor='#0f172a')
    ax.set_facecolor('#0f172a')
    colors = ['#3b82f6', '#06b6d4', '#8b5cf6', '#10b981', '#f59e0b']
    bars = ax.bar(labels, vals, color=colors[:len(labels)], edgecolor='#1e293b', linewidth=0.8)
    ax.set_title('Total Trading Volume by Asset', color='white', fontsize=13, pad=10)
    ax.tick_params(colors='#94a3b8')
    ax.spines[:].set_color('#334155')
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() * 1.01,
                f'{v/1e9:.1f}B', ha='center', va='bottom', color='white', fontsize=9)
    chart2 = fig_to_b64(fig)
    plt.close(fig)

    # Chart 3 – Pie: transaction status
    status_qs = (Transaction.objects
                 .values('status')
                 .annotate(cnt=Count('id')))
    s_labels = [x['status'] for x in status_qs]
    s_vals = [x['cnt'] for x in status_qs]
    fig, ax = plt.subplots(figsize=(6, 5), facecolor='#0f172a')
    ax.set_facecolor('#0f172a')
    wedge_colors = {'Success': '#22c55e', 'Pending': '#f59e0b', 'Failed': '#ef4444'}
    wcolors = [wedge_colors.get(l, '#94a3b8') for l in s_labels]
    wedges, texts, autotexts = ax.pie(
        s_vals, labels=s_labels, autopct='%1.1f%%',
        colors=wcolors, startangle=140,
        wedgeprops={'edgecolor': '#0f172a', 'linewidth': 2})
    for t in texts: t.set_color('white')
    for at in autotexts: at.set_color('white'); at.set_fontsize(10)
    ax.set_title('Transaction Status Distribution', color='white', fontsize=13, pad=10)
    chart3 = fig_to_b64(fig)
    plt.close(fig)

    # Chart 4 – Scatter: price vs tx_count
    sc_qs = Transaction.objects.values('close_price', 'tx_count')[:2000]
    sc_df = pd.DataFrame(list(sc_qs))
    fig, ax = plt.subplots(figsize=(8, 4), facecolor='#0f172a')
    ax.set_facecolor('#0f172a')
    if not sc_df.empty:
        ax.scatter(sc_df['close_price'].astype(float),
                   sc_df['tx_count'],
                   alpha=0.25, color='#a78bfa', s=12)
    ax.set_title('Price vs Transaction Count (Scatter)', color='white', fontsize=13, pad=10)
    ax.set_xlabel('Close Price ($)', color='#94a3b8')
    ax.set_ylabel('Tx Count', color='#94a3b8')
    ax.tick_params(colors='#94a3b8')
    ax.spines[:].set_color('#334155')
    chart4 = fig_to_b64(fig)
    plt.close(fig)

    # Chart 5 – Histogram: close_price distribution
    all_prices = list(Transaction.objects.values_list('close_price', flat=True))
    fig, ax = plt.subplots(figsize=(8, 4), facecolor='#0f172a')
    ax.set_facecolor('#0f172a')
    ax.hist([float(p) for p in all_prices], bins=40,
            color='#34d399', edgecolor='#0f172a', linewidth=0.5)
    ax.set_title('Price Distribution (Histogram)', color='white', fontsize=13, pad=10)
    ax.set_xlabel('Price ($)', color='#94a3b8')
    ax.tick_params(colors='#94a3b8')
    ax.spines[:].set_color('#334155')
    chart5 = fig_to_b64(fig)
    plt.close(fig)

    # Recent transactions
    recent_tx = Transaction.objects.select_related('trader', 'asset').order_by('-dt')[:15]

    # Top traders by volume
    top_traders = (Transaction.objects
                   .values('trader__name')
                   .annotate(vol=Sum('volume'), cnt=Count('id'))
                   .order_by('-vol')[:8])

    ctx = {
        'total_traders': total_traders,
        'active_traders': active_traders,
        'total_tx': total_tx,
        'total_volume': f"{float(total_volume)/1e9:.2f}B",
        'success_pct': success_pct,
        'chart1': chart1,
        'chart2': chart2,
        'chart3': chart3,
        'chart4': chart4,
        'chart5': chart5,
        'recent_tx': recent_tx,
        'top_traders': top_traders,
    }
    return render(request, 'analytics/dashboard.html', ctx)


# ─── Traders CRUD ───────────────────────────────────────────────────────────

def trader_list(request):
    q = request.GET.get('q', '')
    traders = Trader.objects.all()
    if q:
        traders = traders.filter(name__icontains=q)
    return render(request, 'analytics/trader_list.html',
                  {'traders': traders, 'q': q, 'total': Trader.objects.count()})


def trader_detail(request, pk):
    trader = get_object_or_404(Trader, pk=pk)
    txs = trader.transactions.select_related('asset').order_by('-dt')[:20]
    stats = trader.transactions.aggregate(
        total_vol=Sum('volume'),
        tx_count=Count('id'),
        avg_price=Avg('close_price'),
    )
    return render(request, 'analytics/trader_detail.html',
                  {'trader': trader, 'txs': txs, 'stats': stats})


def trader_create(request):
    if request.method == 'POST':
        from faker import Faker
        fake = Faker()
        name = request.POST.get('name', fake.name())
        email = request.POST.get('email', fake.email())
        country = request.POST.get('country', 'Kazakhstan')
        balance = request.POST.get('balance_usd', '10000')
        try:
            t = Trader.objects.create(
                name=name, email=email, country=country,
                registered_at=datetime.today().date(),
                balance_usd=Decimal(balance), is_active=True)
            return redirect('trader_detail', pk=t.pk)
        except Exception as e:
            return render(request, 'analytics/trader_form.html', {'error': str(e)})
    return render(request, 'analytics/trader_form.html', {'action': 'Добавить'})


def trader_edit(request, pk):
    trader = get_object_or_404(Trader, pk=pk)
    if request.method == 'POST':
        trader.name = request.POST.get('name', trader.name)
        trader.email = request.POST.get('email', trader.email)
        trader.country = request.POST.get('country', trader.country)
        trader.balance_usd = Decimal(request.POST.get('balance_usd', trader.balance_usd))
        trader.is_active = request.POST.get('is_active') == 'on'
        trader.save()
        return redirect('trader_detail', pk=trader.pk)
    return render(request, 'analytics/trader_form.html',
                  {'trader': trader, 'action': 'Редактировать'})


def trader_delete(request, pk):
    trader = get_object_or_404(Trader, pk=pk)
    if request.method == 'POST':
        trader.delete()
        return redirect('trader_list')
    return render(request, 'analytics/trader_confirm_delete.html', {'trader': trader})
