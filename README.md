# Chatbot Tanya Jawab Python (Fine-Tuning GPT-2)

Projek UAS Pembelajaran Mendalam, Informatika, Universitas Atma Jaya Yogyakarta, Gasal 2026/2027.
Kelas A, Kelompok **PYchatbot**.

## Link
- Aplikasi (Streamlit Cloud): https://pychatbot-a.streamlit.app/
- GitHub: https://github.com/ivanderwilsonwijaya/Projek-UAS-PM_A_PYchatbot
- Model (Hugging Face): https://huggingface.co/ivander2006/PYchatbot
- Dataset: https://github.com/ivanderwilsonwijaya/Projek-UAS-PM_A_PYchatbot/blob/main/original_dataset.csv

## Anggota
| Nama | NPM | Tugas |
|---|---|---|
| Samuel Christovel Siahaan | 240712922 | Dataset dan tokenisasi |
| Ivander Wilson Wijaya | 240712930 | Fine-tuning model |
| Tri Jaya Aditya Sinaga | 240712995 | Prediksi dan evaluasi |
| Rapha Shalom Parapat | 240712999 | Aplikasi Streamlit dan deployment |

## Deskripsi
Chatbot berbahasa Indonesia untuk menjawab pertanyaan seputar Python. Model GPT-2 small
(124 juta parameter) di-finetune dengan data tanya jawab, lalu dipakai di aplikasi chat Streamlit.

## Alur Pengerjaan
1. **Dataset:** `original_dataset.csv` (5.648 baris percakapan) diubah ke format
   `instruction`, `input`, `output`. Pertanyaan kembar dibuang, lalu data dibagi
   4.833 train, 284 validasi, dan 570 test.
2. **Tokenisasi dan prompt:** tokenizer `tiktoken` (GPT-2) dengan template
   `### Instruction: ... ### Response: ...`, `InstructionDataset`, dan `custom_collate_fn`.
3. **Fine-tuning:** GPT-2 small, 5 epoch, AdamW (lr 5e-5), batch 8, GPU T4 (±34 menit).
4. **Prediksi:** jawaban untuk seluruh test set disimpan di `test_predictions.json`
   pada field `model_response`.
5. **Evaluasi:** LLM lain (Qwen2.5-1.5B-Instruct) memberi skor 0 sampai 5, skor tidak valid
   ditangani dengan percobaan ulang.
6. **Aplikasi:** chat Streamlit dengan riwayat percakapan. Model diunduh dari Hugging Face
   saat aplikasi berjalan.

## Isi Repository
- `original_dataset.csv`: dataset
- `Notebook_LLM_CHAT_A_PYchatbot.ipynb`: fine-tuning, prediksi, dan evaluasi
- `test_predictions.json`: hasil prediksi test set beserta skor
- `MainStreamlit_A_PYchatbot.py`: aplikasi chatbot
- `requirements.txt`: daftar library
- `README.md`: dokumen ini

## Cara Menjalankan
```bash
pip install -r requirements.txt
streamlit run MainStreamlit_A_PYchatbot.py
```
Buka `http://localhost:8501`. Model diunduh otomatis dari Hugging Face pada pemakaian pertama
(±250 MB). Aplikasi berjalan di CPU.

## Hasil
| Metrik | Awal | Akhir |
|---|---|---|
| Train loss | 5,29 | 0,72 |
| Validation loss | 5,28 | 0,90 |

Evaluasi LLM-judge pada 570 data test (skor 0 sampai 5): rata-rata **1,53**, median 1.

| Skor | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Jumlah | 50 | 328 | 111 | 15 | 52 | 14 |

Sebanyak 66 jawaban (11,6%) mendapat skor 4 atau 5.

