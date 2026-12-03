# Alasan Menggunakan Konsep Berorientasi Objek

Dokumen ini disiapkan untuk presentasi dan wawancara. Setiap bagian menjawab tiga hal: **di mana** konsepnya dipakai, **mengapa** dipilih, dan **apa akibatnya jika tidak dipakai**. Bagian akhir berisi panduan perubahan kecil yang mungkin diminta penguji.

## 1. Encapsulation (atribut private/protected dan `@property`)

**Di mana.** Semua class di `src/model/`. Contoh: `Pengguna.nama` disimpan di `self.__nama` (private) dan hanya bisa diubah lewat setter; `Pengguna._id` dan `Pengguna._kode` bersifat protected; `Course.kapasitas` disimpan di `self.__kapasitas`.

**Mengapa dipilih.**
- Aturan data cukup ditulis **sekali di setter**, lalu berlaku untuk semua jalur: input dari TUI, data dari database, maupun kode lain. Contoh: `Progres.nilai` menolak nilai di luar 0-100, `Course.kapasitas` menolak nilai yang kurang dari jumlah peserta, `Tugas.deadline` menolak format selain `YYYY-MM-DD`.
- Atribut private (`__nama`) dipakai untuk data yang tidak boleh diubah langsung dari luar class. Atribut protected (`_id`, `_kode`) dipakai untuk data yang boleh diakses subclass (misalnya `Instruktur` mewarisi `_id` dari `Pengguna`).
- Setter memunculkan `DataTidakValidError` (bukan `print`), sehingga pemanggil tahu operasinya gagal dan dapat memutuskan cara menanganinya.

**Jika tidak dipakai.** Atribut publik biasa dapat diisi nilai sembarang (misalnya kapasitas -5 atau nilai 150) dan data yang rusak baru ketahuan setelah masuk database.

## 2. Inheritance (pewarisan)

**Di mana.**
- `Pengguna` → `Instruktur`, `Mahasiswa`
- `Konten` → `Video`, `Kuis`, `Tugas`
- `DapatDinilaiMixin` + `Konten` → `Kuis`, `Tugas` (multiple inheritance / mixin)

**Mengapa dipilih.**
- Hubungannya benar-benar "adalah sebuah" (*is-a*): instruktur adalah pengguna, video adalah konten. Atribut dan validasi yang sama (kode, nama, email; judul konten) ditulis sekali di class induk dan dipanggil subclass lewat `super().__init__()`.
- **Mixin** dipilih untuk perilaku penilaian karena hanya `Kuis` dan `Tugas` yang punya nilai, sedangkan `Video` tidak. Kalau `lulus()` ditaruh di `Konten`, `Video` ikut punya method yang tidak masuk akal; kalau dibuat cabang pewarisan sendiri, hierarkinya menjadi dua jalur yang tumpang tindih.
- Urutan basis `class Kuis(DapatDinilaiMixin, Konten)` disengaja: mixin ditaruh lebih dulu agar atribut kelas `dapat_dinilai = True` milik mixin menimpa `dapat_dinilai = False` milik `Konten`. MRO `Kuis`: `Kuis → DapatDinilaiMixin → Konten → ABC → object`.

**Jika tidak dipakai.** Kode kode/nama/email akan disalin di dua class, dan setiap perbaikan validasi harus dilakukan berkali-kali.

## 3. Polymorphism (method overriding)

**Di mana.**
- `Pengguna.peran()` di-override: `Instruktur` mengembalikan `"instruktur"`, `Mahasiswa` mengembalikan `"mahasiswa"`. Nilainya sekaligus dipakai sebagai isi kolom `peran` di database.
- `Konten.deskripsi()` dan `Konten.kolom_spesifik()` di-override oleh `Video`, `Kuis`, `Tugas`.
- `Progres.selesaikan()` memakai `self._konten.dapat_dinilai` tanpa memeriksa tipe konten satu per satu.

