class Kegiatan:
    def __init__(self, nama, anggaran, id=None):
        self.id = id
        self.nama = nama
        self.anggaran = anggaran

    def to_dict(self):
        return {
            "id": self.id,
            "nama": self.nama,
            "anggaran": self.anggaran
        }