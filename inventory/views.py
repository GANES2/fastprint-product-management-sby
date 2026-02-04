from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.management import call_command
from django.core.paginator import Paginator

from .models import Produk
from .forms import ProdukForm


PAGE_SIZE = 10


def _paginate(request, qs):
    page_number = request.GET.get("page") or 1
    paginator = Paginator(qs, PAGE_SIZE)
    page_obj = paginator.get_page(page_number)
    return paginator, page_obj


def produk_list(request):
    """Halaman daftar semua produk (dengan search + pagination)."""
    search = (request.GET.get("search") or "").strip()

    qs = Produk.objects.select_related("kategori", "status").all().order_by("id_produk")
    if search:
        qs = qs.filter(nama_produk__icontains=search)

    paginator, page_obj = _paginate(request, qs)

    context = {
        "title": "Daftar Produk",
        "page_obj": page_obj,
        "paginator": paginator,
        "total_count": paginator.count,
        "search": search,
        "show_all": True,
    }
    return render(request, "inventory/produk_list.html", context)


def produk_bisa_dijual(request):
    """Halaman produk dengan status 'bisa dijual' (pagination)."""
    qs = (
        Produk.objects.select_related("kategori", "status")
        .filter(status__nama_status__iexact="bisa dijual")
        .order_by("id_produk")
    )

    paginator, page_obj = _paginate(request, qs)

    context = {
        "title": "Produk Bisa Dijual",
        "page_obj": page_obj,
        "paginator": paginator,
        "total_count": paginator.count,
        "show_all": False,
    }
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


def sync_api(request):
    """Trigger sync API (via tombol UI)."""
    if request.method not in ("POST", "GET"):
        return redirect("produk_list")

    try:
        call_command("sync_fastprint")
        messages.success(request, "Sync API berhasil.")
    except Exception as e:
        messages.error(request, f"Sync gagal: {e}")

    return redirect("produk_list")
