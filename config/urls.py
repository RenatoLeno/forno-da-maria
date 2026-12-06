from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Forno da Maria — Administração"
admin.site.site_title = "Forno da Maria"
admin.site.index_title = "Painel da padaria"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("padaria.urls")),
]
