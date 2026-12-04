#!/usr/bin/env python3
"""SOL Tomorrow: The Sharpest Call Wins — penulis entri.

Membaca call harga SOL dari call.txt (sumber utama) dan menulisnya
sebagai teks UTF-8 ke /output/entry.txt. Deterministik, tanpa network,
tanpa dependensi di luar pustaka standar Python 3. Jalan dalam <1 detik.

Call-nya: SOL ditutup besok (5 Des 2026) di kisaran $68-$70 — pantulan
dari low mingguan $63.20, sudah merebut kembali $65, dan merangkak naik
sementara pasar yang lebih luas menstabil. Invalidasi: penutupan harian
di bawah $63.20 membatalkan call ini.

Harga acuan (CoinGecko, 4 Des 2026 ~17:07 WIB): SOL $66.68, +1.44%
dalam 24 jam (24 jam lalu ~$65.08); range 7 hari $63.20-$73.87.

Catatan desain:
- Program ini tidak mengambil harga live dan tidak memakai network:
  call ditulis manusia dari harga yang diverifikasi koordinator, lalu
  program hanya memvalidasi dan menyalinnya. Itu disengaja — harness
  berjalan di sandbox tanpa network, jadi harga live tidak mungkin
  diambil di sana, dan call yang deterministik selalu lolos reproduksi.
- Tanda hubung dipakai (bukan en-dash) agar teks tetap ASCII murni dan
  jumlah karakternya stabil di semua pembaca UTF-8.
"""

import os
import sys

# Batas panjang entri menurut aturan bounty (karakter, bukan byte).
MIN_LEN = 1
MAX_LEN = 300

# Cadangan bila call.txt tidak ditemukan di samping skrip ini.
# Isinya sama persis dengan call.txt, jadi hasil akhirnya identik.
FALLBACK_CALL = (
    "SOL closes tomorrow around $68-$70: it bounced off the $63.20 weekly "
    "low, reclaimed $65, and is grinding higher while the broader market "
    "steadies. A daily close below $63.20 invalidates the call."
)


def call_path() -> str:
    """Lokasi call.txt, selalu di samping file program ini."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "call.txt")


def read_call() -> str:
    """Ambil call dari call.txt; pakai cadangan bila file hilang/kosong."""
    path = call_path()
    try:
        with open(path, "r", encoding="utf-8") as handle:
            text = handle.read().strip()
    except (OSError, UnicodeDecodeError):
        text = ""
    return text if text else FALLBACK_CALL


def check_length(text: str) -> int:
    """Pastikan panjang call dalam batas bounty; kembalikan jumlah karakter.

    Aturan harness: 1-300 karakter, bukan hanya spasi, tanpa spasi
    berlebih di ujung. Call yang gagal validasi berarti program gagal —
    lebih baik gagal keras di sini daripada mengirim entri tak valid.
    """
    n = len(text)
    if not MIN_LEN <= n <= MAX_LEN:
        raise ValueError(f"call {n} karakter, di luar batas {MIN_LEN}-{MAX_LEN}")
    if text != text.strip() or not text.strip():
        raise ValueError("call kosong atau berisi spasi berlebih di ujung")
    return n


def check_content(text: str) -> None:
    """Pastikan call memuat tiga unsur yang dinilai juri berpasangan.

    Juri membandingkan entry berpasangan dan yang menang adalah yang
    memprediksi harga konkret + tesis pasar + level invalidasi yang
    bisa dicek. Teks tanpa prediksi harga kalah dari yang memprediksi.
    """
    # Harga konkret: kisaran target penutupan besok.
    if "$68" not in text or "$70" not in text:
        raise ValueError("call harus memuat harga target konkret ($68-$70)")
    # Tesis: pantulan dari low mingguan dan reclaim $65.
    if "$63.20" not in text or "$65" not in text:
        raise ValueError("call harus memuat tesis (low $63.20, reclaim $65)")
    # Invalidasi yang bisa dicek: close harian di bawah $63.20.
    if "invalidates" not in text.lower():
        raise ValueError("call harus memuat level invalidasi")


def write_entry(text: str) -> str:
    """Tulis call ke /output/entry.txt dan kembalikan lokasinya."""
    os.makedirs("/output", exist_ok=True)
    out = "/output/entry.txt"
    with open(out, "w", encoding="utf-8") as handle:
        handle.write(text)
    return out


def run() -> int:
    """Alur utama: baca call, validasi panjang + isi, tulis entry."""
    text = read_call()
    n = check_length(text)
    check_content(text)
    out = write_entry(text)
    print(f"OK: {out} ditulis, {n} karakter")
    return 0


if __name__ == "__main__":
    sys.exit(run())