**Mengapa dipilih.**
- Kode pemanggil memperlakukan semua konten sama. Contohnya `KontenRepository.tambah()` cukup memanggil `konten.kolom_spesifik()`, dan TUI cukup mencetak `str(konten)` yang memanggil `deskripsi()` milik subclass yang sebenarnya. Tidak ada rantai `if tipe == "video" ... elif tipe == "kuis"` di repository maupun TUI.
- Menambah tipe konten baru (misalnya Podcast) cukup dengan menambah subclass dan mendaftarkannya di `Konten.buat()`; repository, service, dan TUI tidak perlu diubah.

**Jika tidak dipakai.** Setiap tempat yang menampilkan atau menyimpan konten harus punya percabangan sendiri, dan lupa memperbarui salah satunya menimbulkan bug.

## 4. Abstraksi (ABC dan `@abstractmethod`)

**Di mana.**
- `Pengguna(ABC)` dengan `peran()` abstrak.
- `Konten(ABC)` dengan `tipe`, `deskripsi()`, dan `kolom_spesifik()` abstrak.
- `BaseRepository(ABC)` dengan `tabel`, `ambil_semua()`, dan `hapus()` abstrak.

**Mengapa dipilih.**
- `Pengguna` dan `Konten` tidak pernah berdiri sendiri: tidak ada "pengguna umum" atau "konten umum". Dengan ABC, Python menolak `Pengguna(...)` atau `Konten(...)` langsung (`TypeError`), sehingga object yang setengah jadi tidak mungkin dibuat.
- `@abstractmethod` memaksa setiap subclass mengimplementasikan method wajib. Subclass baru yang lupa `deskripsi()` langsung gagal saat dibuat, bukan saat method dipanggil.
- `BaseRepository` menetapkan kontrak yang sama untuk semua repository (tabel, baca semua, hapus) dan menyimpan logika bersama: eksekusi query berparameter dan penerjemahan error database.

**Jika tidak dipakai.** Kontrak antar-class hanya berupa kesepakatan lisan; subclass yang tidak lengkap baru ketahuan saat program berjalan.

## 5. Composition, aggregation, dan association

| Relasi | Alasan | Saat induk dihapus |
|---|---|---|
| `Course` ◆ `Modul`, `Modul` ◆ `Konten` (composition) | Modul dan konten tidak bermakna di luar course/modulnya. Saat course dibuat, modul "Pengantar" ikut dibuat oleh `CourseService.buat_course()`. | Di database: `ON DELETE CASCADE`, modul dan konten ikut terhapus. |
| `Course` ◇ `Mahasiswa` (aggregation) | Mahasiswa ada lebih dulu dan bisa mengikuti banyak course. Tabel `pendaftaran` hanya menghubungkan keduanya. | Hanya baris `pendaftaran` yang terhapus; data mahasiswa tetap ada. |
| `Instruktur` — `Course` (association) | Keduanya berdiri sendiri. | Instruktur **tidak boleh** dihapus selagi masih mengampu course (`DataMasihDipakaiError`). |
| `Mahasiswa` — `Progres` — `Konten` (association) | Progres adalah catatan hubungan mahasiswa dan konten. | Progres terhapus jika mahasiswa atau konten dihapus (CASCADE). |

## 6. Pemisahan layer: model, repository, service, UI

**Di mana.** Folder `src/model/`, `src/repository/`, `src/service/`, dan `src/ui/`.

**Mengapa dipilih.**
- **Model**: hanya data dan aturan validasi; tidak tahu database maupun layar. Karena itu model bisa diuji tanpa SQLite.
- **Repository**: seluruh SQL ada di satu tempat, mudah dicari dan diganti (misalnya ke MySQL) tanpa menyentuh service atau TUI. Semua query berparameter (`?`).
- **Service**: aturan bisnis yang melibatkan beberapa tabel, misalnya "mendaftar hanya jika course belum penuh dan mahasiswa belum terdaftar" (`BelajarService.daftar_course`). Aturan ini bukan milik satu model, juga bukan urusan SQL.
- **UI**: satu-satunya layer yang memakai `console.print`, sehingga tampilan dapat diganti (misalnya menjadi web) tanpa mengubah logika. Class domain dan repository tidak pernah mencetak apa pun; mereka mengembalikan data atau memunculkan exception.

