
import tkinter as tk


def buat_tombol(parent, teks, perintah, warna):
    warna_tombol = {
        "biru": "#2563EB",
        "merah": "#DC2626"
    }

    return tk.Button(
        parent,
        text=teks,
        command=perintah,
        bg=warna_tombol[warna],
        fg="white",
        activebackground=warna_tombol[warna],
        activeforeground="white",
        font=("Arial", 9, "bold"),
        relief="flat",
        padx=12,
        pady=7,
        cursor="hand2"
    )


def format_rupiah(jumlah):
    return f"Rp{jumlah:,}".replace(",", ".")

