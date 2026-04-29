from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from engine.models import Payout, LedgerEntry
import random


MAX_ATTEMPTS = 3


class Command(BaseCommand):
    help = "Process payouts with retry logic"

    def handle(self, *args, **kwargs):

        # Process new pending payouts
        pending = Payout.objects.filter(status="pending")

        for p in pending:
            p.status = "processing"
            p.attempts += 1
            p.save()

            result = random.randint(1, 100)

            if result <= 70:
                # Success
                p.status = "completed"
                p.save()

                LedgerEntry.objects.create(
                    merchant=p.merchant,
                    entry_type="debit",
                    amount_paise=p.amount_paise
                )

            elif result <= 90:
                # Failure
                p.status = "failed"
                p.save()

                LedgerEntry.objects.create(
                    merchant=p.merchant,
                    entry_type="release",
                    amount_paise=p.amount_paise
                )

            else:
                # Stay processing (simulate stuck)
                p.save()

        # Retry stuck processing payouts
        stuck_time = timezone.now() - timedelta(seconds=30)

        stuck = Payout.objects.filter(
            status="processing",
            updated_at__lt=stuck_time
        )

        for p in stuck:

            if p.attempts >= MAX_ATTEMPTS:
                # Final fail + refund
                p.status = "failed"
                p.save()

                LedgerEntry.objects.create(
                    merchant=p.merchant,
                    entry_type="release",
                    amount_paise=p.amount_paise
                )

                continue

            # Exponential backoff
            # attempt 1 = 30 sec
            # attempt 2 = 60 sec
            # attempt 3 = 120 sec

            retry_wait = 30 * (2 ** (p.attempts - 1))
            eligible_time = timezone.now() - timedelta(seconds=retry_wait)

            if p.updated_at < eligible_time:
                p.attempts += 1
                p.save()

                result = random.randint(1, 100)

                if result <= 70:
                    p.status = "completed"
                    p.save()

                    LedgerEntry.objects.create(
                        merchant=p.merchant,
                        entry_type="debit",
                        amount_paise=p.amount_paise
                    )

                else:
                    p.save()

        self.stdout.write("Processed payouts with retries")
