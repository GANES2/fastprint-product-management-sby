from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.management import call_command
from django.core.paginator import Paginator
from django.db import models

from .models import Produk
from .forms import ProdukForm


PAGE_SIZE = 10


def _paginate(request, qs):
    page_number = request.GET.get("page") or 1
    paginator = Paginator(qs, PAGE_SIZE)
    page_obj = paginator.get_page(page_number)
    return paginator, page_obj


def produk_list(request):
    """Halaman daftar semua produk (search + filter + sort + pagination)."""
    search = (request.GET.get("q") or request.GET.get("search") or "").strip()
    kategori = (request.GET.get("kategori") or "").strip()
    status = (request.GET.get("status") or "").strip()
    sort = (request.GET.get("sort") or "nama").strip()

    qs = Produk.objects.select_related("kategori", "status").all()

    if search:
        qs = qs.filter(nama_produk__icontains=search)
    if kategori:
        qs = qs.filter(kategori__id_kategori=kategori)
    if status:
        qs = qs.filter(status__id_status=status)

    sort_map = {
        "nama": "nama_produk",
        "harga_asc": "harga",
        "harga_desc": "-harga",
        "id": "id_produk",
    }
    qs = qs.order_by(sort_map.get(sort, "nama_produk"))

    paginator, page_obj = _paginate(request, qs)

    is_ajax = request.headers.get("x-requested-with") == "XMLHttpRequest" or request.GET.get("ajax") == "1"

    context = {
        "page_obj": page_obj,
        "paginator": paginator,
        "total_count": paginator.count,
        "per_page": PAGE_SIZE,
    }

    if is_ajax:
        return render(request, "inventory/_produk_table_block.html", context)

    context.update({
        "title": "Semua Produk",
        "search": search,
        "kategori": kategori,
        "status": status,
        "sort": sort,
        "kategori_opts": list(Produk._meta.get_field("kategori").remote_field.model.objects.all().order_by("nama_kategori")),
        "status_opts": list(Produk._meta.get_field("status").remote_field.model.objects.all().order_by("nama_status")),
    })
    return render(request, "inventory/produk_list.html", context)


def produk_bisa_dijual(request):
    """Halaman produk bisa dijual (search + filter + sort + pagination)."""
    search = (request.GET.get("q") or request.GET.get("search") or "").strip()
    kategori = (request.GET.get("kategori") or "").strip()
    status = (request.GET.get("status") or "").strip()
    sort = (request.GET.get("sort") or "nama").strip()

    qs = Produk.objects.select_related("kategori", "status").filter(status__nama_status__iexact="bisa dijual")

    if search:
        qs = qs.filter(nama_produk__icontains=search)
    if kategori:
        qs = qs.filter(kategori__id_kategori=kategori)
    if status:
        qs = qs.filter(status__id_status=status)

    sort_map = {
        "nama": "nama_produk",
        "harga_asc": "harga",
        "harga_desc": "-harga",
        "id": "id_produk",
    }
    qs = qs.order_by(sort_map.get(sort, "nama_produk"))

    paginator, page_obj = _paginate(request, qs)

    is_ajax = request.headers.get("x-requested-with") == "XMLHttpRequest" or request.GET.get("ajax") == "1"

    context = {
        "page_obj": page_obj,
        "paginator": paginator,
        "total_count": paginator.count,
        "per_page": PAGE_SIZE,
    }

    if is_ajax:
        return render(request, "inventory/_produk_table_block.html", context)

    context.update({
        "title": "Available for Sale",
        "search": search,
        "kategori": kategori,
        "status": status,
        "sort": sort,
        "kategori_opts": list(Produk._meta.get_field("kategori").remote_field.model.objects.all().order_by("nama_kategori")),
        "status_opts": list(Produk._meta.get_field("status").remote_field.model.objects.all().order_by("nama_status")),
        "is_bisa_dijual_page": True,
    })
    return render(request, "inventory/produk_bisa_dijual.html", context)


def produk_create(request):
    """Tambah produk manual (validasi via ModelForm)."""
    if request.method == "POST":
        form = ProdukForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Produk berhasil ditambahkan.")
            return redirect("produk_list")
        messages.error(request, "Periksa kembali input yang belum valid.")
    else:
        form = ProdukForm()

    return render(
        request,
        "inventory/produk_form.html",
        {"form": form, "title": "Tambah Produk"},
    )


def produk_update(request, id_produk):
    """Edit produk."""
    obj = get_object_or_404(Produk, id_produk=id_produk)

    if request.method == "POST":
        form = ProdukForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, "Produk berhasil diupdate.")
            return redirect("produk_list")
        messages.error(request, "Periksa kembali input yang belum valid.")
    else:
        form = ProdukForm(instance=obj)

    return render(
        request,
        "inventory/produk_form.html",
        {"form": form, "title": "Edit Produk"},
    )


def produk_delete(request, id_produk):
    """Hapus produk (dengan halaman konfirmasi)."""
    obj = get_object_or_404(Produk, id_produk=id_produk)

    if request.method == "POST":
        obj.delete()
        messages.success(request, "Produk berhasil dihapus.")
        return redirect("produk_list")

    return render(request, "inventory/confirm_delete.html", {"object": obj, "title": "Hapus Produk"})


def bulk_delete(request):
    """Bulk delete produk berdasarkan ID yang dipilih."""
    if request.method == "POST":
        ids_to_delete = request.POST.getlist("selected_ids")
        if ids_to_delete:
            deleted_count, _ = Produk.objects.filter(id_produk__in=ids_to_delete).delete()
            messages.success(request, f"{deleted_count} produk berhasil dihapus.")
        else:
            messages.warning(request, "Tidak ada produk yang dipilih untuk dihapus.")

        from_page = request.POST.get("from_page")
        if from_page == "bisa_dijual":
            return redirect("produk_bisa_dijual")

    return redirect("produk_list")


def sync_api(request):
    """Trigger sync API (via tombol UI)."""
    if request.method not in ("POST", "GET"):
        return redirect("produk_list")

    try:
        call_command("sync_fastprint")
        messages.success(request, "Sync API berhasil.")
    except Exception as e:
        messages.error(request, f"Sync gagal: {e}")

    from_page = request.POST.get("from_page")
    if from_page == "bisa_dijual":
        return redirect("produk_bisa_dijual")
    return redirect("produk_list")
