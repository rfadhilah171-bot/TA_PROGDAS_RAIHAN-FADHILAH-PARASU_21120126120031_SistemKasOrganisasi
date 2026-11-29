import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from pengelola_kas import PengelolaKas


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
        self.perbarui_tampilan()

    def buat_tampilan(self):
        judul = ttk.Label(
            self.root,
            text="SISTEM PENGELOLAAN KAS ORGANISASI",
            font=("Arial", 17, "bold")
        )
        judul.pack(pady=15)

        # Ringkasan kas
        frame_ringkasan = ttk.LabelFrame(
            self.root, text="Ringkasan Kas"
        )
        frame_ringkasan.pack(
            fill="x", padx=15, pady=5
        )

        self.label_pemasukan = ttk.Label(
            frame_ringkasan, text="Pemasukan: Rp0"
        )
        self.label_pemasukan.grid(
            row=0, column=0, padx=20, pady=12
        )

        self.label_pengeluaran = ttk.Label(
            frame_ringkasan, text="Pengeluaran: Rp0"
        )
        self.label_pengeluaran.grid(
            row=0, column=1, padx=20, pady=12
        )

        self.label_saldo = ttk.Label(
            frame_ringkasan,
            text="Saldo: Rp0",
            font=("Arial", 10, "bold")
        )
        self.label_saldo.grid(
            row=0, column=2, padx=20, pady=12
        )

        # Tab acara dan transaksi
        self.tab = ttk.Notebook(self.root)
        self.tab.pack(
            fill="both", expand=True,
            padx=15, pady=10
        )

        self.tab_acara = ttk.Frame(self.tab)
        self.tab_transaksi = ttk.Frame(self.tab)

        self.tab.add(self.tab_acara, text="Data Acara")
        self.tab.add(
            self.tab_transaksi, text="Data Transaksi"
        )

        self.buat_tab_acara()
        self.buat_tab_transaksi()

    # ==================================
    # TAB ACARA
    # ==================================

    def buat_tab_acara(self):
        form = ttk.LabelFrame(
            self.tab_acara, text="Tambah Acara"
        )
        form.pack(fill="x", padx=10, pady=10)

        ttk.Label(form, text="Nama Acara").grid(
            row=0, column=0, padx=5, pady=8
        )

        self.input_nama_acara = ttk.Entry(
            form, width=25
        )
        self.input_nama_acara.grid(
            row=0, column=1, padx=5, pady=8
        )

        ttk.Label(form, text="Anggaran (Rp)").grid(
            row=0, column=2, padx=5, pady=8
        )

        self.input_anggaran = ttk.Entry(
            form, width=20
        )
        self.input_anggaran.grid(
            row=0, column=3, padx=5, pady=8
        )

        ttk.Button(
            form,
            text="Tambah Acara",
            command=self.tambah_acara
        ).grid(row=0, column=4, padx=10, pady=8)

        # Tabel acara
        kolom = (
            "nama", "anggaran",
            "pengeluaran", "sisa"
        )

        self.tabel_acara = ttk.Treeview(
            self.tab_acara,
            columns=kolom,
            show="headings",
            height=12
        )

        self.tabel_acara.heading(
            "nama", text="Nama Acara"
        )
        self.tabel_acara.heading(
            "anggaran", text="Anggaran"
        )
        self.tabel_acara.heading(
            "pengeluaran", text="Pengeluaran"
        )
        self.tabel_acara.heading(
            "sisa", text="Sisa Anggaran"
        )

        self.tabel_acara.column("nama", width=220)
        self.tabel_acara.column("anggaran", width=160)
        self.tabel_acara.column("pengeluaran", width=160)
        self.tabel_acara.column("sisa", width=160)

        self.tabel_acara.pack(
            fill="both", expand=True,
            padx=10, pady=10
        )

        ttk.Button(
            self.tab_acara,
            text="Hapus Acara Terpilih",
            command=self.hapus_acara
        ).pack(pady=8)

    def tambah_acara(self):
        nama = self.input_nama_acara.get().strip()
        anggaran = self.input_anggaran.get().strip()

        if not nama or not anggaran:
            messagebox.showwarning(
                "Peringatan", "Lengkapi nama dan anggaran acara."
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

        berhasil = self.kas.tambah_acara(
            nama, anggaran
        )

        if not berhasil:
            messagebox.showwarning(
                "Peringatan", "Nama acara sudah terdaftar."
            )
            return

        self.input_nama_acara.delete(0, tk.END)
        self.input_anggaran.delete(0, tk.END)

        self.perbarui_tampilan()

        messagebox.showinfo(
            "Berhasil", "Acara berhasil ditambahkan."
        )

    def hapus_acara(self):
        pilihan = self.tabel_acara.selection()

        if not pilihan:
            messagebox.showwarning(
                "Peringatan", "Pilih acara yang ingin dihapus."
            )
            return

        acara_id = pilihan[0]
        acara = self.kas.cari_acara(acara_id)

        jumlah_transaksi = sum(
            1 for transaksi in self.kas.transaksi
            if transaksi.acara_id == acara_id
        )

        konfirmasi = messagebox.askyesno(
            "Konfirmasi Penghapusan",
            f"Hapus acara '{acara.nama}'?\n"
            f"{jumlah_transaksi} transaksi terkait juga akan dihapus."
        )

        if konfirmasi:
            self.kas.hapus_acara(acara_id)
            self.perbarui_tampilan()

    # ==================================
    # TAB TRANSAKSI
    # ==================================

    def buat_tab_transaksi(self):
        form = ttk.LabelFrame(
            self.tab_transaksi, text="Tambah Transaksi"
        )
        form.pack(fill="x", padx=10, pady=10)

        ttk.Label(form, text="Tanggal (YYYY-MM-DD)").grid(
            row=0, column=0, padx=5, pady=8
        )

        self.input_tanggal = ttk.Entry(
            form, width=15
        )
        self.input_tanggal.insert(
            0, datetime.now().strftime("%Y-%m-%d")
        )
        self.input_tanggal.grid(
            row=0, column=1, padx=5, pady=8
        )

        ttk.Label(form, text="Acara").grid(
            row=0, column=2, padx=5, pady=8
        )

        self.pilihan_acara = ttk.Combobox(
            form, width=20, state="readonly"
        )
        self.pilihan_acara.grid(
            row=0, column=3, padx=5, pady=8
        )

        ttk.Label(form, text="Jenis").grid(
            row=1, column=0, padx=5, pady=8
        )

        self.pilihan_jenis = ttk.Combobox(
            form,
            values=["Pemasukan", "Pengeluaran"],
            width=15,
            state="readonly"
        )
        self.pilihan_jenis.grid(
            row=1, column=1, padx=5, pady=8
        )
        self.pilihan_jenis.set("Pemasukan")

        ttk.Label(form, text="Jumlah (Rp)").grid(
            row=1, column=2, padx=5, pady=8
        )

        self.input_jumlah = ttk.Entry(
            form, width=20
        )
        self.input_jumlah.grid(
            row=1, column=3, padx=5, pady=8
        )

        ttk.Label(form, text="Keterangan").grid(
            row=2, column=0, padx=5, pady=8
        )

        self.input_keterangan = ttk.Entry(
            form, width=40
        )
        self.input_keterangan.grid(
            row=2, column=1, columnspan=3,
            padx=5, pady=8
        )

        ttk.Button(
            form,
            text="Tambah Transaksi",
            command=self.tambah_transaksi
        ).grid(
            row=3, column=0, columnspan=4,
            padx=5, pady=10
        )

        # Tabel transaksi
        kolom = (
            "tanggal", "acara", "jenis",
            "jumlah", "keterangan"
        )

        self.tabel_transaksi = ttk.Treeview(
            self.tab_transaksi,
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

        for nama_kolom, judul in judul_kolom.items():
            self.tabel_transaksi.heading(
                nama_kolom, text=judul
            )

        self.tabel_transaksi.column("tanggal", width=110)
        self.tabel_transaksi.column("acara", width=150)
        self.tabel_transaksi.column("jenis", width=110)
        self.tabel_transaksi.column("jumlah", width=130)
        self.tabel_transaksi.column("keterangan", width=220)

        self.tabel_transaksi.pack(
            fill="both", expand=True,
            padx=10, pady=10
        )

        ttk.Button(
            self.tab_transaksi,
            text="Hapus Transaksi Terpilih",
            command=self.hapus_transaksi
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
            jumlah = int(jumlah)

            if jumlah <= 0:
                raise ValueError

        except ValueError:
            messagebox.showwarning(
                "Peringatan",
                "Tanggal harus YYYY-MM-DD dan jumlah harus angka lebih dari 0."
            )
            return

        acara_id = next(
            acara.id for acara in self.kas.acara
            if acara.nama == nama_acara
        )

        berhasil = self.kas.tambah_transaksi(
            tanggal, acara_id, jenis, jumlah, keterangan
        )

        if berhasil:
            self.input_jumlah.delete(0, tk.END)
            self.input_keterangan.delete(0, tk.END)

            self.perbarui_tampilan()

            messagebox.showinfo(
                "Berhasil", "Transaksi berhasil ditambahkan."
            )

    def hapus_transaksi(self):
        pilihan = self.tabel_transaksi.selection()

        if not pilihan:
            messagebox.showwarning(
                "Peringatan",
                "Pilih transaksi yang ingin dihapus."
            )
            return

        transaksi_id = pilihan[0]

        konfirmasi = messagebox.askyesno(
            "Konfirmasi",
            "Apakah kamu yakin ingin menghapus transaksi ini?"
        )

        if konfirmasi:
            self.kas.hapus_transaksi(transaksi_id)
            self.perbarui_tampilan()

            messagebox.showinfo(
                "Berhasil", "Transaksi berhasil dihapus."
            )

    # ==================================
    # MEMPERBARUI TAMPILAN
    # ==================================

    def perbarui_tampilan(self):
        pemasukan = self.kas.hitung_total("Pemasukan")
        pengeluaran = self.kas.hitung_total("Pengeluaran")
        saldo = self.kas.hitung_saldo()

        self.label_pemasukan.config(
            text=f"Pemasukan: Rp{pemasukan:,}"
        )
        self.label_pengeluaran.config(
            text=f"Pengeluaran: Rp{pengeluaran:,}"
        )
        self.label_saldo.config(
            text=f"Saldo: Rp{saldo:,}"
        )

        # Perbarui tabel acara
        for item in self.tabel_acara.get_children():
            self.tabel_acara.delete(item)

        for acara in self.kas.acara:
            pengeluaran_acara = (
                self.kas.hitung_pengeluaran_acara(acara.id)
            )

            sisa = acara.anggaran - pengeluaran_acara

            self.tabel_acara.insert(
                "",
                tk.END,
                iid=acara.id,
                values=(
                    acara.nama,
                    f"{acara.anggaran:,}",
                    f"{pengeluaran_acara:,}",
                    f"{sisa:,}"
                )
            )

        # Perbarui pilihan acara
        self.pilihan_acara["values"] = [
            acara.nama for acara in self.kas.acara
        ]

        if self.pilihan_acara.get() not in self.pilihan_acara["values"]:
            self.pilihan_acara.set("")

        # Perbarui tabel transaksi
        for item in self.tabel_transaksi.get_children():
            self.tabel_transaksi.delete(item)

        for transaksi in self.kas.transaksi:
            acara = self.kas.cari_acara(
                transaksi.acara_id
            )

            if acara:
                self.tabel_transaksi.insert(
                    "",
                    tk.END,
                    iid=transaksi.id,
                    values=(
                        transaksi.tanggal,
                        acara.nama,
                        transaksi.jenis,
                        f"{transaksi.jumlah:,}",
                        transaksi.keterangan
                    )
                )