**Jika tidak dipakai.** SQL, aturan bisnis, dan `print` tercampur dalam satu fungsi; mengganti database atau tampilan berarti mengubah hampir semua kode.

## 7. Exception handling dan custom exception

**Di mana.** `src/exceptions.py` (hierarki), `BaseRepository._terjemahkan_integritas()` (penerjemah error database), `AplikasiTUI._aman()` (penangkap di lapisan tampilan).

**Mengapa dipilih.**
- Satu base `LMSError` memungkinkan TUI menangkap semua kesalahan aplikasi dengan satu `except LMSError`, sementara kasus khusus tetap bisa ditangkap lebih spesifik (urutan `except` dari spesifik ke umum).
- Error database diterjemahkan menjadi bahasa domain: pelanggaran `UNIQUE` menjadi `DataDuplikatError`, pelanggaran foreign key saat `DELETE` menjadi `DataMasihDipakaiError`, selebihnya `RepositoriError`. Pesan `sqlite3` mentah tidak pernah sampai ke pengguna, dan penggantian database tidak mengubah exception yang ditangani service.
- `raise ... from e` dipakai agar penyebab asli (`ValueError`, `sqlite3.Error`) tetap tersimpan di `__cause__` untuk keperluan debugging.
- `DataTidakValidError` juga mewarisi `ValueError` agar kode yang menangkap `ValueError` bawaan tetap bekerja.

## 8. Elemen lain yang dipakai dan alasannya

| Elemen | Lokasi | Alasan |
|---|---|---|
| Class attribute (`Pengguna.jumlah_dibuat`, `Konten.dapat_dinilai`) | `model/` | Data milik class, bukan milik tiap object; `dapat_dinilai` dibaca polimorfik oleh `Progres` |
| `@classmethod` (`Konten.buat`) | `model/konten.py` | Alternative constructor (factory): membuat subclass yang tepat dari nama tipe di database |
| `@staticmethod` (`Pengguna.validasi_email`, `BelajarService.persentase`) | model dan service | Fungsi murni yang tidak memerlukan `self` |
| `__str__`, `__eq__`, `__hash__` | `Pengguna`, `Course`, `Konten` | Tampilan teks; kesetaraan berdasarkan kode (bukan alamat memori) |
| Dependency injection manual | `main.py` (`buat_aplikasi`) | Repository dan service menerima dependensinya lewat constructor, sehingga mudah diganti atau diuji dengan database sementara (dipakai `buat_tangkapan_layar.py`) |
| Query berparameter | semua repository | Mencegah SQL injection dan masalah tanda kutip; nama tabel pada `DELETE FROM {tabel}` berasal dari konstanta class, bukan input pengguna |
| `PRAGMA foreign_keys = ON` | `Database.koneksi()` | SQLite tidak menegakkan foreign key secara bawaan |

## 9. Panduan perubahan kecil saat wawancara

Format: **permintaan → file yang diubah → langkah**. Setelah mengubah, jalankan `python src/main.py` untuk memastikan berjalan. Jika skema berubah, hapus `data/lms.db` agar dibuat ulang.

1. **Ubah batas nilai (misalnya nilai maksimal 100 menjadi 10).**
   `model/progres.py`, setter `nilai`: ubah `0 <= nilai <= 100`. Untuk `nilai_lulus`, ubah setter di `DapatDinilaiMixin` (`model/konten.py`). Kolom `CHECK` di `database.py` juga diubah.

2. **Tambah aturan "durasi video maksimal 180 menit".**
   `model/konten.py`, setter `Video.durasi_menit`: tambahkan `if nilai > 180: raise DataTidakValidError("durasi_menit", nilai, "maksimal 180 menit")`.

3. **Tambah atribut baru pada Course (misalnya `sks`).**
   (a) `database.py`: kolom `sks INTEGER` pada tabel `course`; (b) `model/course.py`: atribut `__sks` dengan property dan setter; (c) `repository/course_repository.py`: tambahkan kolom pada `INSERT`/`UPDATE` dan `_ke_objek`; (d) `service/course_service.py` dan `ui/tui.py`: tambahkan parameter dan prompt.

