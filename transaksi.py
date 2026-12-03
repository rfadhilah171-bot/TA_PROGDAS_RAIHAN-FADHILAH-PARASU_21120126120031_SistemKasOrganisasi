
from abc import ABC, abstractmethod


class Transaksi(ABC):
    def __init__(self, tanggal, kegiatan, jumlah, keterangan):
        self.tanggal = tanggal
        self.kegiatan = kegiatan
        self.__jumlah = jumlah
        self.keterangan = keterangan

    def get_jumlah(self):
        return self.__jumlah

    def set_jumlah(self, jumlah):
        if jumlah <= 0:
            raise ValueError("Jumlah transaksi harus lebih dari 0")
        self.__jumlah = jumlah

    @abstractmethod
    def get_jenis(self):
        pass

    @abstractmethod
    def hitung_saldo(self):
        pass
