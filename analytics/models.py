from django.db import models


class Asset(models.Model):
    ticker = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.ticker} - {self.name}"

    class Meta:
        ordering = ['ticker']


class Trader(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    country = models.CharField(max_length=50)
    registered_at = models.DateField()
    is_active = models.BooleanField(default=True)
    balance_usd = models.DecimalField(max_digits=15, decimal_places=2, default=0)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['-registered_at']


class Transaction(models.Model):
    STATUS_CHOICES = [
        ('Success', 'Success'),
        ('Pending', 'Pending'),
        ('Failed', 'Failed'),
    ]
    TYPE_CHOICES = [
        ('Buy', 'Buy'),
        ('Sell', 'Sell'),
    ]

    trader = models.ForeignKey(Trader, on_delete=models.CASCADE, related_name='transactions')
    asset = models.ForeignKey(Asset, on_delete=models.CASCADE, related_name='transactions')
    dt = models.DateTimeField()
    tx_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    close_price = models.DecimalField(max_digits=18, decimal_places=2)
    volume = models.DecimalField(max_digits=20, decimal_places=2)
    daily_change = models.DecimalField(max_digits=10, decimal_places=2)
    tx_count = models.IntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Success')

    def __str__(self):
        return f"{self.trader.name} | {self.asset.ticker} | {self.dt.date()}"

    class Meta:
        ordering = ['-dt']