4. **Tambah tipe konten baru (Podcast).**
   (a) `database.py`: tambahkan `'podcast'` pada `CHECK` kolom `tipe`; (b) `model/konten.py`: buat `class Podcast(Konten)` dengan `tipe`, `deskripsi()`, `kolom_spesifik()`, lalu tambahkan cabang `"podcast"` di `Konten.buat()`; (c) `ui/tui.py`: tambahkan `"podcast"` pada `choices` dan cabang di `_spesifik()`. Repository dan service tidak berubah (bukti polimorfisme).

5. **Tambah status progres baru.**
   `database.py`: tambahkan nilai pada `CHECK` kolom `status`; `model/progres.py`: atur kapan status dipakai di `selesaikan()`.

6. **Tambah menu baru (misalnya "Cari pengguna").**
   `ui/tui.py`: tambahkan method aksi, lalu tambahkan satu entri ke dictionary opsi pada `menu_pengguna()`. Jika butuh query baru, tambahkan method di `PenggunaRepository` (dengan `?`) dan method di `PenggunaService`.

7. **Ubah aturan pendaftaran (misalnya maksimal 3 course per mahasiswa).**
   Tambahkan method `hitung_course_mahasiswa()` di `PendaftaranRepository`, lalu cek di `BelajarService.daftar_course()` dan munculkan exception baru (tambahkan class turunan `LMSError` di `exceptions.py`).

8. **Ubah format pesan error.**
   Pesan ada di constructor tiap exception pada `exceptions.py`; tampilannya diatur di `AplikasiTUI._aman()`.

## 10. Pertanyaan yang mungkin diajukan penguji

- **Mengapa `Pengguna` dibuat abstrak?** Tidak ada pengguna "umum"; peran selalu instruktur atau mahasiswa. ABC mencegah object setengah jadi dan memaksa subclass mengimplementasikan `peran()`.
- **Apa bedanya `_atribut` dan `__atribut`?** Satu garis bawah adalah konvensi protected (boleh dipakai subclass); dua garis bawah memicu name mangling sehingga sulit diakses dari luar class. Keduanya tetap dibaca lewat `@property`.
- **Mengapa mixin, bukan pewarisan biasa?** Perilaku penilaian dibutuhkan sebagian cabang saja (`Kuis`, `Tugas`) dan bukan bagian dari makna "konten". Mixin menambahkannya tanpa menambah jalur pewarisan.
- **Apa itu MRO dan mengapa urutan basisnya penting?** Urutan Python mencari method/atribut. Mixin ditaruh lebih dulu agar `dapat_dinilai = True` milik mixin menang atas `False` milik `Konten`. Cek dengan `Kuis.__mro__`.
- **Mengapa SQL hanya di repository?** Agar query mudah dicari dan diganti (SQLite ke MySQL) tanpa menyentuh service dan TUI.
- **Mengapa memakai query berparameter?** Nilai dikirim terpisah dari teks SQL sehingga tidak bisa mengubah struktur query (SQL injection) dan tanda kutip aman.
- **Apa bedanya `ValueError` dan `DataTidakValidError`?** `DataTidakValidError` adalah turunan `LMSError` (sekaligus `ValueError`) yang membawa konteks (`field`, `nilai`, `alasan`), sehingga TUI dapat menangkap semua kesalahan aplikasi lewat `LMSError`.
- **Mengapa service dan repository dipisah?** Repository hanya tahu cara menyimpan dan mengambil data; service tahu aturan bisnis yang melibatkan banyak tabel dan memanggil beberapa repository.
- **Apa yang terjadi jika course dihapus?** Modul, konten, dan pendaftarannya ikut terhapus (`ON DELETE CASCADE`, composition). Data mahasiswa dan instruktur tetap ada.
- **Bagaimana progres dibuat?** Secara malas (lazy): `ProgresRepository.buat_yang_belum_ada()` menambahkan progres `belum` untuk konten yang belum punya catatan, sehingga konten yang ditambahkan setelah mahasiswa mendaftar tetap muncul.
