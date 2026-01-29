from django.shortcuts import render, redirect, get_object_or_404
from .models import Plant
from django.conf import settings
import os

# صفحه اصلی - نمایش همه گیاه‌ها
def index(request):
    plants = Plant.objects.all()
    return render(request, "index.html", {
        "plant_fields": plants
    })


# نمایش یک گیاه بر اساس id (برای ساختار پشت‌صحنه)
def list_to_plant(request, id):
    plant = get_object_or_404(Plant, id=id)
    return render(request, "index.html", {
        "plant": plant
    })


# افزودن گیاه
def add(request):
    if request.method == "POST":
        plant = Plant.objects.create(
            name=request.POST.get("name", "").strip(),
            img=request.FILES.get("img"),  # آپلود واقعی عکس
            category=request.POST.get("category", "").strip(),
            max_height=request.POST.get("max_height", "").strip(),
            reproduction=request.POST.get("reproduction", "").strip(),
        )
        return redirect(plant.get_absolute_url())

    return render(request, "add.html")


# لیست کامل گیاه‌ها (با منطق پشت‌صحنه‌ای که گفتی)
def list(request):
    plants = Plant.objects.all()

    for plant in plants:
        if plant.img:
            plant.img_url = plant.img.url
        else:
            plant.img_url = f"{settings.STATIC_URL}images/gol/IMG_20230813_101219.png"

    return render(request, "list.html", {
        "plant_fields": plants
    })


# حذف گیاه (اضافه شده بدون حذف چیزهای قبلی)
def delete_plant(request, id):
    plant = get_object_or_404(Plant, id=id)

    if request.method == "POST":
        if plant.img and os.path.isfile(plant.img.path):
            os.remove(plant.img.path)

        plant.delete()
        return redirect("home")

    return redirect("home")