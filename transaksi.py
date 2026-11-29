class Transaksi:
    def __init__(
        self, tanggal, acara_id, jenis, jumlah,
        keterangan, id=None
    ):
        self.id = id
        self.tanggal = tanggal
        self.acara_id = acara_id
        self.jenis = jenis
        self.jumlah = jumlah
        self.keterangan = keterangan

    def to_dict(self):
        return {
            "id": self.id,
            "tanggal": self.tanggal,
            "acara_id": self.acara_id,
            "jenis": self.jenis,
            "jumlah": self.jumlah,
            "keterangan": self.keterangan
        }