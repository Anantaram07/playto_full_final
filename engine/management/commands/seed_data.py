from django.core.management.base import BaseCommand
from engine.models import Merchant,LedgerEntry
class Command(BaseCommand):
    def handle(self,*args,**kwargs):
        m,_=Merchant.objects.get_or_create(name='Demo Merchant',email='demo@test.com')
        if not LedgerEntry.objects.filter(merchant=m).exists():
            LedgerEntry.objects.create(merchant=m,entry_type='credit',amount_paise=100000)
        self.stdout.write('Seeded')
