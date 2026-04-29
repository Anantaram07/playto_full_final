from django.db import transaction, IntegrityError
from django.db.models import Sum
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import Merchant, LedgerEntry, Payout


# Available Balance
def balance(m):
    credit = LedgerEntry.objects.filter(
        merchant=m,
        entry_type__in=["credit", "release"]
    ).aggregate(total=Sum("amount_paise"))["total"] or 0

    debit = LedgerEntry.objects.filter(
        merchant=m,
        entry_type__in=["hold", "debit"]
    ).aggregate(total=Sum("amount_paise"))["total"] or 0

    return credit - debit


# Held Balance
def held_balance(m):
    hold = LedgerEntry.objects.filter(
        merchant=m,
        entry_type="hold"
    ).aggregate(total=Sum("amount_paise"))["total"] or 0

    released = LedgerEntry.objects.filter(
        merchant=m,
        entry_type="release"
    ).aggregate(total=Sum("amount_paise"))["total"] or 0

    debited = LedgerEntry.objects.filter(
        merchant=m,
        entry_type="debit"
    ).aggregate(total=Sum("amount_paise"))["total"] or 0

    return hold - released - debited


# Create Payout API
class CreatePayout(APIView):
    def post(self, request):
        merchant_id = request.data["merchant_id"]
        amount = int(request.data["amount_paise"])
        key = request.headers.get("Idempotency-Key")

        try:
            with transaction.atomic():
                merchant = Merchant.objects.select_for_update().get(
                    id=merchant_id
                )

                existing = Payout.objects.filter(
                    merchant=merchant,
                    idempotency_key=key
                ).first()

                if existing:
                    return Response({
                        "id": existing.id,
                        "status": existing.status
                    })

                if balance(merchant) < amount:
                    return Response(
                        {"error": "Insufficient balance"},
                        status=400
                    )

                payout = Payout.objects.create(
                    merchant=merchant,
                    amount_paise=amount,
                    idempotency_key=key
                )

                LedgerEntry.objects.create(
                    merchant=merchant,
                    entry_type="hold",
                    amount_paise=amount
                )

                return Response({
                    "id": payout.id,
                    "status": payout.status
                }, status=201)

        except IntegrityError:
            payout = Payout.objects.get(
                merchant_id=merchant_id,
                idempotency_key=key
            )

            return Response({
                "id": payout.id,
                "status": payout.status
            })


# Merchant Balance API
class MerchantBalance(APIView):
    def get(self, request, merchant_id):
        merchant = Merchant.objects.get(id=merchant_id)

        return Response({
            "merchant_id": merchant.id,
            "merchant_name": merchant.name,
            "available_balance": balance(merchant),
            "held_balance": held_balance(merchant)
        })


# Payout History API
class PayoutHistory(APIView):
    def get(self, request, merchant_id):
        payouts = Payout.objects.filter(
            merchant_id=merchant_id
        ).values(
            "id",
            "amount_paise",
            "status",
            "created_at"
        )

        return Response(list(payouts))