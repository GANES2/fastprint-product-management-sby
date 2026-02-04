from django import forms
from .models import Produk


def _tw_input(placeholder: str = ""):
    return {
        "class": (
            "mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm "
            "outline-none focus:ring-4 focus:ring-brand-100 focus:border-brand-300"
        ),
        "placeholder": placeholder,
    }


def _tw_select():
    return {
        "class": (
            "mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm "
            "outline-none focus:ring-4 focus:ring-brand-100 focus:border-brand-300"
        )
    }


class ProdukForm(forms.ModelForm):
    class Meta:
        model = Produk
        fields = ["id_produk", "nama_produk", "harga", "kategori", "status"]
        widgets = {
            "id_produk": forms.NumberInput(attrs=_tw_input("Masukkan ID produk")),
            "nama_produk": forms.TextInput(attrs=_tw_input("Masukkan nama produk")),
            "harga": forms.NumberInput(attrs={**_tw_input("Masukkan harga"), "min": "0", "step": "1"}),
            "kategori": forms.Select(attrs=_tw_select()),
            "status": forms.Select(attrs=_tw_select()),
        }

    def clean_nama_produk(self):
        val = (self.cleaned_data.get("nama_produk") or "").strip()
        if not val:
            raise forms.ValidationError("Nama produk wajib diisi.")
        return val

    def clean_harga(self):
        val = self.cleaned_data.get("harga")
        if val is None:
            raise forms.ValidationError("Harga wajib diisi.")
        if val <= 0:
            raise forms.ValidationError("Harga harus lebih besar dari 0.")
        return val
