from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    path("admin/", admin.site.urls),  # ← همین خط گمشده بود
    path("list/", views.list, name="list"),
    path("list/courser/<int:id>/", views.list_to_plant, name="plant-detail"),
    path("add/", views.add, name="add"),
    path("", views.index, name="index"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)