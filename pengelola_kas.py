
import json
import os

from kegiatan import Kegiatan
from pemasukan import Pemasukan
from pengeluaran import Pengeluaran


class PengelolaKas:
    def __init__(self):
        self.daftar_kegiatan = []
        self.daftar_transaksi = []

        folder = os.path.dirname(os.path.abspath(__file__))
        self.file_data = os.path.join(
            folder, "data", "kas_organisasi.json"
        )

        os.makedirs(os.path.dirname(self.file_data), exist_ok=True)
        self.muat_data()

    # =========================
    # PENGELOLAAN KEGIATAN
    # =========================

    def tambah_kegiatan(self, nama, anggaran):
        nama = nama.strip()

        if not nama or anggaran <= 0:
            return False

        for kegiatan in self.daftar_kegiatan:
            if kegiatan.get_nama().lower() == nama.lower():
                return False

        kegiatan_baru = Kegiatan(nama, anggaran)
        self.daftar_kegiatan.append(kegiatan_baru)

        self.simpan_data()
        return True

    def edit_kegiatan(self, index, nama, anggaran):
        nama = nama.strip()

        if not nama or anggaran <= 0:
            return False

        if index < 0 or index >= len(self.daftar_kegiatan):
            return False

        # Memeriksa nama yang sama
        for i, kegiatan in enumerate(self.daftar_kegiatan):
            if i != index and kegiatan.get_nama().lower() == nama.lower():
                return False

        kegiatan = self.daftar_kegiatan[index]
        nama_lama = kegiatan.get_nama()

        # Memperbarui data kegiatan
        kegiatan.set_nama(nama)
        kegiatan.set_anggaran(anggaran)

        # Memperbarui nama pada transaksi terkait
        for transaksi in self.daftar_transaksi:
            if transaksi.kegiatan == nama_lama:
                transaksi.kegiatan = nama

        self.simpan_data()
        return True

    def hapus_kegiatan(self, index):
        if index < 0 or index >= len(self.daftar_kegiatan):
            return False

        kegiatan = self.daftar_kegiatan[index]
        nama = kegiatan.get_nama()

        # Menghapus transaksi milik kegiatan tersebut
        self.daftar_transaksi = [
            transaksi for transaksi in self.daftar_transaksi
            if transaksi.kegiatan != nama
        ]

        del self.daftar_kegiatan[index]

        self.simpan_data()
        return True

    # =========================
    # PENGELOLAAN TRANSAKSI
    # =========================

    def tambah_transaksi(
        self, tanggal, kegiatan, jenis, jumlah, keterangan
    ):
        if jumlah <= 0:
            return False

        nama_kegiatan = kegiatan.strip()

        if not any(
            item.get_nama() == nama_kegiatan
            for item in self.daftar_kegiatan
        ):
            return False

        if jenis == "Pemasukan":
            transaksi_baru = Pemasukan(
                tanggal, nama_kegiatan, jumlah, keterangan
            )

        elif jenis == "Pengeluaran":
            transaksi_baru = Pengeluaran(
                tanggal, nama_kegiatan, jumlah, keterangan
            )

        else:
            return False

        self.daftar_transaksi.append(transaksi_baru)

        self.simpan_data()
        return True

    def hapus_transaksi(self, index):
        if index < 0 or index >= len(self.daftar_transaksi):
            return False

        del self.daftar_transaksi[index]

        self.simpan_data()
        return True

    # =========================
    # PERHITUNGAN KEUANGAN
    # =========================

    def hitung_total(self, jenis):
        total = 0

        for transaksi in self.daftar_transaksi:
            if transaksi.get_jenis() == jenis:
                total += transaksi.get_jumlah()

        return total

    def hitung_saldo(self):
        saldo = 0

        for transaksi in self.daftar_transaksi:
            saldo += transaksi.hitung_saldo()

        return saldo

    def hitung_pemasukan_kegiatan(self, nama_kegiatan):
        total = 0

        for transaksi in self.daftar_transaksi:
            if (
                transaksi.kegiatan == nama_kegiatan
                and transaksi.get_jenis() == "Pemasukan"
            ):
                total += transaksi.get_jumlah()

        return total

    def hitung_pengeluaran_kegiatan(self, nama_kegiatan):
        total = 0

        for transaksi in self.daftar_transaksi:
            if (
                transaksi.kegiatan == nama_kegiatan
                and transaksi.get_jenis() == "Pengeluaran"
            ):
                total += transaksi.get_jumlah()

        return total

    def hitung_sisa_anggaran(self, kegiatan):
        anggaran = kegiatan.get_anggaran()

        pemasukan = self.hitung_pemasukan_kegiatan(
            kegiatan.get_nama()
        )

        pengeluaran = self.hitung_pengeluaran_kegiatan(
            kegiatan.get_nama()
        )

        return anggaran + pemasukan - pengeluaran

    # =========================
    # MENYIMPAN DATA JSON
    # =========================

    def simpan_data(self):
        data = {
            "kegiatan": [
                {
                    "nama": kegiatan.get_nama(),
                    "anggaran": kegiatan.get_anggaran()
                }
                for kegiatan in self.daftar_kegiatan
            ],

            "transaksi": [
                {
                    "tanggal": transaksi.tanggal,
                    "kegiatan": transaksi.kegiatan,
                    "jenis": transaksi.get_jenis(),
                    "jumlah": transaksi.get_jumlah(),
                    "keterangan": transaksi.keterangan
                }
                for transaksi in self.daftar_transaksi
            ]
        }

        with open(
            self.file_data, "w", encoding="utf-8"
        ) as file:
            json.dump(
                data, file, indent=4, ensure_ascii=False
            )

    # =========================
    # MEMUAT DATA JSON
    # =========================

    def muat_data(self):
        if not os.path.exists(self.file_data):
            self.simpan_data()
            return

        try:
            with open(
                self.file_data, "r", encoding="utf-8"
            ) as file:
                data = json.load(file)

            self.daftar_kegiatan = [
                Kegiatan(item["nama"], item["anggaran"])
                for item in data.get("kegiatan", [])
            ]

            self.daftar_transaksi = []

            for item in data.get("transaksi", []):
                jenis = item["jenis"]

                if jenis == "Pemasukan":
                    transaksi = Pemasukan(
                        item["tanggal"],
                        item["kegiatan"],
                        item["jumlah"],
                        item.get("keterangan", "")
                    )

                elif jenis == "Pengeluaran":
                    transaksi = Pengeluaran(
                        item["tanggal"],
                        item["kegiatan"],
                        item["jumlah"],
                        item.get("keterangan", "")
                    )

                else:
                    continue

                self.daftar_transaksi.append(transaksi)

        except (
            json.JSONDecodeError,
            KeyError,
            TypeError,
            ValueError
        ):
            raise ValueError(
                "Data JSON tidak valid. Periksa kas_organisasi.json."
            )
