"""Membaca perpustakaan digital dan mencari potongan teks yang relevan (BM25)."""
import math
import re
from collections import Counter
from pathlib import Path

from docx import Document
from pypdf import PdfReader

FOLDER = Path(__file__).parent / "dokumen"
STOPWORDS = set(
    "yang dan di ke dari itu ini untuk dengan pada adalah atau sebagai dalam oleh "
    "apa apakah bagaimana siapa kapan dimana mana mengapa kenapa saya kami anda "
    "tentang jelaskan sebutkan ada tidak juga akan dapat bisa".split()
)


def tokenisasi(teks):
    return [k for k in re.findall(r"\w+", teks.lower()) if k not in STOPWORDS]


def baca_file(path):
    """Menghasilkan pasangan (halaman, teks). Halaman None jika bukan PDF."""
    jenis = path.suffix.lower()
    if jenis == ".pdf":
        for nomor, halaman in enumerate(PdfReader(path).pages, start=1):
            yield nomor, halaman.extract_text() or ""
    elif jenis == ".docx":
        dok = Document(path)
        baris = [p.text for p in dok.paragraphs]
        for tabel in dok.tables:
            baris += [" | ".join(c.text for c in r.cells) for r in tabel.rows]
        yield None, "\n".join(baris)
    elif jenis in (".txt", ".md"):
        yield None, path.read_text(encoding="utf-8", errors="ignore")


def potong(teks, ukuran=220, tumpang=40):
    kata = teks.split()
    for awal in range(0, len(kata), ukuran - tumpang):
        yield " ".join(kata[awal:awal + ukuran])
        if awal + ukuran >= len(kata):
            break


class Perpustakaan:
    def __init__(self, folder=FOLDER):
        self.potongan, self.gagal = [], []
        for path in sorted(folder.rglob("*")):
            if path.suffix.lower() not in (".pdf", ".docx", ".txt", ".md"):
                continue
            try:
                ada_teks = False
                for halaman, teks in baca_file(path):
                    for isi in potong(teks):
                        ada_teks = True
                        # nama file ikut diindeks agar judul dokumen bisa dicari
                        token = Counter(tokenisasi(path.stem.replace("_", " ") + " " + isi))
                        self.potongan.append(
                            {"file": path.name, "halaman": halaman, "teks": isi, "tf": token}
                        )
                if not ada_teks:
                    self.gagal.append(f"{path.name} (tidak ada teks, mungkin hasil pindai: perlu OCR)")
            except Exception as e:
                self.gagal.append(f"{path.name} ({e})")

        self.df = Counter(k for p in self.potongan for k in p["tf"])
        panjang = [sum(p["tf"].values()) for p in self.potongan]
        self.rata = sum(panjang) / len(panjang) if panjang else 1

    def cari(self, pertanyaan, jumlah=6, k1=1.5, b=0.75):
        n = len(self.potongan)
        kata = set(tokenisasi(pertanyaan))
        hasil = []
        for p in self.potongan:
            panjang = sum(p["tf"].values())
            skor = 0.0
            for k in kata:
                f = p["tf"].get(k, 0)
                if f:
                    idf = math.log(1 + (n - self.df[k] + 0.5) / (self.df[k] + 0.5))
                    skor += idf * f * (k1 + 1) / (f + k1 * (1 - b + b * panjang / self.rata))
            if skor > 0:
                hasil.append((skor, p))
        hasil.sort(key=lambda x: x[0], reverse=True)
        return [p for _, p in hasil[:jumlah]]
