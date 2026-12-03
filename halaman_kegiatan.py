
import tkinter as tk
from tkinter import ttk, messagebox

from komponen import buat_tombol, format_rupiah


class HalamanKegiatan(ttk.Frame):
    def __init__(self, parent, kas, callback):
        super().__init__(parent)

        self.kas = kas
        self.callback = callback

        self.buat_tampilan()
        self.perbarui_tampilan()

    def buat_tampilan(self):
        # Form tambah acara
        form = ttk.LabelFrame(self, text="Tambah Acara")
        form.pack(fill="x", padx=10, pady=10)

        ttk.Label(form, text="Nama Acara").grid(
            row=0, column=0, padx=5, pady=8
        )

        self.input_nama = ttk.Entry(form, width=25)
        self.input_nama.grid(row=0, column=1, padx=5, pady=8)

        ttk.Label(form, text="Anggaran (Rp)").grid(
            row=0, column=2, padx=5, pady=8
        )

        self.input_anggaran = ttk.Entry(form, width=20)
        self.input_anggaran.grid(row=0, column=3, padx=5, pady=8)

        buat_tombol(
            form, "Tambah Acara", self.tambah_acara, "biru"
        ).grid(row=0, column=4, padx=10, pady=8)

        # Tabel acara
        kolom = ("nama", "anggaran", "pengeluaran", "sisa")

        self.tabel = ttk.Treeview(
            self,
            columns=kolom,
            show="headings",
            height=8
        )

        judul_kolom = {
            "nama": "Nama Acara",
            "anggaran": "Anggaran",
            "pengeluaran": "Pengeluaran",
            "sisa": "Sisa Anggaran"
        }

        for kolom, judul in judul_kolom.items():
            self.tabel.heading(kolom, text=judul)

        self.tabel.column("nama", width=220)
        self.tabel.column("anggaran", width=160)
        self.tabel.column("pengeluaran", width=160)
        self.tabel.column("sisa", width=160)

        self.tabel.pack(
            fill="both", expand=True, padx=10, pady=10
        )

        self.tabel.bind(
            "<<TreeviewSelect>>",
            self.tampilkan_detail
        )

        # Tombol hapus acara
        buat_tombol(
            self,
            "Hapus Acara Terpilih",
            self.hapus_acara,
            "merah"
        ).pack(pady=8)

        # Ringkasan acara terpilih
        detail = ttk.LabelFrame(
            self, text="Ringkasan Keuangan Acara Terpilih"
        )
        detail.pack(fill="x", padx=10, pady=10)

        self.label_nama = ttk.Label(
            detail, text="Pilih acara pada tabel"
        )
        self.label_nama.grid(
            row=0, column=0, columnspan=2, pady=8
        )

        self.label_anggaran = ttk.Label(
            detail, text="Anggaran: Rp0"
        )
        self.label_anggaran.grid(
            row=1, column=0, padx=20, pady=8
        )

        self.label_pemasukan = ttk.Label(
            detail, text="Pemasukan: Rp0"
        )
        self.label_pemasukan.grid(
            row=1, column=1, padx=20, pady=8
        )

        self.label_pengeluaran = ttk.Label(
            detail, text="Pengeluaran: Rp0"
        )
        self.label_pengeluaran.grid(
            row=2, column=0, padx=20, pady=8
        )

        self.label_saldo = ttk.Label(
            detail, text="Saldo Kas Acara: Rp0"
        )
        self.label_saldo.grid(
            row=2, column=1, padx=20, pady=8
        )

        self.label_sisa = ttk.Label(
            detail,
            text="Sisa Anggaran: Rp0",
            font=("Arial", 10, "bold")
        )
        self.label_sisa.grid(
            row=3, column=0, columnspan=2, pady=10
        )

    def tambah_acara(self):
        nama = self.input_nama.get().strip()
        anggaran = self.input_anggaran.get().strip()

        if not nama or not anggaran:
            messagebox.showwarning(
                "Peringatan",
                "Lengkapi nama dan anggaran acara."
            )
            return

        try:
            anggaran = int(anggaran)

            if anggaran <= 0:
                raise ValueError

        except ValueError:
            messagebox.showwarning(
                "Peringatan",
                "Anggaran harus berupa angka lebih dari 0."
            )
            return

        if not self.kas.tambah_kegiatan(nama, anggaran):
            messagebox.showwarning(
                "Peringatan",
                "Nama acara sudah terdaftar atau input tidak valid."
            )
            return

        self.input_nama.delete(0, tk.END)
        self.input_anggaran.delete(0, tk.END)

        self.perbarui_tampilan()
        self.callback()

        messagebox.showinfo(
            "Berhasil",
            "Acara berhasil ditambahkan."
        )

    def hapus_acara(self):
        pilihan = self.tabel.selection()

        if not pilihan:
            messagebox.showwarning(
                "Peringatan",
                "Pilih acara yang ingin dihapus."
            )
            return

        index = int(pilihan[0])
        acara = self.kas.daftar_kegiatan[index]

        jumlah_transaksi = sum(
            1 for transaksi in self.kas.daftar_transaksi
            if transaksi.kegiatan == acara.get_nama()
        )

        konfirmasi = messagebox.askyesno(
            "Konfirmasi Penghapusan",
            f"Hapus acara '{acara.get_nama()}'?\n"
            f"{jumlah_transaksi} transaksi terkait juga akan dihapus."
        )

        if konfirmasi and self.kas.hapus_kegiatan(index):
            self.perbarui_tampilan()
            self.callback()
            self.reset_detail()

            messagebox.showinfo(
                "Berhasil",
                "Acara berhasil dihapus."
            )

    def tampilkan_detail(self, event=None):
        pilihan = self.tabel.selection()

        if not pilihan:
            return

        index = int(pilihan[0])
        acara = self.kas.daftar_kegiatan[index]
        nama = acara.get_nama()

        pemasukan = 0
        pengeluaran = 0

        for transaksi in self.kas.daftar_transaksi:
            if transaksi.kegiatan == nama:
                if transaksi.get_jenis() == "Pemasukan":
                    pemasukan += transaksi.get_jumlah()

                elif transaksi.get_jenis() == "Pengeluaran":
                    pengeluaran += transaksi.get_jumlah()

        saldo = pemasukan - pengeluaran
        sisa = self.kas.hitung_sisa_anggaran(acara)

        self.label_nama.config(
            text=f"Detail Acara: {nama}"
        )

        self.label_anggaran.config(
            text=f"Anggaran: {format_rupiah(acara.get_anggaran())}"
        )

        self.label_pemasukan.config(
            text=f"Pemasukan: {format_rupiah(pemasukan)}"
        )

        self.label_pengeluaran.config(
            text=f"Pengeluaran: {format_rupiah(pengeluaran)}"
        )

        self.label_saldo.config(
            text=f"Saldo Kas Acara: {format_rupiah(saldo)}"
        )

        self.label_sisa.config(
            text=f"Sisa Anggaran: {format_rupiah(sisa)}"
        )

    def reset_detail(self):
        self.label_nama.config(
            text="Pilih acara pada tabel"
        )
        self.label_anggaran.config(text="Anggaran: Rp0")
        self.label_pemasukan.config(text="Pemasukan: Rp0")
        self.label_pengeluaran.config(text="Pengeluaran: Rp0")
        self.label_saldo.config(text="Saldo Kas Acara: Rp0")
        self.label_sisa.config(text="Sisa Anggaran: Rp0")

    def perbarui_tampilan(self):
        # Simpan nama acara yang sedang dipilih
        pilihan = self.tabel.selection()
        nama_terpilih = None

        if pilihan:
            index = int(pilihan[0])

            if index < len(self.kas.daftar_kegiatan):
                nama_terpilih = (
                    self.kas.daftar_kegiatan[index].get_nama()
                )

        # Kosongkan tabel
        for item in self.tabel.get_children():
            self.tabel.delete(item)

        # Masukkan data acara ke tabel
        for index, acara in enumerate(self.kas.daftar_kegiatan):
            pengeluaran = self.kas.hitung_pengeluaran_kegiatan(
                acara.get_nama()
            )

            sisa = self.kas.hitung_sisa_anggaran(acara)

            self.tabel.insert(
                "",
                tk.END,
                iid=str(index),
                values=(
                    acara.get_nama(),
                    format_rupiah(acara.get_anggaran()),
                    format_rupiah(pengeluaran),
                    format_rupiah(sisa)
                )
            )

        # Pulihkan pilihan berdasarkan nama acara
        if nama_terpilih is not None:
            for index, acara in enumerate(self.kas.daftar_kegiatan):
                if acara.get_nama() == nama_terpilih:
                    self.tabel.selection_set(str(index))
                    self.tampilkan_detail()
                    return

        self.reset_detail()
