from django.test import TestCase
from .models import Merchant,LedgerEntry
class SmokeTest(TestCase):
    def test_create(self):
        m=Merchant.objects.create(name='A',email='a@test.com')
        LedgerEntry.objects.create(merchant=m,entry_type='credit',amount_paise=10000)
        self.assertEqual(Merchant.objects.count(),1)
