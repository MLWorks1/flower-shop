from django.db import models
from django.urls import reverse

class Plant(models.Model):
    name = models.CharField(max_length=200, blank=False)  # نام گیاه الزامی
    img = models.ImageField(upload_to='plants/', blank=True, null=True)  # عکس اصلی
    category = models.CharField(max_length=100, blank=True, null=True)  # دسته‌بندی گیاه
    max_height = models.CharField(max_length=50, blank=True)  # اختیاری
    reproduction = models.CharField(max_length=200, blank=True)  # اختیاری
    price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)  # اختیاری
    source_url = models.URLField(max_length=500, blank=True, null=True)  # لینک صفحه منبع

    def __str__(self):
        return self.name or "گیاه بدون نام"

    def get_absolute_url(self):
        return reverse('plant-detail', kwargs={'id': self.id})
