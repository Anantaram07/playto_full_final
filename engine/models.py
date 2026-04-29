from django.db import models

class Merchant(models.Model):
    name=models.CharField(max_length=100)
    email=models.EmailField(unique=True)

class LedgerEntry(models.Model):
    TYPES=[('credit','credit'),('hold','hold'),('debit','debit'),('release','release')]
    merchant=models.ForeignKey(Merchant,on_delete=models.CASCADE)
    entry_type=models.CharField(max_length=20,choices=TYPES)
    amount_paise=models.BigIntegerField()
    created_at=models.DateTimeField(auto_now_add=True)

class Payout(models.Model):
    STATUS=[('pending','pending'),('processing','processing'),('completed','completed'),('failed','failed')]
    merchant=models.ForeignKey(Merchant,on_delete=models.CASCADE)
    amount_paise=models.BigIntegerField()
    status=models.CharField(max_length=20,choices=STATUS,default='pending')
    idempotency_key=models.CharField(max_length=100)
    attempts=models.IntegerField(default=0)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    class Meta:
        unique_together=('merchant','idempotency_key')
