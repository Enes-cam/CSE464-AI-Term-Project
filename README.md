# Blockade — Python terminal sürümü

JavaScript sürümünden bağımsız, yalnızca standart Python kütüphanesiyle hazırlanmış terminal uygulaması. Ek paket kurulumu gerekmez.

Başlangıç akışı proje PDF'sine birebir uyar:

1. Maksimum hamle sayısı alınır.
2. Kapalı kare sayısı ve koordinatları alınır.
3. Dört O ve dört X taşının koordinatları alınır.
4. Player veya Computer başlangıcı seçilir.
5. Bilgisayarın O veya X kullanacağı seçilir.

## Çalıştırma

Klasöre girin:

```bash
cd python_version
```

Oyunu çalıştırmak için:

```bash
python3 cli.py
```

Testler:

```bash
python3 -m unittest discover -s tests -v
```

Minimax ve alpha-beta karşılaştırması:

```bash
python3 benchmark.py 4
```

## Dosyalar

- `game_engine.py`: tahta, legal moves, capture, successor ve terminal test
- `ai.py`: evaluation, minimax, alpha-beta, iterative deepening ve iptal kontrolü
- `cli.py`: terminal arayüzü
- `benchmark.py`: minimax/alpha-beta karşılaştırması
- `tests/`: oyun motoru ve AI testleri
