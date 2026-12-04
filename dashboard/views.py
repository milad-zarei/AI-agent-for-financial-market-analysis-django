import json
from django.contrib import messages
from django.shortcuts import render, redirect
from django.utils.dateparse import parse_datetime
from .models import Bulletin
from .services import sync_channel, price_trend, advice_for_latest

def dashboard(request):
    qs = Bulletin.objects.all()
    latest = qs.last()
    context = {
        "latest": latest,
        "bulletin_count": qs.count(),
        "trend": price_trend(qs),
        "chart_rows": list(qs.order_by("-published_at").values("published_at", "prices")[:30][::-1]),
        "advice": advice_for_latest(qs),
    }
    return render(request, "dashboard/home.html", context)

def refresh_data(request):
    if request.method != "POST":
        return redirect("dashboard")
    try:
        count = sync_channel()
        messages.success(request, f"به‌روزرسانی انجام شد؛ {count} بولتن جدید ثبت شد.")
    except Exception as exc:
        messages.error(request, f"خطا در دریافت داده: {exc}")
    return redirect("dashboard")

def bulletins(request):
    return render(request, "dashboard/bulletins.html", {"bulletins": Bulletin.objects.all().order_by("-published_at")[:100]})
