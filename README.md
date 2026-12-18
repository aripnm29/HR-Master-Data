# HR Master Data · TIF

Aplikasi intranet HR Master Data berdasarkan **HR Master Data Requirement & Database Blueprint v1.2**, dengan Django. Cakupan yang sudah dimodelkan meliputi karyawan dan status kerja, organisasi efektif, posisi/BP/Career Track, assignment definitif dan PJ, riwayat personalia, pendidikan, assessment, talent, kompetensi, aspirasi, usulan karier, committee, tracking HO, Training Plan & Budget, realisasi training per peserta, serta sertifikasi dan metadata dokumen.

## Menjalankan secara lokal

Gunakan virtual environment project yang sudah ada:

```bash
./.venv/bin/python manage.py migrate
./.venv/bin/python manage.py seed_hr
./.venv/bin/python manage.py createsuperuser
./.venv/bin/python manage.py runserver
```

Buka `http://127.0.0.1:8000/` lalu masuk memakai akun superuser. Administrasi data tersedia dari tombol **Kelola Data** atau `/admin/`.

Role awal dibuat oleh `seed_hr`:

- **HC Admin**: tambah, lihat, ubah, dan hapus data HR.
- **HC Regional**: tambah, lihat, dan ubah data tanpa hak hapus.
- **Management Viewer**: hanya melihat dashboard dan laporan agregat.

Tambahkan pengguna ke role melalui **Admin → Authentication and Authorization → Users**. Superuser dapat membuka dashboard tanpa penetapan role.

## Database dan konfigurasi

SQLite digunakan untuk pengembangan lokal. Blueprint menetapkan PostgreSQL untuk lingkungan intranet; arahkan `DB_ENGINE=postgresql` dan isi `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, serta `DB_PORT` ketika database tersedia. Pasang driver `psycopg` di lingkungan tersebut.

Sebelum deployment, set `DJANGO_SECRET_KEY` dengan secret acak, set `DJANGO_DEBUG=false`, dan isi `DJANGO_ALLOWED_HOSTS`. Berkas unggahan saat ini dicatat sebagai metadata dan path; integrasi managed storage serta kebijakan retensi masih perlu ditentukan.

## Prinsip data

- NIK unik menjadi identifier bisnis karyawan; PK dan FK memakai UUID.
- Assignment, versi organisasi, pemetaan posisi, histori dan status memakai tanggal efektif; histori tidak dihapus saat ada perubahan.
- BP memakai `level_order` sehingga BP bernilai urutan lebih kecil adalah jenjang lebih tinggi.
- Masa kerja pada posisi, BP, dan PSA harus dihitung dari histori efektifnya, tidak disimpan sebagai angka tetap.
- Assignment primary menggunakan pemeriksaan overlap pada formulir admin.
- Nilai usulan, disetujui, komitmen, dan realisasi anggaran disimpan terpisah.
- Status sertifikasi efektif dihitung dari expiry date; status administratif nonaktif tetap dihormati.

## Hal yang masih perlu validasi bisnis

Blueprint menandai struktur resmi BP VIII, nomenklatur/posisi dan Career Track, daftar kategori, kebijakan pengakuan jam training, kalender dan kewenangan anggaran, cost center, sumber angka realisasi Finance, kebijakan dokumen/retensi, serta data historis dan integrasi sebagai hal yang perlu dikonfirmasi HR/Finance sebelum produksi. Master awal seeded bersifat awal dan dapat diperbarui melalui admin; jangan anggap sebagai struktur final.
