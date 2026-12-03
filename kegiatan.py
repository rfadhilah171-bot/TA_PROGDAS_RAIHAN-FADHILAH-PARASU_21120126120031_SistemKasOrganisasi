
class Kegiatan:
    def __init__(self, nama, anggaran):
        self.__nama = nama
        self.__anggaran = anggaran

    def get_nama(self):
        return self.__nama

    def set_nama(self, nama):
        if not nama.strip():
            raise ValueError("Nama kegiatan tidak boleh kosong")
        self.__nama = nama

    def get_anggaran(self):
        return self.__anggaran

    def set_anggaran(self, anggaran):
        if anggaran <= 0:
            raise ValueError("Anggaran harus lebih dari 0")
        self.__anggaran = anggaran
