from django.contrib import admin
from .models import Asset, Trader, Transaction

@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ['ticker', 'name']

@admin.register(Trader)
class TraderAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'country', 'balance_usd', 'is_active', 'registered_at']
    list_filter = ['is_active', 'country']
    search_fields = ['name', 'email']
    list_editable = ['is_active', 'balance_usd']

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['trader', 'asset', 'dt', 'tx_type', 'close_price', 'status']
    list_filter = ['status', 'tx_type', 'asset']
    search_fields = ['trader__name']
    date_hierarchy = 'dt'
