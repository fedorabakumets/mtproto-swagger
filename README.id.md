# Telegram MTProto Swagger

[English](README.en.md) · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md) · [Español](README.es.md) · [العربية](README.ar.md) · [Français](README.fr.md) · [বাংলা](README.bn.md) · [Português](README.pt.md) · **Bahasa Indonesia** · [اردو](README.ur.md) · [Русский](README.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [Naijá](README.pcm.md) · [مصري](README.arz.md)

Referensi Swagger Interaktif untuk **klien Telegram API (MTProto)**. Jelajahi 783 metode dari TL lapisan 225, dengan pencarian, deskripsi parameter, skema respons, dan kesalahan RPC.

[Open Swagger](https://mtproto-swagger-test-production.up.railway.app/?lang=id) · [OpenAPI JSON](https://mtproto-swagger-test-production.up.railway.app/openapi.json?lang=id) · [Laporkan masalah](https://github.com/fedorabakumets/mtproto-swagger/issues/new)

## Cara menggunakan

- Buka metode untuk melihat jenis TL-nya, kolom yang wajib diisi, respons, dan tautan ke dokumentasi Telegram.
- Untuk menjalankan metode, klik **Otorisasi** dan masukkan `api_id`, `api_hash` dan Telethon resmi `StringSession` Anda. Klik **Coba**, isi kolom dan tinjau JSON sebelum mengonfirmasi.
- Bagian **Responses** menunjukkan status HTTP, isi JSON, header respons, dan perintah PowerShell yang dapat disalin. Nilai TL `long` dikembalikan sebagai string desimal untuk mempertahankan semua 64 bit.

Kredensial tetap berada di memori tab yang terbuka. Saat Anda mengonfirmasi panggilan, browser mengirimkannya ke adaptor HTTP, yang memanggil Telegram melalui Telethon. Ketersediaan metode bergantung pada versi Telethon, jenis akun, dan izin. Ini adalah proyek independen.

## Jalankan secara lokal

```powershell
python -m pip install telethon==1.46.0
python server.py
```

Buka [Swagger di localhost](http://127.0.0.1:8766/?lang=id). Anda dapat menelusuri referensi tanpa sesi Telegram. Gunakan `fetch_schema.py` dan `fetch_method_docs.py` untuk memperbarui snapshot dokumentasi.

## Sumber

- [Skema TL Telegram](https://core.telegram.org/schema)
- [Klien Telegram API metode](https://core.telegram.org/methods)
- [Teleton Mentah API](https://docs.telethon.dev/en/stable/concepts/full-api.html)
