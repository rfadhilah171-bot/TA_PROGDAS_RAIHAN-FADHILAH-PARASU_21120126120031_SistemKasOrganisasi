
import tkinter as tk
from tkinter import ttk, messagebox

from pengelola_kas import PengelolaKas
from halaman_kegiatan import HalamanKegiatan
from halaman_transaksi import HalamanTransaksi


class AplikasiKas:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistem Pengelolaan Kas Organisasi")
        self.root.geometry("1100x750")
        self.root.minsize(850, 600)

        try:
            self.kas = PengelolaKas()
        except ValueError as error:
            messagebox.showerror("Kesalahan Data", str(error))
            self.root.destroy()
            return

        self.buat_tampilan()

    def buat_tampilan(self):
        judul = ttk.Label(
            self.root,
            text="SISTEM PENGELOLAAN KAS ORGANISASI",
            font=("Arial", 17, "bold")
        )
        judul.pack(pady=15)

        tab = ttk.Notebook(self.root)
        tab.pack(fill="both", expand=True, padx=15, pady=10)

        self.halaman_kegiatan = HalamanKegiatan(
            tab,
            self.kas,
            self.perbarui_semua
        )

        self.halaman_transaksi = HalamanTransaksi(
            tab,
            self.kas,
            self.perbarui_semua
        )

        tab.add(self.halaman_kegiatan, text="Data Acara")
        tab.add(self.halaman_transaksi, text="Data Transaksi")

    def perbarui_semua(self):
        self.halaman_kegiatan.perbarui_tampilan()
        self.halaman_transaksi.perbarui_tampilan()
