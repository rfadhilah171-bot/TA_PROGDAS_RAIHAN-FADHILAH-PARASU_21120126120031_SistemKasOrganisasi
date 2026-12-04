
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from komponen import buat_tombol, format_rupiah


class HalamanTransaksi(ttk.Frame):
    def __init__(self, parent, kas, callback):
        super().__init__(parent)

        self.kas = kas
        self.callback = callback

        self.buat_tampilan()
        self.perbarui_tampilan()

    def buat_tampilan(self):
        form = ttk.LabelFrame(self, text="Tambah Transaksi")
        form.pack(fill="x", padx=10, pady=10)

        ttk.Label(form, text="Tanggal (YYYY-MM-DD)").grid(
            row=0, column=0, padx=5, pady=8
        )

        self.input_tanggal = ttk.Entry(form, width=15)
        self.input_tanggal.insert(
            0, datetime.now().strftime("%Y-%m-%d")
        )
        self.input_tanggal.grid(row=0, column=1, padx=5, pady=8)

        ttk.Label(form, text="Acara").grid(
            row=0, column=2, padx=5, pady=8
        )

        self.pilihan_acara = ttk.Combobox(
            form, width=20, state="readonly"
        )
        self.pilihan_acara.grid(row=0, column=3, padx=5, pady=8)

        ttk.Label(form, text="Jenis").grid(
            row=1, column=0, padx=5, pady=8
        )

        self.pilihan_jenis = ttk.Combobox(
            form,
            values=["Pemasukan", "Pengeluaran"],
            width=15,
            state="readonly"
        )
        self.pilihan_jenis.grid(row=1, column=1, padx=5, pady=8)
        self.pilihan_jenis.set("Pemasukan")

        ttk.Label(form, text="Jumlah (Rp)").grid(
            row=1, column=2, padx=5, pady=8
        )

        self.input_jumlah = ttk.Entry(form, width=20)
        self.input_jumlah.grid(row=1, column=3, padx=5, pady=8)

        ttk.Label(form, text="Keterangan").grid(
            row=2, column=0, padx=5, pady=8
        )

        self.input_keterangan = ttk.Entry(form, width=40)
        self.input_keterangan.grid(
            row=2, column=1, columnspan=3, padx=5, pady=8
        )

        buat_tombol(
            form,
            "Tambah Transaksi",
            self.tambah_transaksi,
            "biru"
        ).grid(row=3, column=0, columnspan=4, pady=10)

        # Tabel transaksi
        kolom = (
            "tanggal", "acara", "jenis", "jumlah", "keterangan"
        )

        self.tabel = ttk.Treeview(
            self,
            columns=kolom,
            show="headings",
            height=12
        )

        judul_kolom = {
            "tanggal": "Tanggal",
            "acara": "Acara",
            "jenis": "Jenis",
            "jumlah": "Jumlah (Rp)",
            "keterangan": "Keterangan"
        }

        for kolom, judul in judul_kolom.items():
            self.tabel.heading(kolom, text=judul)

        self.tabel.column("tanggal", width=110)
        self.tabel.column("acara", width=150)
        self.tabel.column("jenis", width=110)
        self.tabel.column("jumlah", width=130)
        self.tabel.column("keterangan", width=220)

        self.tabel.pack(
            fill="both", expand=True, padx=10, pady=10
        )

        buat_tombol(
            self,
            "Hapus Transaksi Terpilih",
            self.hapus_transaksi,
            "merah"
        ).pack(pady=8)

    def tambah_transaksi(self):
        tanggal = self.input_tanggal.get().strip()
        nama_acara = self.pilihan_acara.get()
        jenis = self.pilihan_jenis.get()
        jumlah = self.input_jumlah.get().strip()
        keterangan = self.input_keterangan.get().strip()

        if not nama_acara or not jenis or not jumlah:
            messagebox.showwarning(
                "Peringatan",
                "Lengkapi acara, jenis, dan jumlah transaksi."
            )
            return

        try:
            datetime.strptime(tanggal, "%Y-%m-%d")
            jumlah = int(jumlah.replace(".", ""))

            if jumlah <= 0:
                raise ValueError

        except ValueError:
            messagebox.showwarning(
                "Peringatan",
                "Tanggal harus YYYY-MM-DD dan jumlah harus "
                "angka lebih dari 0."
            )
            return

        berhasil = self.kas.tambah_transaksi(
            tanggal, nama_acara, jenis, jumlah, keterangan
        )

        if not berhasil:
            messagebox.showwarning(
                "Peringatan",
                "Transaksi gagal ditambahkan. Periksa kembali data."
            )
            return

        self.input_jumlah.delete(0, tk.END)
        self.input_keterangan.delete(0, tk.END)

        self.perbarui_tampilan()
        self.callback()

        messagebox.showinfo(
            "Berhasil",
            "Transaksi berhasil ditambahkan."
        )

    def hapus_transaksi(self):
        pilihan = self.tabel.selection()

        if not pilihan:
            messagebox.showwarning(
                "Peringatan",
                "Pilih transaksi yang ingin dihapus."
            )
            return

        index = int(pilihan[0])

        konfirmasi = messagebox.askyesno(
            "Konfirmasi Penghapusan",
            "Apakah kamu yakin ingin menghapus transaksi ini?"
        )

        if konfirmasi and self.kas.hapus_transaksi(index):
            self.perbarui_tampilan()
            self.callback()

            messagebox.showinfo(
                "Berhasil",
                "Transaksi berhasil dihapus."
            )

    def perbarui_tampilan(self):
        # Perbarui pilihan acara
        daftar_acara = [
            acara.get_nama()
            for acara in self.kas.daftar_kegiatan
        ]

        self.pilihan_acara["values"] = daftar_acara

        if self.pilihan_acara.get() not in daftar_acara:
            self.pilihan_acara.set("")

        # Perbarui tabel transaksi
        for item in self.tabel.get_children():
            self.tabel.delete(item)

        for index, transaksi in enumerate(self.kas.daftar_transaksi):
            self.tabel.insert(
                "",
                tk.END,
                iid=str(index),
                values=(
                    transaksi.tanggal,
                    transaksi.kegiatan,
                    transaksi.get_jenis(),
                    format_rupiah(transaksi.get_jumlah()),
                    transaksi.keterangan
                )
            )
