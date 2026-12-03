
from transaksi import Transaksi


class Pemasukan(Transaksi):
    def __init__(self, tanggal, kegiatan, jumlah, keterangan):
        super().__init__(tanggal, kegiatan, jumlah, keterangan)

    def get_jenis(self):
        return "Pemasukan"

    def hitung_saldo(self):
        return self.get_jumlah()