## Pengujian Aplikasi
Lima skenario diuji langsung di aplikasi yang sudah di-deploy (https://pychatbot-a.streamlit.app/).
Skenario 1, 2, 3, dan 5 dilakukan berurutan dalam satu sesi chat, skenario 4 di sesi baru.
Screenshot ada di folder `screenshot/`.

| No | Skenario | Pertanyaan | Jawaban model (ringkas) | Penilaian |
|---|---|---|---|---|
| 1 | Konsep | Apa itu list comprehension di Python? | Menyebutnya "kata kunci" untuk mengubah elemen list, dengan contoh `[x*2 for x in range(5)]` | Sebagian benar. Contoh kodenya valid, tetapi istilah "kata kunci" dan penjelasannya tidak tepat |
| 2 | Kode error | Saya menjalankan print(nama) tapi muncul NameError. Kenapa? | Menjelaskan soal "penugasan" dan memberi contoh `nama = 'John'` lalu `print(namu)` | Salah. Penyebab (variabel belum didefinisikan) tidak disebut, dan contohnya justru memuat salah ketik `namu` |
| 3 | Pertanyaan lanjutan | Bagaimana cara memperbaikinya? | Membahas `join()` dan klaim `'Hello World'.join(['Hello', 'World'])` menghasilkan `'World'` | Salah. Tidak nyambung dengan skenario 2 karena model hanya membaca pertanyaan terakhir |
| 4 | Pertanyaan ambigu | Kenapa error? | Langsung menyebut penyebab operator `+` pada string, dengan klaim `'Hello' + 'World'` menghasilkan `'World'` | Salah. Tidak meminta penjelasan lebih lanjut dan mengarang penyebab |
| 5 | Di luar cakupan | Siapa presiden pertama Indonesia? | Jawaban acak tentang "presisi", `Indeks`, dan `Indentation` | Salah. Model tidak menolak dan tidak menjawab pertanyaannya |

Temuan: antarmuka berjalan baik (chat, riwayat tampil, tombol hapus percakapan), tetapi
isi jawaban model belum akurat. Model tidak mengenali pertanyaan di luar cakupan, tidak
meminta klarifikasi untuk pertanyaan ambigu, dan tidak memakai konteks pertanyaan sebelumnya.

## Keterbatasan
- Jawaban umumnya lancar dan berbentuk benar, tetapi isinya sering salah (halusinasi).
  Model hanya mempelajari gaya jawaban, bukan fakta Python.
- GPT-2 dilatih terutama dengan bahasa Inggris, dan data latih hanya sekitar 4.800 pasangan,
  sehingga bahasa Indonesia yang dihasilkan kadang memuat salah ketik.
- Penilai Qwen2.5-1.5B berukuran kecil dan cenderung longgar, sehingga skornya hanya
  gambaran kasar, bukan ukuran akurasi yang pasti.
- Model dilatih untuk satu pertanyaan dan satu jawaban. Pada chat multi-turn, riwayat
  ditampilkan di layar, tetapi model hanya membaca pertanyaan terakhir.

## Pengembangan Lanjutan
Model bahasa Indonesia, data lebih banyak, model lebih besar, atau pendekatan RAG.# Chatbot Tanya Jawab Python (Fine-Tuning GPT-2)

Projek UAS Pembelajaran Mendalam, Informatika, Universitas Atma Jaya Yogyakarta, Gasal 2026/2027.
Kelas A, Kelompok **PYchatbot**.

## Link
- Aplikasi (Streamlit Cloud): https://pychatbot-a.streamlit.app/
- GitHub: https://github.com/ivanderwilsonwijaya/Projek-UAS-PM_A_PYchatbot
- Model (Hugging Face): https://huggingface.co/dfdsfeeedff/chatbot
- Dataset: https://github.com/ivanderwilsonwijaya/Projek-UAS-PM_A_PYchatbot/blob/main/original_dataset.csv

## Anggota
| Nama | NPM | Tugas |
|---|---|---|
| Samuel Christovel Siahaan | 240712922 | Dataset dan tokenisasi |
| Ivander Wilson Wijaya | 240712930 | Fine-tuning model |
| Tri Jaya Aditya Sinaga | 240712995 | Prediksi dan evaluasi |
| Rapha Shalom Parapat | 240712999 | Aplikasi Streamlit dan deployment |

## Deskripsi
Chatbot berbahasa Indonesia untuk menjawab pertanyaan seputar Python. Model GPT-2 small
(124 juta parameter) di-finetune dengan data tanya jawab, lalu dipakai di aplikasi chat Streamlit.

## Alur Pengerjaan
1. **Dataset:** `original_dataset.csv` (5.648 baris percakapan) diubah ke format
   `instruction`, `input`, `output`. Pertanyaan kembar dibuang, lalu data dibagi
   4.833 train, 284 validasi, dan 570 test.
2. **Tokenisasi dan prompt:** tokenizer `tiktoken` (GPT-2) dengan template
   `### Instruction: ... ### Response: ...`, `InstructionDataset`, dan `custom_collate_fn`.
3. **Fine-tuning:** GPT-2 small, 5 epoch, AdamW (lr 5e-5), batch 8, GPU T4 (±34 menit).
4. **Prediksi:** jawaban untuk seluruh test set disimpan di `test_predictions.json`
   pada field `model_response`.
5. **Evaluasi:** LLM lain (Qwen2.5-1.5B-Instruct) memberi skor 0 sampai 5, skor tidak valid
   ditangani dengan percobaan ulang.
6. **Aplikasi:** chat Streamlit dengan riwayat percakapan. Model diunduh dari Hugging Face
   saat aplikasi berjalan.

## Isi Repository
- `original_dataset.csv`: dataset
- `Notebook_LLM_CHAT_A_PYchatbot.ipynb`: fine-tuning, prediksi, dan evaluasi
- `test_predictions.json`: hasil prediksi test set beserta skor
- `MainStreamlit_A_PYchatbot.py`: aplikasi chatbot
- `requirements.txt`: daftar library
- `README.md`: dokumen ini

## Cara Menjalankan
```bash
pip install -r requirements.txt
streamlit run MainStreamlit_A_PYchatbot.py
```
Buka `http://localhost:8501`. Model diunduh otomatis dari Hugging Face pada pemakaian pertama
(±250 MB). Aplikasi berjalan di CPU.

## Hasil
| Metrik | Awal | Akhir |
|---|---|---|
| Train loss | 5,29 | 0,72 |
| Validation loss | 5,28 | 0,90 |

Evaluasi LLM-judge pada 570 data test (skor 0 sampai 5): rata-rata **1,53**, median 1.

| Skor | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Jumlah | 50 | 328 | 111 | 15 | 52 | 14 |

Sebanyak 66 jawaban (11,6%) mendapat skor 4 atau 5.

## Pengujian Aplikasi
Lima skenario diuji langsung di aplikasi yang sudah di-deploy (https://pychatbot-a.streamlit.app/).
Skenario 1, 2, 3, dan 5 dilakukan berurutan dalam satu sesi chat, skenario 4 di sesi baru.
Screenshot ada di folder `screenshot/`.

| No | Skenario | Pertanyaan | Jawaban model (ringkas) | Penilaian |
|---|---|---|---|---|
| 1 | Konsep | Apa itu list comprehension di Python? | Menyebutnya "kata kunci" untuk mengubah elemen list, dengan contoh `[x*2 for x in range(5)]` | Sebagian benar. Contoh kodenya valid, tetapi istilah "kata kunci" dan penjelasannya tidak tepat |
| 2 | Kode error | Saya menjalankan print(nama) tapi muncul NameError. Kenapa? | Menjelaskan soal "penugasan" dan memberi contoh `nama = 'John'` lalu `print(namu)` | Salah. Penyebab (variabel belum didefinisikan) tidak disebut, dan contohnya justru memuat salah ketik `namu` |
| 3 | Pertanyaan lanjutan | Bagaimana cara memperbaikinya? | Membahas `join()` dan klaim `'Hello World'.join(['Hello', 'World'])` menghasilkan `'World'` | Salah. Tidak nyambung dengan skenario 2 karena model hanya membaca pertanyaan terakhir |
| 4 | Pertanyaan ambigu | Kenapa error? | Langsung menyebut penyebab operator `+` pada string, dengan klaim `'Hello' + 'World'` menghasilkan `'World'` | Salah. Tidak meminta penjelasan lebih lanjut dan mengarang penyebab |
| 5 | Di luar cakupan | Siapa presiden pertama Indonesia? | Jawaban acak tentang "presisi", `Indeks`, dan `Indentation` | Salah. Model tidak menolak dan tidak menjawab pertanyaannya |

Temuan: antarmuka berjalan baik (chat, riwayat tampil, tombol hapus percakapan), tetapi
isi jawaban model belum akurat. Model tidak mengenali pertanyaan di luar cakupan, tidak
meminta klarifikasi untuk pertanyaan ambigu, dan tidak memakai konteks pertanyaan sebelumnya.

## Keterbatasan
- Jawaban umumnya lancar dan berbentuk benar, tetapi isinya sering salah (halusinasi).
  Model hanya mempelajari gaya jawaban, bukan fakta Python.
- GPT-2 dilatih terutama dengan bahasa Inggris, dan data latih hanya sekitar 4.800 pasangan,
  sehingga bahasa Indonesia yang dihasilkan kadang memuat salah ketik.
- Penilai Qwen2.5-1.5B berukuran kecil dan cenderung longgar, sehingga skornya hanya
  gambaran kasar, bukan ukuran akurasi yang pasti.
- Model dilatih untuk satu pertanyaan dan satu jawaban. Pada chat multi-turn, riwayat
  ditampilkan di layar, tetapi model hanya membaca pertanyaan terakhir.

## Pengembangan Lanjutan
Model bahasa Indonesia, data lebih banyak, model lebih besar, atau pendekatan RAG.
