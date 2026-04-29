from django.urls import path
from .views import CreatePayout, MerchantBalance, PayoutHistory

urlpatterns = [
    path("payouts/", CreatePayout.as_view(), name="create_payout"),
    path("balance/<int:merchant_id>/", MerchantBalance.as_view(), name="merchant_balance"),
    path("payouts/history/<int:merchant_id>/", PayoutHistory.as_view(), name="payout_history"),
]
