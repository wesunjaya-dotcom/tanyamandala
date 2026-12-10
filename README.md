# tanyamandala.com

Chat tanya jawab cagar budaya dengan RAG: pertanyaan -> cari di folder `dokumen/` -> Claude menyusun jawaban dengan nomor sumber.

## Menjalankan di komputer (Windows)
1. Pasang Python 3.10 atau lebih baru dari python.org (centang "Add to PATH").
2. Buka Command Prompt di folder ini, lalu:

       python -m venv .venv
       .venv\Scripts\activate
       pip install -r requirements.txt
       copy .env.example .env

3. Isi `ANTHROPIC_API_KEY` di file `.env` (dibuat di console.anthropic.com, berbayar sesuai pemakaian).
   Tanpa kunci, website tetap jalan dalam mode uji: hanya menampilkan kutipan.
4. Taruh dokumen (PDF, DOCX, TXT, MD) di folder `dokumen/`.
5. Jalankan:  `uvicorn app:app`  lalu buka http://localhost:8000

Di Mac/Linux: `source .venv/bin/activate` dan `cp .env.example .env`.

Setiap menambah atau mengubah dokumen, hentikan server (Ctrl+C) lalu jalankan lagi.

## Susunan file
- `static/index.html`  tampilan chat
- `app.py`             server dan aturan jawaban AI
- `rag.py`             pembaca dokumen dan pencarian
- `dokumen/`           perpustakaan digital (tidak bisa diunduh langsung dari web)

## Batasan versi awal
- Pencarian berbasis kata kunci (BM25): sinonim belum dikenali. Tahap berikutnya: pencarian semantik (embedding).
- PDF hasil pindai harus di-OCR lebih dulu.
- Indeks disimpan di memori: cocok untuk koleksi kecil sampai menengah.

## Sebelum dipublikasikan
- Perlu hosting yang bisa menjalankan Python (VPS atau layanan aplikasi), bukan hosting statis/PHP biasa. Pasang HTTPS.
- Kutipan dokumen dikirim ke layanan AI dan ditampilkan ke pengunjung. Jangan masukkan dokumen rahasia,
  data pribadi, lokasi rinci temuan yang rawan penjarahan, atau karya tanpa izin.
- Pasang batas belanja di konsol API. Pembatas 10 pertanyaan/menit per IP hanya perlindungan dasar
  (di belakang reverse proxy, atur agar IP asli pengunjung diteruskan).
