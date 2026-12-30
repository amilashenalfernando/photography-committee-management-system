from datetime import timedelta
from uuid import uuid4

from django import forms
from django.core import signing
from django.db import transaction
from django.http import HttpResponse, JsonResponse
from django.urls import path
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from .models import Duty

PEOPLE = {"aya": "Aya Lane", "leo": "Leo Park", "mia": "Mia Reed", "sam": "Sam Bell"}
LEADS = {"lead1", "lead2", "lead3", "lead4"}


class Request(forms.Form):
    title = forms.CharField(max_length=60)
    day = forms.DateField()
    report = forms.TimeField()
    start = forms.TimeField()
    end = forms.TimeField()
    crew = forms.MultipleChoiceField(choices=list(PEOPLE.items()))

    def clean(self):
        data = super().clean()
        if not self.errors:
            if not data["report"] <= data["start"] < data["end"]:
                raise forms.ValidationError("Report by the start and finish later the same day.")
            data["crew"] = sorted(set(data["crew"]))
        return data


@ensure_csrf_cookie
def index(request):
    return HttpResponse("""<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Photography Committee Management System</title>
    <link rel="stylesheet" href="/static/style.css"><div id="root"></div>
    <script defer src="/static/portal.js"></script></html>""")


def schedule(request):
    rows = list(Duty.objects.order_by("day", "report").values("title", "day", "report", "end", "crew"))
    return JsonResponse({"people": PEOPLE, "day": timezone.localdate() + timedelta(days=1), "rows": rows})


@require_POST
@transaction.atomic
def book(request):
    token = request.POST.get("token")
    if token:
        try:
            draft = signing.loads(token, salt="crew-review", max_age=600)
        except signing.BadSignature:
            return JsonResponse({"error": "Review expired or invalid. Review again."}, status=400)
        if request.POST.get("confirm") != "yes":
            return JsonResponse({"error": "Please confirm the reviewed assignment."}, status=400)
        if Duty.objects.filter(operation=draft["operation"]).exists():
            return JsonResponse({"saved": True})
        form = Request(draft["fields"])
    else:
        form = Request(request.POST)
    if not form.is_valid():
        return JsonResponse({"error": str(next(iter(form.errors.values()))[0])}, status=400)
    data = form.cleaned_data
    # Half-open intervals allow back-to-back coverage. Recheck inside the write transaction.
    others = Duty.objects.filter(day=data["day"], report__lt=data["end"], end__gt=data["report"])
    for other in others:
        shared = set(other.crew).intersection(data["crew"])
        if shared:
            names = ", ".join(PEOPLE[key] for key in sorted(shared))
            return JsonResponse({"error": f"{names} already booked for {other.title}. Check report time."}, status=409)
    if token:
        Duty.objects.create(operation=draft["operation"], **data)
        return JsonResponse({"saved": True})
    fields = {k: str(v) if k != "crew" else v for k, v in data.items()}
    stamp = signing.dumps({"operation": str(uuid4()), "fields": fields}, salt="crew-review")
    guests = [key + "@example.invalid" for key in sorted(LEADS.union(data["crew"]))]
    return JsonResponse({"token": stamp, "guests": guests, "fields": fields})


urlpatterns = [path("", index), path("schedule/", schedule), path("book/", book)]
