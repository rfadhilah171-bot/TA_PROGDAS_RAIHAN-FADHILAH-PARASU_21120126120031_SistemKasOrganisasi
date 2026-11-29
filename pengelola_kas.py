import json
import os
import uuid

from kegiatan import Kegiatan
from transaksi import Transaksi


class PengelolaKas:
    def __init__(self):
        folder_data = os.path.join(
            os.path.dirname(__file__), "data"
        )

        os.makedirs(folder_data, exist_ok=True)

        self.file_data = os.path.join(
            folder_data, "kas_organisasi.json"
        )

        self.acara = []
        self.transaksi = []

        self.muat_data()

    def buat_id(self):
        return str(uuid.uuid4())

    # =========================
    # PENGELOLAAN ACARA
    # =========================

    def tambah_acara(self, nama, anggaran):
        for acara in self.acara:
            if acara.nama.lower() == nama.lower():
                return False

        acara_baru = Kegiatan(
            nama, anggaran, self.buat_id()
        )

        self.acara.append(acara_baru)
        self.simpan_data()
        return True

    def hapus_acara(self, acara_id):
        self.acara = [
            acara for acara in self.acara
            if acara.id != acara_id
        ]

        # Hapus transaksi yang berhubungan dengan acara
        self.transaksi = [
            transaksi for transaksi in self.transaksi
            if transaksi.acara_id != acara_id
        ]

        self.simpan_data()

    def cari_acara(self, acara_id):
        for acara in self.acara:
            if acara.id == acara_id:
                return acara
        return None

    # =========================
    # PENGELOLAAN TRANSAKSI
    # =========================

    def tambah_transaksi(
        self, tanggal, acara_id, jenis,
        jumlah, keterangan
    ):
        if self.cari_acara(acara_id) is None:
            return False

        transaksi_baru = Transaksi(
            tanggal,
            acara_id,
            jenis,
            jumlah,
            keterangan,
            self.buat_id()
        )

        self.transaksi.append(transaksi_baru)
        self.simpan_data()
        return True

    def hapus_transaksi(self, transaksi_id):
        self.transaksi = [
            transaksi for transaksi in self.transaksi
            if transaksi.id != transaksi_id
        ]

        self.simpan_data()

    # =========================
    # PERHITUNGAN KAS
    # =========================

    def hitung_total(self, jenis):
        total = 0

        for transaksi in self.transaksi:
            if transaksi.jenis == jenis:
                total += transaksi.jumlah

        return total

    def hitung_saldo(self):
        pemasukan = self.hitung_total("Pemasukan")
        pengeluaran = self.hitung_total("Pengeluaran")

        return pemasukan - pengeluaran

    def hitung_pengeluaran_acara(self, acara_id):
        total = 0

        for transaksi in self.transaksi:
            if (
                transaksi.acara_id == acara_id
                and transaksi.jenis == "Pengeluaran"
            ):
                total += transaksi.jumlah

        return total

    # =========================
    # PENYIMPANAN DATA
    # =========================

    def simpan_data(self):
        data = {
            "acara": [
                acara.to_dict() for acara in self.acara
            ],
            "transaksi": [
                transaksi.to_dict()
                for transaksi in self.transaksi
            ]
        }

        with open(
            self.file_data, "w", encoding="utf-8"
        ) as file:
            json.dump(
                data, file, indent=4, ensure_ascii=False
            )

    def muat_data(self):
        if not os.path.exists(self.file_data):
            self.simpan_data()
            return

        try:
            with open(
                self.file_data, "r", encoding="utf-8"
            ) as file:
                data = json.load(file)

            # Membaca format baru atau format lama
            data_acara = data.get(
                "acara", data.get("kegiatan", [])
            )

            for item in data_acara:
                self.acara.append(
                    Kegiatan(
                        item["nama"],
                        int(item.get("anggaran", 0)),
                        item.get("id") or self.buat_id()
                    )
                )

            # Membuat pemetaan nama acara untuk data lama
            peta_acara = {
                acara.nama: acara.id
                for acara in self.acara
            }

            for item in data.get("transaksi", []):
                acara_id = item.get("acara_id")

                # Jika data berasal dari versi sebelumnya
                if not acara_id:
                    nama_acara = item.get("kegiatan")
                    acara_id = peta_acara.get(nama_acara)

                if acara_id and self.cari_acara(acara_id):
                    self.transaksi.append(
                        Transaksi(
                            item["tanggal"],
                            acara_id,
                            item["jenis"],
                            int(item["jumlah"]),
                            item.get("keterangan", ""),
                            item.get("id") or self.buat_id()
                        )
                    )

        except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
            raise ValueError(
                "Data kas tidak dapat dibaca. "
                "Periksa file kas_organisasi.json."
            ) from error