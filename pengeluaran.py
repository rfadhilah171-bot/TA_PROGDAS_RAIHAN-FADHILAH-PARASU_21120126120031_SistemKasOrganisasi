from transaksi import Transaksi

class Pengeluaran(Transaksi):
    def __init__(self, tanggal, kegiatan, jumlah, keterangan):
        super().__init__(tanggal, kegiatan, jumlah, keterangan)

    def get_jenis(self):
        return "Pengeluaran"

    def hitung_saldo(self):
        return -self.get_jumlah()
