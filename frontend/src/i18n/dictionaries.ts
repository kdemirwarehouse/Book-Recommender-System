import type { Locale } from "./config";

const tr = {
  title: "Shelfmate: sıradaki kitabını bul",
  description: "Sevdiğin kitapları rafa koy, benzer okurların sevdiği kitapları gör.",
  headline: "Sevdiğin kitapları rafa koy, sıradakini bulalım.",
  intro: "Öneriler, aynı kitapları okumuş gerçek okurların tercihlerinden gelir.",
  searchLabel: "Kitap veya yazar ara",
  searchPlaceholder: "Örneğin 1984 veya Tolkien",
  noResults: "Eşleşen kitap yok. Kitapların çoğu İngilizce adıyla kayıtlı.",
  searchFailed: "Arama yapılamadı. Birazdan yeniden dene.",
  shelf: "Rafın",
  emptyShelf: "Rafın boş. Yukarıdan ara veya aşağıdan bir kitap ekle.",
  shelfFull: "Rafın doldu. Yeni kitap için birini çıkar.",
  clear: "Rafı boşalt",
  copy: "Raf bağlantısını kopyala",
  copied: "Bağlantı kopyalandı",
  popular: "En çok okunanlardan başla",
  recommendations: "Sıradaki kitapların",
  noRecommendations: "Bu raf için öneri bulunamadı. Bir kitap daha ekle.",
  loading: "Yükleniyor",
  failed: "Kitaplar yüklenemedi.",
  retry: "Yeniden dene",
  add: "Rafa ekle",
  remove: "Raftan çıkar",
  because: "Rafındaki kitap:",
  readers: "okur",
  similar: "Bunu okuyanlar bunları da sevdi",
  back: "Rafa dön",
  startShelf: "Bu kitapla raf başlat",
  notFound: "Bu kitap katalogda yok.",
  dataNote: "Veri: Book-Crossing (2004). Daha yeni kitaplar katalogda yer almaz.",
  source: "Kaynak kod",
  language: "English",
};

export type Dictionary = typeof tr;

const en: Dictionary = {
  title: "Shelfmate: find your next book",
  description: "Put books you love on a shelf and see what similar readers enjoyed.",
  headline: "Shelve the books you love. We'll find the next one.",
  intro: "Suggestions come from real readers who read the same books.",
  searchLabel: "Search for a book or author",
  searchPlaceholder: "Try 1984 or Tolkien",
  noResults: "No matching book.",
  searchFailed: "Search failed. Try again in a moment.",
  shelf: "Your shelf",
  emptyShelf: "Your shelf is empty. Search above or add a book below.",
  shelfFull: "Your shelf is full. Remove a book to add another.",
  clear: "Clear shelf",
  copy: "Copy shelf link",
  copied: "Link copied",
  popular: "Start with a widely read book",
  recommendations: "Your next books",
  noRecommendations: "No suggestions for this shelf. Add one more book.",
  loading: "Loading",
  failed: "Books could not be loaded.",
  retry: "Try again",
  add: "Add to shelf",
  remove: "Remove from shelf",
  because: "From your shelf:",
  readers: "readers",
  similar: "Readers of this book also enjoyed",
  back: "Back to the shelf",
  startShelf: "Start a shelf with this book",
  notFound: "This book is not in the catalog.",
  dataNote: "Data: Book-Crossing (2004). Newer books are not in the catalog.",
  source: "Source code",
  language: "Türkçe",
};

const dictionaries: Record<Locale, Dictionary> = { tr, en };

export function getDictionary(locale: Locale): Dictionary {
  return dictionaries[locale];
}
