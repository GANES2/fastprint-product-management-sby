"""URL configuration untuk inventory app."""
from django.urls import path
from . import views

urlpatterns = [
    path("", views.produk_list, name="produk_list"),
    path("bisa-dijual/", views.produk_bisa_dijual, name="produk_bisa_dijual"),
    path("tambah/", views.produk_create, name="produk_create"),
    path("<int:id_produk>/edit/", views.produk_update, name="produk_update"),
    path("<int:id_produk>/hapus/", views.produk_delete, name="produk_delete"),
    path("bulk-delete/", views.bulk_delete, name="bulk_delete"),
    path("sync/", views.sync_api, name="sync_api"),
]
