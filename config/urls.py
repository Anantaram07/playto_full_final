from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse


def home(request):
    return JsonResponse({
        "service": "Playto Payout Engine",
        "version": "1.0",
        "status": "healthy",
        "message": "Backend running successfully",
        "available_endpoints": {
            "create_payout": "/api/v1/payouts/",
            "merchant_balance": "/api/v1/balance/1/",
            "payout_history": "/api/v1/payouts/history/1/",
            "ledger_history": "/api/v1/ledger/1/",
            "admin_panel": "/admin/"
        }
    })


urlpatterns = [
    path("", home, name="home"),
    path("admin/", admin.site.urls),
    path("api/v1/", include("engine.urls")),
]