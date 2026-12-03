# RAG baseline (13c, 5-band)

Avtomatik: `python -m ai_service baseline`. Model: `groq-gpt-oss` (ikkala rejim bir xil), RAG — bilim manbalaridan (darslik, spetsifikatsiya) 4 ta parcha, gibrid qidiruv. Namuna — 63 ta kalitli, bitta javobli, nuqson belgisiz fan savoli (yarmi attestatsiyadan); hisobga ikkala rejimda javob olingani kiradi (63/80). Kalit — manbadagi kalit (ba'zan o'zi xato bo'lishi mumkin).

| | Manbasiz | RAG bilan |
|---|---|---|
| Hammasi | 77.8% (49/63) | 76.2% (48/63) |
| Attestatsiya savollari | 76.7% | 70.0% |

RAG to'g'rilagan: 1, buzgan: 2.

| Bo'lim | Savol | Manbasiz | RAG |
|---|---|---|---|
| 1 | 10 | 40.0% | 40.0% |
| 2 | 6 | 66.7% | 66.7% |
| 3 | 2 | 50.0% | 50.0% |
| 4 | 4 | 75.0% | 50.0% |
| 5 | 13 | 92.3% | 100.0% |
| 6 | 7 | 85.7% | 85.7% |
| 7 | 2 | 50.0% | 50.0% |
| 8 | 2 | 100.0% | 100.0% |
| 9 | 5 | 100.0% | 100.0% |
| 10 | 8 | 100.0% | 87.5% |
| 12 | 4 | 75.0% | 75.0% |

Eng ko'p qaytgan manbalar: 9-informatika 2020 (17); informatika- 7 sinf 2021 (16); Informatika 7-синф 1-qism (15); Informatika-8_1_qism (11); Informatika 7-sinf 2017 (10)
