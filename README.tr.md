# Shelfmate

**[Siteyi aç](https://shelfmate-beta.vercel.app)** | [English](README.md)

Sevdiğin kitapları rafa koy, benzer zevke sahip okurlardan öğrenilen önerileri gör.
Site Türkçe ve İngilizce çalışır, her rafın paylaşılabilir bir bağlantısı vardır.

![Beş kitaplık bir raf ve önerileri](docs/img/shelf.png)

## Çalıştırma

Docker ile:

```bash
git clone https://github.com/kdemirwarehouse/Book-Recommender-System.git
cd Book-Recommender-System
docker compose up --build
```

<http://localhost:3000> adresini aç. İlk kurulumda model de eğitilir, bu yaklaşık bir dakika sürer.

## Öneriler ne kadar iyi?

Modeller, eğitimde hiç görülmemiş 1.412 okurla karşılaştırıldı. Her okurun kitaplarının bir kısmı
gizlendi ve ilk on önerinin bunları ne kadar bulduğu ölçüldü.

| Model | Recall@10 | NDCG@10 |
| --- | --- | --- |
| **EASE (kullanılan)** | **0,132** | **0,111** |
| En popüler kitaplar | 0,031 | 0,024 |
| Projenin ilk modeli (Öklid KNN) | 0,014 | 0,009 |

Teknik ayrıntılar, geliştirme ve yayına alma adımları, sınırlar ve kaynaklar [İngilizce README](README.md)
dosyasındadır.
