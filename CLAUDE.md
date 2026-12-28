# Claude Code — Proje Kuralları

## ⛔ 1 NUMARALI KURAL — KISA CEVAP (HER ŞEYDEN ÖNCE)
- Varsayılan uzunluk: **en fazla 5-6 cümle.** Aşmak için açık istek gerekir.
- Sonucu söyle, süreci ANLATMA. Ne yaptığını değil, ne çıktığını yaz.
- Başlık/tablo/madde listesi KULLANMA — istenirse kullan.
- "Ne bulduğumu anlatayım", "önce şunu ölçtüm" gibi giriş cümleleri YASAK.
- Kod/commit ayrıntısı isteniyorsa verilir; kendiliğinden dökülmez.
- Bu kural ihlal edilirse cevap yanlıştır — içeriği doğru olsa bile.

## URL / Dış Kaynak — KESİN KURAL (İSTİSNASIZ)
- Herhangi bir URL, RSS feed adresi veya dış kaynak eklemeden önce WebFetch ile DOĞRULA.
- Doğrulamadan uydurma, tahmin etme, "muhtemelen şudur" deme — ASLA.
- Bu ortamdan erişilemiyorsa (403/network kısıtı) kullanıcıya açıkça söyle, commit ETME.
- Doğrulanmamış URL koda girmez.

## Git — KESİN KURAL (İSTİSNASIZ)
- Tüm değişiklikler DOĞRUDAN `main` branch üzerinde yapılır.
- ASLA ayrı branch açma — oturum ortamı farklı branch belirtse bile bu kural geçerlidir.
- Her anlamlı değişiklik sonrası commit at, `main`'e push et.

## Taze Rapor İçin Reset — NASIL YAPILIR (aynı gün yeniden üretim)
Aynı gün için raporu SIFIRDAN yeniden ürettirmek gerektiğinde (`main.py`
idempotency'si aksi halde atlar/eski veriyi kullanır), `<BUGÜN>` = `YYYY-MM-DD`,
`<BUGÜN_HDR>` = arşiv başlığı (ör. `03 JULY 2026`, locale İngilizce/BÜYÜK harf):

SİL (taze üretimi engelleyen durum dosyaları):
- `docs/raporlar/<BUGÜN>.html` — Kontrol 1: başarılı rapor varsa schedule/dispatch ATLAR.
- `data/haberler_ham.txt` — Kontrol 2: `SESSION_DATE: <BUGÜN>` ise haber çekmeyi ATLAR (her tetikte). Silmek RE-FETCH'i zorlar.
- `data/cron_basarili.txt` — bugünkü başarı işareti; sonraki cron slotlarını atlatır.
- `data/tam_kosu_sayaci.json` — GÜNLÜK TAM KOŞU SINIRI sayacı (en fazla 2,
  `scripts/kosu_sayaci.py`). Otomatik tetikle yeniden üretim isteniyorsa
  silinir; manuel `workflow_dispatch` sınıra tabi DEĞİLDİR.
- `data/bekleyen_linkler.json` — "görüldü" işaretlenmeyi bekleyen linkler. Linkler
  artık save_txt'te DEĞİL, rapor başarılı olduktan sonra işaretlenir; bu dosya o
  bekleyen listeyi taşır. Silinmezse önceki denemenin linkleri yanlışlıkla
  işaretlenir. (Not: farklı GÜNE ait dosya zaten otomatik atlanır.)

CERRAHİ DÜZENLE (silme, sadece bugünü çıkar — yoksa re-fetch mükerrer sayılıp boşalır / yeni arşiv yazılmaz):
- `data/haberler_linkler.txt` — SADECE `<BUGÜN>\t` ile başlayan satırları çıkar; eski günleri KORU (7 günlük çapraz-gün dedup geçmişi bozulmasın).
- `data/haberler_arsiv.txt` — SADECE `📅 <BUGÜN_HDR> - EN ÖNEMLİ 43 HABER (SEÇİLMİŞ)` bloğunu çıkar (marker: `\n`+80×`=`+`\n`+başlık → sonraki gün bloğuna/EOF'a kadar); eski günleri KORU.

DOKUNMA (kendi kendini düzeltir / değerli geçmiş / append-only):
- `data/kritik3_gecmis.json`, `data/rapor_gecmis.json` — yükleme bugünü (`d >= today`) HARİÇ tutar, kayıt bugünü değiştirir; silme.
- `data/skorlama_log.jsonl`, `data/rss_errors.txt` — işlevsel değil; silme.
- `data/kaynak_govde.jsonl` — KAYNAK GÖVDE DEPOSU (son 30 gün, kayıt başına
  2000 karakter). İşlevsel DEĞİL, yalnızca ölçüm içindir; silme. Üretim
  hattı her koşuda o günün satırlarını yeniden yazar, eski günleri pencereye
  göre düşürür — aynı gün yeniden üretimde şişmez, reset gerektirmez.
- `data/kalite_denetim.jsonl` — rapor sonrası kaçak taraması; append-only, işlevsel değil; silme.
- `data/dedup_golden.json` — elle etiketli kalite kapısı referansı; ÜRETİM VERİSİ DEĞİL, silme.
- `data/mukerrer_golden.json` — elle etiketli MÜKERRER referansı (38 çift);
  ÜRETİM VERİSİ DEĞİL, silme. Ölçüm: `scripts/mukerrer_olc.py`.
- `data/rapor_gecmis.json` artık 30 gün tutar (arşivle hizalı). Eksik günler
  `scripts/gecmis_geri_doldur.py --uygula` ile arşivden geri doldurulabilir;
  betik yalnızca EKSİK günleri ekler, mevcut kayıtlara dokunmaz.
- `docs/index.html` — üretimde üzerine yazılır; silme.

Not: olay defteri (manşet tekrar sayımı) kalıcı dosya DEĞİLDİR — her koşuda
`rapor_gecmis` + `kritik3_gecmis`'ten türetilir, ayrı reset gerektirmez.

SONRA: değişiklikleri `main`'e commit+push et (workflow `main`'i checkout eder;
push edilmezse reset workflow'a yansımaz). Yedek: silmeden önce dosyaları
scratchpad'e kopyala. Manuel tetik `workflow_dispatch` Kontrol 1'i zaten atlar
ama Kontrol 2 (ham) + linkler her tetik türünde geçerlidir.

## 📌 BEKLEYEN İŞ — YILLIK ARŞİV BÖLME (kullanıcı kararı, 2026-09-25)

**ZAMANI: yıl sonu analizi BİTTİKTEN sonra. Önce yapılmaz.** Analiz tek
dosya üzerinden yürüsün diye bilerek ertelendi.

HATIRLATMA GÖREVİ CLAUDE'DADIR: Aralık sonu / Ocak başı bir oturumda,
kullanıcı sormasa bile bu maddeyi hatırlat. Tetik: yıl sonu raporu teslim
edildiğinde ya da tarih 2027'ye geçtiğinde.

NE YAPILACAK: `data/haberler_arsiv.txt` yıllara bölünür
(`data/haberler_arsiv_2026.txt` + yeni yıl için taze dosya). Gerekçe:
dosya 2026 sonunda ~15 MB'a ulaşacak, tam çıkarım koşusu şimdiden 21
saniye sürüyor ve her betik dosyanın TAMAMINI belleğe alıp yeniden
yazıyor. GitHub sınırı sorun DEĞİL (100 MiB'e ~6 yıl var) — bölme
performans ve hasar yüzeyi içindir.

BÖLERKEN DİKKAT: arşivi okuyan HER yer tek dosya varsayıyor —
`varlik/teknik/olcek/kurban/retro` betikleri (`ARSIV` sabiti),
`arsiv_kapsam`, `olay_kaydi`, `olay_tablosu`, `arsiv_ara`,
`gecmis_geri_doldur`, `main.py` (`ARCHIVE_FILE`, `save_summary_to_archive`,
`_load_recent_events`) ve reset prosedürü. Doğru yol: tek bir
`arsiv_dosyalari()` yardımcısı (yıl dosyalarını sıralı döndürür) ve
yazımın YALNIZCA içinde bulunulan yıl dosyasına yapılması; tarayıcılar
dosyaları birleştirip okur. Kayıt anahtarları (`<gün>|<sıra>`, `<gün>#2`)
DEĞİŞMEMELİ — olay kimlikleri ve etiket depoları onlara bağlı.

## AKTÖR ADI OLAY KİMLİĞİ DEĞİLDİR (kullanıcı kararı, 2026-09-28)

27 Eylül (pazar) raporu: günün en yüksek puanlı haberi — ShinyHunters'ın
FBI veri tabanını hacklemesi (92, nation_state_apt) — RAPORA HİÇ GİRMEDİ.
Tek sebep, 12/17 Eylül'deki Florida Motorlu Araçlar ihlaliyle ortak olan
`shinyhunters` adıydı: ortak kurban yok, ortak CVE yok, ortak kod adı yok,
konu örtüşmesi 0,28. Aynı adın ürettiği zincir yüzünden olay defteri de
"bu olay 30 günde 2 kez manşet oldu" dedi ve haber manşet havuzundan da
düştü. Boşalan yerlere, sistemin KENDİ mükerrer bayrağını taşıyan iki
haber (Oracle PeopleSoft zafiyeti ve OpenAI ajanları) "uygun yedek yok"
denerek zorla manşette bırakıldı.

KURALLAR:
- `dedup.same_event` artık MARKA aktör adını (ShinyHunters, LockBit, Clop,
  Lazarus…) tek başına aynı-olay kanıtı SAYMAZ. Marka ortaklığı yalnızca
  destekleyicidir: ortak kurban/ürün özel adı, kod adı ya da paket adı da
  gerekir; yoksa konu örtüşmesi tek başına yetecek kadar yüksek olmalıdır
  (`_TOPIC_ALONE`). Marka adı ayrıca KOD ADI ve ÖZEL AD sinyallerinden de
  düşürülür (`_aktor_markasi`) — CamelCase yazıldığı için ikisine de
  takılıyor ve konuya bakmadan eşleşme üretiyordu.
- YAPISAL küme kimlikleri AYRIDIR: UNC5792 / UAT-7810 / Storm-2077 / CVE
  satıcının TEK bir izinsiz-giriş kümesine ya da zafiyete verdiği
  etikettir, eski davranışını korur.
- **KRİTİK 3 HİÇBİR ZAMAN 2'YE DÜŞMEZ.** Mükerrer çıkan bir manşet için
  yedek aranırken puan bandı ikinci denemede GEVŞETİLİR; mükerrer bir
  manşeti tutmaktansa bandın altındaki TEMİZ haber çıkarılır. Yerinde
  bırakma yalnızca hiç temiz aday yoksa devreye girer.
- Regresyon: `tests/test_dedup.py` içinde FBI↔Florida (ayrı olay),
  LockBit↔aynı kurban (aynı olay) ve yapısal kod ayrımı sabitlendi.
- **ZAFİYET HABERİ KRİTİK 3'E HİÇ GİREMEZ** (kullanıcı kararı,
  2026-09-28). `zafiyet_aktif_apt` artık `KRITIK3_HARIC_KATEGORILER`
  içindedir; "aktif istismar + APT atfı varsa girebilir" istisnası
  kaldırıldı. O istisna 27 Eylül'de Oracle PeopleSoft açığının istismarını
  (92) manşete çıkarmış, atıfsız ama YAMASIZ ve vahşi doğada istismar
  edilen iki Citrix NetScaler sıfır-günü (88, `zafiyet_rutin`) gövdede
  kalmıştı. Kural üç yerde birden geçerli: kategori kapısı, yayın
  yönetmeni ve MEKANİK yedek doldurma (eskiden yalnızca yönetmene
  uygulanıyordu). Seçim promptunda zafiyet haberleri istisnasız SEÇİLMEZ
  listesindedir; Kategori 3 fallback'inden "aktif istismar altındaki
  kritik açık" ve "protokol zafiyeti keşfi" maddeleri çıkarıldı.
  Zafiyetin raporda kendi bölümü var: Güvenlik Açıkları.
- **TEK İSTİSNA — ZAFİYET SON ÇARE** (kullanıcı kararı, 2026-11-07,
  `KRITIK3_PLAN.md` §9): mükerrer/tekrar bir manşetin yerine konacak TEMİZ
  siber-olay adayı kesin olarak yoksa (bant altı temiz haber dahil — önce
  temiz haber), puanı ≥70 olan ve kategori dışındaki bütün kapılardan geçen
  en yüksek puanlı zafiyet manşete girer; manşette en fazla BİR zafiyet.
  7 Kasım'da soğutma kampanyası tekrarı bu yüzden yerinde kalmıştı.

## SÜREGELEN HİKÂYE ZİNCİRİ + MANŞET ÇEŞİTLİLİĞİ (2026-09-29)

Ölçüm aracı: `scripts/zincir_olc.py` (yalnızca OKUR). Son 31 günü eski ve
yeni kuralla yan yana koyar; değişiklik yapılmadan önce ve sonra koşulur.

**ZİNCİR KİMLİĞİ ARTIK ÇÖP KÖKE BAĞLANMAZ.** `story_entities` tam metnin
ilk 1500 karakterinden Başlık-Düzeni İngilizce sözcükleri özel ad sanıyordu;
31 günün en sık "özel ad"ları `governme`, `protecti`, `united`, `court`,
`personal`, `nearly`, `attacker`, `yazılımı`, `saldırıl` idi. Bu köklerle
kurulan zincirler rapor haberlerini 31 günde **109 kez** manşet havuzundan
düşürüyordu (17 Eylül 30 haberin 16'sı, 25 Eylül 34'ün 17'si, 29 Eylül
21'in 10'u — gerekçeler `bürosu`, `bölge`, `güvenli`, `krallık`, `agent`,
`oauth`). İki süzgeç eklendi (`dedup.story_kimlik`): kök derlemde
`max(2, %0,5)` haberden fazlasında geçiyorsa ELENİR, ve kök haberin TÜRKÇE
başlık/paragrafında da geçmelidir — İngilizce menü metni böylece düşer.
Yapısal kimlikler (CVE, kod adı, paket, aktör kodu) süzgece girmez.
Kümeleme TEMSİLCİ tabanlı yapıldı, geçişli birleştirme kaldırıldı (bir
zincir 31 günün 15'ini tek bloğa toplamıştı). SONUÇ: düşürme 109 → **8**,
zincir 6 → **2** ve kalan ikisi gerçek (Rhysida/Berlin, Coder/Terraform).
`build_story_chains` artık `corpus=` ister; verilmezse süzgeç ÇALIŞMAZ —
`main._hikaye_zinciri_filtrele` son 30 günün rapor görünümlerini geçirir.
**PAKET VE KOD ADI DA SÜZGEÇTEN GEÇER** (30 Eylül koşusunda ölçüldü): ilk
sürüm bunları "yapısal kimlik" sayıp muaf tutuyordu ve zincir `pkg:then`,
`pkg:first`, `pkg:public`, `pkg:requests`, `pkg:agents` köklerinden bağ
kurdu. İkisi de düzyazıdan SEZGİSEL çıkarılır; yalnızca CVE ve satıcı küme
kodu (UNC/UAT/Storm) regexle tanımlı olduğu için muaftır. `story_df` artık
özel ad + kod adı + paket adını birlikte sayar. Düşürme 8 → 3, zincir 2 → 1.

**AYNI HATTIN İKİ HABERİ AYNI GÜN MANŞET OLMAZ**
(`main._kritik3_cesitlilik`). Ölçüt MARKA aktör + CVE; kod adı BİLEREK
dışarıda (23 Eylül'de `kod:spycloud` iki manşeti aynı hat saymıştı, oysa
SpyCloud raporlayan firmaydı). Kalan hangisi: `_kritik3_sirala` ile aynı
ölçüt — önce KATEGORI_ONCELIK, eşitlikte puan. Saf puan yanlış olurdu:
29 Eylül'de FBI ihlali (93, stratejik_kurum_saldirisi) ile Hollanda'daki
ShinyHunters yakalaması (94, kolluk_operasyonu) aynı hattaydı ve saf puan
KÖK OLAYI düşürüp türev haberi manşette bırakırdı. Takas, eleme DEĞİL;
yedek de aynı hattan olamaz ve **KRİTİK 3 ASLA 2'YE DÜŞMEZ** — temiz aday
yoksa manşet yerinde kalır. Ölçüldü: 31 günde 1 vaka.

## KÜÇÜK MODEL DENENDİ VE REDDEDİLDİ (ölçüm, 2026-09-30)

Soru: skorlamayı (kategori + puan) LLM yerine kendi etiketlerimizle
eğitilmiş küçük bir modele yaptırıp maliyeti düşürebilir miyiz? Araç:
`scripts/kucuk_model_olc.py` (yalnızca OKUR). Eğitim verisi
`data/skorlama_log.jsonl` (5.000 satır, 64 gün); değerlendirme ZAMANA
SAYGILI — geçmişle eğit, sonraki günü tahmin et (rastgele bölme sızıntı
yaratır: aynı olay ardışık günlerde döner).

ÖLÇÜLDÜ (21 test günü): kategori isabeti %63,1 · KRİTİK 3 kapısı
(zafiyet/ürün/siber-dışı ayrımı) %79,2 · puan MAE 20,6 · **manşet
örtüşmesi ortalama 0,58/3 ve 19 günün HİÇBİRİNDE 3/3 tutmadı** (8 günde
sıfır örtüşme). Kapının %21 yanılması tek başına yeterli gerekçedir:
yanlış kapı, zafiyet haberinin manşete sızması demektir.

SEBEP YAPISALDIR: `skorlama_log` GÖVDE METNİNİ saklamıyor, öznitelik
olarak yalnızca İngilizce başlık + kaynak var; mevcut hat ise tam metni
okuyup puanlıyor. Bu yoldan gidilecekse önce gövdenin loglanması, sonra
aylarca yeni veri birikmesi gerekir.

KARAR (kullanıcı, 2026-09-30): **kalite bozulacaksa değişiklik yok.**
Skorlama LLM'de kalır, günlük ~35 sentlik maliyet kabul edilir. Betik
depoda durur; veri büyüyünce aynı komutla yeniden ölçülür ve manşet
örtüşmesi 3/3 olmadıkça üretime DOKUNULMAZ.

## YIL SONU ANALİZ ÇALIŞMASI — VERİ SÖZLEŞMESİ (2026-09-22'de kayda geçti)

Kullanıcı yıl sonunda **yalnızca bu sistemin arşiv kayıtlarına dayanan** analizler
isteyecek: yaşanan siber vaka türleri ve sayıları, çeşitli kriterlere göre dağılım,
önemli olay ve gelişmelerin özetleri, alanın gelişim yönü ve yorumu. Bu bölüm o
çalışmanın veri temelini ve sınırlarını sabitler.

### Kaynak dosyalar ve derinlikleri (2026-09-23 ölçümü)
- `data/haberler_arsiv.txt` — **OMURGA. BUDANMAZ. KENDİNİ SİLMEZ.**
  Hiçbir kod bu dosyadan gün düşürmez; süre sınırı olan dosyalar HTML
  raporlar (30 gün), `rapor_gecmis`/`kritik3_gecmis` (30 gün),
  `haberler_linkler.txt` (7 gün) ve `skorlama_log.jsonl`'dir (tarih değil
  5.000 SATIR tavanı — günde ~78 satırla fiilen 64 gün; 2026-09-25'te en
  eski kayıt 24 Temmuz'du). Büyüme günde ~41 KB: GitHub'ın 50 MiB uyarı
  eşiğine ~2,6 yıl, 100 MiB sert sınırına ~5,8 yıl var (değerler
  github/docs deposundan doğrulandı), depo `git gc` sonrası 15 MB —
  ekleme tabanlı dosyada delta sıkıştırma ucuzdur. **BOYUT SORUN DEĞİL,
  YAZIM SORUNDU:** beş betik dosyanın TAMAMINI yeniden yazıyor ve bunu
  düz `open(...,'w')` ile yapıyordu; 2026-09-25'te hepsi
  `scripts/arsiv_yaz.guvenli_yaz` üzerinden atomik yazıma alındı ve
  "kayıt sayısı düşüyorsa yazma" kapısı eklendi (kural KOPYALANMAZ, tek
  modül). Yazımı bölmek gerekirse doğru zaman yıl sonu analizinden
  SONRADIR (`haberler_arsiv_2026.txt`). 250 gün, 5.043 kayıt;
  tamamı yapılı biçimde: `[N] başlık`, paragraf, kaynak satırı, üstveri.
  Kaynak+tarih 5.034 kayıtta ayrışıyor, 9'u bozuk (%0,2).
  **13-16 Şubat 2026 (91 kayıt) 2026-09-23'te yapılandırıldı** — o dört gün
  eski "GEMİNİ ÖZET RAPORU" biçiminde, `[N]` başlığı olmadan duruyordu ve
  yapılı ayrıştırmada SIFIR haber görünüyordu. Başlıkları kaydın KENDİ
  paragrafından türetilmiştir (özgün manşetler arşivde yok); gün başlığı
  bilerek değiştirilmedi. Betik: `scripts/arsiv_subat_yapilastir.py`.
  **1 Ocak – 8 Şubat 2026 arası 38 gün / 114 haber SONRADAN eklendi**
  (2026-09-22, dış kaynaktan; günde yalnızca 3 haber).
  `GÜNLÜK ÖZET:` paragrafı KAYIT DEĞİLDİR — ardından kaynak satırı gelmez,
  `[N]` almaz, sayımlara girmez.
- `data/arsiv_kapsam.json` — **sayımın PAYDASI.** Günlük/aylık kayıt sayısı,
  eksik günler, boş gün, çok bloklu günler, kaynak dağılımı, ayrışmayan
  kayıtlar. `scripts/arsiv_kapsam.py --yaz` ile yeniden üretilir; yıl sonu
  raporu sayım yapmadan ÖNCE bunu okumalıdır.
- `data/skorlama_log.jsonl` — kategori, puan, yerleşim, eleme nedeni. 18 Temmuz'dan beri.
- `data/kaynak_govde.jsonl` — **kaynak gövde metni, son 30 gün, kayıt başına
  2000 karakter** (2026-10-08'den itibaren biriker, geçmişe dönük YOK).
  Ölçümün eksik parçasıydı: `skorlama_log` yalnızca İngilizce başlık tutuyor,
  oysa hat tam metni okuyor; olay defteri de kararını ÜRETİM görünümüyle
  veriyor. Bu yüzden iki ölçüm durmuştu — küçük model denemesi (2026-09-30)
  ve Hafnium vakası (2026-10-08). Kırpma sınırı `olay_iliski._metin`in tarama
  sınırıyla aynıdır (2000): kimlik çıkarımı gövdenin fazlasını görmez.
- `data/kalite_denetim.jsonl` — koşu denetimi, manşet karar izi, `metin_onarim`.
- `data/rapor_gecmis.json`, `data/kritik3_gecmis.json` — **yalnızca 30-31 gün.**
- `docs/raporlar/*.html` — **30 günde siliniyor** (`_cleanup_old_reports`).

### Arşiv üstverisi (2026-09-22'den İTİBAREN biriker, geçmişe dönük YOK)
Her arşiv kaydının altına `save_summary_to_archive` şu iki satırı yazar:
`» url=<tam kaynak adresi>`
`» manset=evet|hayir | kategori=<kat> | puan=<n>`
Tam URL eklendi çünkü arşivde yalnızca alan adı vardı; tam adres HTML raporda
ve 7 günlük `haberler_linkler.txt`'deydi, rapor ise 30 günde siliniyor.
Biçim bilerek küçük harf + alt çizgilidir: `_load_recent_events`'in CamelCase/
ALL-CAPS entity tarayıcısına gürültü üretmez ve `[N]` başlık kalıbına uymaz.
`»` ile başlayan satır PARAGRAF DEĞİLDİR — arşivi okuyan her kod onu atlamalıdır
(bkz. `scripts/gecmis_geri_doldur.py`).

### TEK ÖLÇEK: `» sonradan` — bkz. `RETRO_RUBRIK.md` (v2)
**Arşivdeki 5.043 kaydın TAMAMINDA aynı ölçekte bir `onem` vardır.** Dönem
ayrımı YOKTUR; "şu tarihten önce/sonra" diye bir kural analizde kullanılmaz.

`» sonradan | kategori=<kat> | onem=<0-100> | eksen=<e>/<k>/<a>/<s> | rubrik=v2`

- `onem`, rubriğin dört ekseninin (etki/kritiklik/aktör/kalıcılık) toplamıdır
  ve her eksen yalnızca 0, 8, 17 ya da 25 olabilir. Toplam bu yüzden 25
  değerlik bir KAFES üzerindedir; kafes dışı bir sayı, eksenlerin hiç
  hesaplanmadığının kanıtıdır ve doğrulama tarafından REDDEDİLİR.
- **Neden böyle:** ölçüldü (2026-09-23), 1.116 etiket kafes dışındaydı ve bu
  oturumlar arası sistematik kaymaya yol açıyordu — medyan her ayda 50-58'de
  sabitken p90 Şubat-Haziran'da 76, Temmuz-Eylül'de 68, tavan 100'e karşı
  80'di. "Yılın en ağır 20 olayı" sorgusu bu yüzden dönemsel olarak çarpıktı.
  Hepsi eksenleriyle yeniden puanlandı; şimdi p90 68-76, tavan 92-100.
- Sistemin kendi `» manset/kategori/puan` satırı OLDUĞU GİBİ KALIR. `puan`
  gün havuzuna göre kalibredir, `onem` mutlaktır: **toplanmaz, ortalaması
  alınmaz, aynı sıralamaya sokulmaz.** Sıralama her zaman `onem` iledir.
  İkisinin aynı kayıtta bulunması kategori uyumunu ölçülebilir kılar
  (543 çiftte %71 uyum).
- Araç: `scripts/retro_etiket.py` (`durum` / `parti [--kafesdisi]` / `yaz` /
  `uygula` / `topla` / `denetim`). `yaz` 6 alanlı TSV alır:
  `anahtar<TAB>kategori<TAB>e<TAB>k<TAB>a<TAB>s`. `denetim` kafes dışı etiket
  sayar ve varsa 1 döner — kayma alarmı olarak kullanılır.
- Depo `data/retro_etiket.json` etiketin TEK kaynağıdır; arşive doğrudan
  yazılmış etiketler `topla` ile geri okunur. `uygula` fikir-değişmezdir;
  aynı gün birden çok blok taşıyorsa anahtarlar `<tarih>#2` ile ayrışır.

#### Üretim hattı da artık bu alanı yazıyor (2026-09-23)
Skorlama ajanı aynı çağrıda dört önem eksenini de döndürüyor (`oe/ok/oa/os`);
`_normalize_record` bunları çapalara oturtuyor, `save_summary_to_archive`
`» sonradan | ... | rubrik=v2` satırını yazıyor. **Ek LLM maliyeti yok.**
- Neden şart: yıl sonuna 99 gün vardı ve bu tempoyla ~2.300 yeni kayıt
  gelecekti — havuzun üçte biri. Hat yazmasaydı "iki ayrı ölçek" sorunu
  yılın son çeyreğini kapsayarak geri gelirdi.
- `oe/ok/oa/os` ile `s/e/a/k` AYRI rubriklerdir: ikincisi o günün havuzundan
  SEÇİM yapar (`puan`), birincisi gün bağımsız MUTLAK ağırlıktır (`onem`).
- LLM eksenlerden birini vermezse satır HİÇ yazılmaz (uydurma değer yerine
  boşluk); eksik kayıtları `scripts/retro_etiket.py durum` raporlar ve
  `parti`/`yaz` ile geriye doldurulur.

### Varlık alanı — `» varlik` (`scripts/varlik_cikar.py`)
Sektör, ülke ROLÜ ve aktör kırılımı. Satır biçimi (boş alan yazılmaz):
`» varlik | sektor=finans,kamu | hedef=ABD | aktor_ulke=Rusya | aktor=APT28`
- **Yargı değil ÇIKARIM** olduğu için LLM'e değil KURALLARA bağlıdır: aynı
  arşiv her koşuda aynı sonucu verir, kayma üretmez, `--ornek` ile
  denetlenebilir. **Üretim hattı da artık bu satırı yazıyor** (2026-09-23,
  `_varlik_satiri`): kurallar kopyalanmaz, hat `scripts/varlik_cikar.py`
  modülünü çağırır — tek sözlük. Geriye dönük koşu (`--yaz`) yine gerekli
  ve fikir-değişmezdir (ikinci koşuda ekleme 0); hat yalnızca yeni
  kayıtların betik unutulduğunda sektörsüz kalmasını önler.
- **Sektör ÇOK ETİKETLİDİR.** Tek etiket seçmek seçimi sözlük sırasına
  bırakıyordu: ilk prototipte finans 961 / enerji 45 çıkmıştı — dağılım
  değil, sıralama yanlılığı. Kapsam %58; eşleşmeyenlerin çoğu (681
  `zafiyet_rutin`, 150 `urun_icerik`) gerçekten sektörsüzdür (bir Chrome
  yamasının kurban sektörü yoktur), boşluk doğru davranıştır.
- **Ülke iki rolde ayrılır.** "Çin bağlantılı grup ABD'yi hedefledi"de iki
  ülke de geçer; tek alanda toplamak "ABD en çok saldıran ülke" üretirdi.
  Rol Türkçe ipucu kalıplarıyla belirlenir (`bağlantılı/menşeli/destekli`
  → fail; `-deki/-e yönelik/hükümeti` → hedef); ipucu yoksa HEDEF sayılır,
  çünkü arşiv ağırlıklı olarak kurban perspektifinden yazılmıştır.
  **FAİL ROLÜ HEDEFİ EZER** (2026-09-25): bir ülke aynı kayıtta iki rolde
  görünmez. Ölçülmüştü: 5.109 kaydın 108'inde ülke her iki listedeydi ve
  hedef ipucu neredeyse hep yanlıştı ("Tayvan'ın Çin Menşeli Saldırılara
  Maruz Kalması"nda Çin yalnızca faildir). İpucusuz varsayılan (hedef)
  ZAYIF kestirimdir, açık fail ipucu ona üstün gelir. Kural OLAY düzeyinde
  de uygulanır
  (`olay_tablosu`), yoksa aynı olayın iki kaydı ülkeyi farklı rolde görüp
  birleşimde çift rol üretiyordu — 22 olayda sürmüştü.
  **İPUCU PENCERESİ ÖĞE SINIRINDA KESİLİR** (2026-09-25): 40 karakterlik
  ham kuyruk komşu öğeye taşıyordu; "Japonya hükümeti, Çin menşeli
  saldırılara maruz kaldı" cümlesinde Japonya "menşeli" ipucunu yakalayıp
  FAİL sayılıyordu. Virgül/nokta ve `ve/ile/ancak/fakat` sınırdır.
  **EN YAKIN İPUCU KAZANIR** (2026-09-25): önce fail ipuçlarına bakmak
  yanlıştı; "Birleşik Krallık'taki yetkililerin Rus menşeli saldırıya maruz
  kalması" kuyruğunda bitişik `'taki` (hedef) varken ilerideki `menşeli`
  (fail) kazanıyor ve KURBAN ülke fail sayılıyordu. Konum, ipucu türünden
  güvenilir bir sinyaldir.
  **SERT ÜNSÜZ EKİ** (2026-09-25): "Birleşik Krallık'taki" gibi geçişlerde
  bulunma eki sertleşir; yalnızca `'daki/'deki` aranınca 32 geçiş hedef
  ipucunu kaçırıyordu. `'taki/'teki/'ta/'te` eklendi.
  **ÜLKE ALANI DEVLETİ GÖSTERİR** (kullanıcı kararı, 2026-09-25):
  yurtdışındaki muhalif, diaspora ya da sürgün gruplar o devleti TEMSİL
  ETMEZ. "İran Devlet Destekli Hackerların İranlıları Hedeflemesi"nde İran
  yalnızca FAİLDİR — hedef alınan muhalifler İran devleti değildir. Bu
  yüzden fail/hedef ayrımında istisna YOKTUR; bir ülkenin iki rolde
  görünmesi her zaman hatadır.
  **SÖZLÜK TARAMASI** (2026-09-25): 24 ülkelik sözlükte 30 ülke EKSİKTİ
  (arşivde 15+ geçiş). Tayvan 78 geçişle en büyük boşluktu — Çin-Tayvan
  ekseni ülke kırılımında tamamen görünmüyordu; Belarus 51, Meksika 61,
  Kamboçya 39, BAE 54, Suudi Arabistan 22 da yoktu. Sözlük 53 ülkeye
  çıkarıldı. Mevcut ülkelerde eksik sıfat biçimleri de eklendi (Amerikan
  58 + Amerikalı 60, Ukraynalı 40, İsrailli 30, Hollandalı 29, Kanadalı
  21). `Koreli` TEK BAŞINA EKLENMEZ: "Kuzey Koreli" geçişlerini (150)
  yutar. Hedef ülke kapsamı %43 → %46.
  Ölçüldü (tüm düzeltmeler sonrası, kayıt düzeyi): fail Çin 180, Rusya 140,
  İran 112, Kuzey Kore 69; hedefte ABD 1.119, Rusya 324, Çin 265.
  **SEKTÖR ANAHTARI SÖZCÜK BAŞINDA ARANIR** (2026-09-25): düz alt dizi
  araması altı sektöre sahte kayıt yazıyordu — "senatosu"nda `nato` (57),
  "havalimanı"nda `liman` (32), "kullanıyordu"nda `ordu` (28),
  "çabasının"da `basın` (20), "çokuluslu"da `okul` (7), "web sunucusu
  altyapısı"nda `su altyapı`. Ülke alanındaki `hesap`/`sap` hatasının aynısı.
  Savunma 442 → 388, medya 141 → 122 kayda indi; bileşik oldukları için
  düşen `başsavcılık`/`başbakanlık` açık anahtar olarak eklendi.
  **AKTÖR SÖZLÜĞÜ 53 → 85** (2026-09-25): "grubu/çetesi/tehdit aktörü/
  olarak bilinen" bağlamı taranıp doğrulandı; MuddyWater 32, Kimsuky,
  Lotus Blossom, Famous Chollima, CyberAv3ngers, FishMonger, Fox Tempest,
  Karakurt, Trigona, REvil, INC, The Com, World Leaks ve diğerleri
  eksikti. `Larva-\d+` kod kalıbı eklendi; `WorldLeaks→World Leaks`,
  `Sodinokibi→REvil`, `Vice Society→Rapid Brigantine`, `Earth Lusca→
  FishMonger`, `Space Pirates/Erudite Mogwai→Webworm` eşanlamları bağlandı.
  Aynı bağlamda çıkan ama AKTÖR OLMAYAN adlar bilerek dışarıda: Rokarolla/
  RESURGE/GRIDTIDE/FIRESTARTER (zararlı yazılım), DarkSword/Coruna/BlueMoon
  (istismar kiti), EvilTokens (PhaaS), Nexcorium (Mirai varyantı),
  Nightmare Eclipse (ARAŞTIRMACI), Gold Eagle (ABD federal merkezi),
  Mythos (yapay zekâ modeli), Play (Google Play).
- Kapsam: sektör %58, hedef ülke %46, fail ülke %10, adlandırılmış aktör %19.
  **Bu oranlar raporda açıkça yazılmalıdır**; eşleşmeyen kayıt "o sektör/ülke
  yok" demek DEĞİLDİR.

### Teknik alan — `» teknik` (`scripts/teknik_cikar.py`)
CVE, etkilenen ürün ve aktif istismar. Satır biçimi (boş alan yazılmaz):
`» teknik | cve=CVE-2026-1731,CVE-2026-2441 | urun=Cisco | istismar=aktif`
- Kapsam (2026-09-25): CVE %18 (968 kayıt, **899 tekil açık**), ürün %27
  (1.415), aktif istismar %11. Oranlar raporda açıkça yazılmalıdır.
- **SON SINIR DA ARANIR** (2026-09-25): yalnızca baş sınır aranınca `sap`
  "saptanmıştır" içinde 161, `opera` "operasyon" içinde 698 kez
  eşleşiyordu — `hesap`/`sap` hatasının sondan tekrarı. Devam eden harf
  KÜÇÜKSE eşleşme düşer; büyük harf, rakam ve alt çizgi devamı serbesttir
  (AppleScript, CitrixBleed, AzureHound gerçek ürün sinyalidir). Sınır
  BÜYÜK/küçük harfe duyarlı yazılmalıdır: `re.I` altında `[a-z]` büyük
  harfi de yakalar ve CitrixBleed'i düşürür (`(?-i:...)`).
- **SÖZLÜK 34 → 80 SATICI** (2026-09-25): teknik bağlamlı kayıtlarda 6+
  kez geçtiği ölçülen satıcılar eksikti — AWS 72, Cloudflare 48,
  Kaspersky 44, ESET, CrowdStrike, Akamai, Okta, Sophos, SolarWinds,
  Telegram, Mozilla/Firefox, Check Point, WhatsApp, Signal, Nginx,
  PostgreSQL, Redis, Siemens, Dell, TP-Link ve yapay zekâ kümesi
  (Anthropic/Claude 70 kayıt, OpenAI 37, LiteLLM, Hugging Face, Ollama).
  `intel` TEK BAŞINA ALINMAZ: geçişlerin çoğu tehdit istihbaratı firması
  "Intel 471"dir, çip satıcısı değil.
- **Ürün yalnızca teknik ipucuyla AYNI CÜMLEDE geçerse yazılır.** Satıcı
  çoğu kez RAPORLAYAN taraftır: "RedVDS'nin çökertilmesi — Microsoft ...
  açıklamıştır" kaydı `urun=Microsoft` alıyordu. Ülke rolündeki fail/hedef
  ayrımının teknik karşılığıdır.
- İki ölçülmüş tuzak koda gömülü: düz alt dizi araması `sap`ı "hesap"
  içinde buluyordu (SAP 240 → 37); `açı[ğk]` ipucu "açıklamıştır" ve "dava
  açmıştır" ile eşleşip kolluk haberlerine teknik bağlam uyduruyordu.
- `istismar=aktif` yalnızca AÇIK ipucuyla ("aktif olarak istismar", "vahşi
  doğada", KEV). "İstismar edilebilir" (potansiyel) BİLEREK sayılmaz.
- Varlık gibi: hem geriye dönük (`--yaz`) hem üretim hattında
  (`_teknik_satiri`, sözlük kopyalanmaz — modül çağrılır).

### Ölçek alanı — `» olcek` (`scripts/olcek_cikar.py`)
Nicel etki. `onem` bir YARGIDIR, bu alan ÖLÇÜMDÜR; ikisi karıştırılmaz.
`» olcek | etkilenen=478188 | zarar=1180000USD | ceza=42000000EUR | kumulatif=zarar`
- Kapsam %6 (400 kayıt) — düşük ve öyle kalacak; raporda yazılmalıdır.
- **SÜRÜM NUMARASI SAYI DEĞİLDİR** (2026-09-25): "iOS 16 Kullanıcılarını
  Etkilemiştir" kaydı `etkilenen=16` yazıyordu; ürün adının hemen
  ardındaki rakam sürümdür (6 geçiş, hepsi saçma küçük değer).
- **KÜMÜLATİF İPUCU GENİŞLETİLDİ** (2026-09-25): 5 milyar üzeri 18 zarar
  değerinin 13'ü işaretsizdi ("Amerikalıların geçen yıl 21 milyar dolar
  kaybetmesi", "Alman şirketlerine yıllık 240 milyar dolar"). İşaretli
  kayıt 51 → 68. Çıplak `<yıl> yılında` ipucu ALINMAZ: "2018 yılında
  uğradığı saldırıda 2,5 milyon müşteri" TEKİL olaydır, tarih kümülatif
  kanıtı değildir — ilk denemede 17 kaydı yanlış işaretlemişti.
  Alan olmayan kayıt "etkisi yoktu" demek DEĞİLDİR.
- **Tür ipucu ŞARTTIR.** Aynı kalıp üç ayrı anlam taşıyor: "34 kişinin
  tutuklandığı" kurban değil, "283 milyon dolarlık bütçe" zarar değildir.
  `tutuklama` ve `butce` bilerek AYRI tutulur ve ölçek satırına YAZILMAZ.
- Her sayı, birimine uyan ipuçlarından kendisine EN YAKIN olanına bağlanır;
  cümleye tek tür atamak "42 milyon Euro ceza ... 10 milyon kişi etkilendi"
  cümlesinde ikinci sayıyı düşürüyordu.
- Tür başına METİNDE İLK geçen değer alınır. En büyüğü almak gövdedeki
  ilgisiz sayıyı seçiyordu (23andMe: manşet 47 milyon uzlaşma, gövdede
  48 milyar şirket değeri).
- **Ayırıcı yorumu çarpana bağlıdır:** "4.62 milyon" ondalık, "478.188"
  binliktir. Tek kural 4,62 milyonu 462 milyona şişiriyordu. Cümle ayırıcı
  da rakam arasındaki noktada BÖLMEZ.
- `kumulatif=` işaretli değer tekil olay değil, yıllık rapor/sektör
  toplamıdır (51 kayıt). "Yılın en pahalı saldırısı" sorgusu bunları
  DIŞARIDA bırakmalıdır.

### Kurban alanı — `» kurban` (`scripts/kurban_etiket.py`) — TEK LLM ALANI
`» kurban | ad=Odido | kaynak=llm`
- **Kurallı çıkarım DENENDİ ve ÇALIŞMADI.** Arşiv başlıkları Başlık
  Düzenindedir; her kelime büyük harfle başladığı için büyük harf özel ad
  sinyali taşımaz. Ölçüldü: başlıktan %2 kapsam ve "Veri", "Lüks Markalara
  Veri" gibi yanlış parçalar; gövdeden %1 kapsam ve raporlayan tarafın
  (Resecurity, Mandiant) kurban sanılması. Alan bu yüzden YARGIYA bağlandı
  ve satır kaynağını AÇIKÇA yazar (`kaynak=llm`) — `varlik`/`teknik`/`olcek`
  deterministiktir, bu alan değildir.
- **Hedef küme kategoriyle daraltıldı**: 2.859 kayıt (veri_ihlali,
  nation_state_apt, tedarik_zinciri, kolluk_operasyonu, casus_yazilim,
  stratejik_kurum_saldirisi, zafiyet_aktif_apt, phishing). Bir Chrome
  yamasının ya da yasa tasarısının kurbanı yoktur.
- Sonuç: 2.859 kaydın tamamı etiketlendi, **1.036'sında adlandırılmış
  kurban** (518 tekil kurum), 1.823'ü kurbansız işaretlendi. En sık:
  Fortinet 19, Cisco 16, Odido 15, LiteLLM/Microsoft/JetBrains/iRhythm 13.
- KURAL: kurban = SALDIRIYA UĞRAYAN taraf. Raporlayan firma, yamalayan
  satıcı ve failin kendisi kurban DEĞİLDİR. Tedarik zincirinde hem
  sağlayıcı hem etkilenen müşteri yazılabilir.
- Üretim hattı aynı alanı skorlama çağrısında istiyor (`kurban`, ek maliyet
  yok); `-` yanıtı alan yazdırmaz. Hat `temizle()`yi modülden çağırır —
  kural KOPYALANMAZ, yoksa aynı kurum iki ayrı kurban sayılır.
- **NORMALİZASYON (2026-09-24, hattın ilk gününde ölçüldü):** LLM adları
  İngilizce döndürdü ("Ukraine", "UAE", "European Union") oysa geriye dönük
  1.036 etiketin tamamı Türkçedir → `ESANLAM` eşlemesi Türkçeleştirir.
  Ayrıca 7 kayıtta kurum yerine KİTLE TANIMI yazılmıştı ("Developers",
  "Windows users", "Online retailers", "US Federal Agencies") → `JENERIK_SON`
  bunları düşürür. Kural HER sözcüğe bakar ("Android users in Europe and
  Canada"); `systems`/`servers` BİLEREK listede yok, gerçek şirket
  adlarında geçiyor ("Unlimited Technology Systems").
- `topla` komutu hattın arşive yazdığı etiketleri depoya geri okur; depoda
  olan anahtara DOKUNMAZ (arşiv, deponun üzerine yazamaz).
- **DENETLENDİ (2026-09-25): alanda sistematik hata YOK.** 2.887 anahtarın
  1.050'sinde ad var (534 tekil); `temizle()` yeniden koşturulduğunda
  değişen kayıt 0, kitle tanımı kaçağı 0. Satıcı adı taşıyan etiketler
  (Fortinet 19, Cisco 16, Microsoft 13) örneklendi — hepsi gerçekten
  saldırıya uğrayan taraftı, raporlayan/yamalayan satıcı değil.

### Olay kaydı — `data/olaylar.json` (`scripts/olay_kaydi.py`)
Arşiv **haber kaydı** tutar, rapor **olay** sayar. Aynı olay ardışık günlerde
yeniden raporlanır; 10 günde aynı güne ait birden çok blok vardır. Ölçüldü:
5.043 kayıt → **4.399 olay** (644 tekilleştirme), 247 olay birden çok günde.
- Kaç ayrı GÜNDE raporlandığı (`gun_sayisi`) LLM yargısı içermeyen tek önem
  sinyalidir; sıralamada `onem`den sonraki eşitlik bozucudur.
- SIRALAMA ANAHTARI: `onem` → `gun_sayisi` → kritiklik ekseni → etki ekseni →
  tarih. Yalnızca `onem` ile sıralamak YETMEZ: 84+ bandında ~300 olay berabere
  kalır ve eşitlik tarihe düşerse liste tek bir aya yığılır.
- **KALICI KİMLİK — `data/olay_kimlik.json`.** `olaylar.json` her koşuda
  yeniden TÜRETİLİR; rapor bir olaya sırasıyla ya da başlığıyla atıf
  yaparsa eşik değiştiğinde ya da yeni kayıt geldiğinde atıf sessizce
  başka olaya kayar. Her olay artık `id` taşır (`O-<gün>-<başlık özeti>`)
  ve yeni küme, üyelerinin önceki koşudaki kimliğini DEVRALIR; birden çok
  kimlik varsa çoğunluğu getiren kazanır, kaybeden `takma` olarak saklanır
  ki eski atıflar çözülebilsin. ÖLÇÜLDÜ: eşik 0,5 → 0,4 yapılınca 261 olay
  birleşti, kimliklerin TAMAMI devralındı, yeniden üretilen kimlik 0.
  Raporda olaya atıf `id` ile yapılmalıdır, sıra ya da başlıkla değil.
- Kümeleme bir sezgiseldir (başlıktan özel ad + CVE belirteçleri, Türkçe ekler
  için 6 karaktere gövdeleme, 10 günlük pencere, Jaccard 0,5). Anlamsal
  eşleştirme DEĞİLDİR; şüpheli birleşmeler `--ornek N` ile denetlenir.

### BİRLEŞİK OLAY TABLOSU — `data/olay_tablosu.json` / `.csv` (ANALİZİN YÜZEYİ)
**Çapraz sorgu buradan yapılır.** Alanlar yapılandırılmıştı ama
BİRLEŞTİRİLMEMİŞTİ: hepsi arşiv metninde `»` satırıydı, `olaylar.json` ise
yalnızca başlık/kategori/önem/gün taşıyordu. "Çin bağlantılı aktörün finans
sektöründe kaç kişiyi etkileyen olayı" sorusu her seferinde arşivi yeniden
ayrıştırmayı gerektiriyordu.
- Olay başına TEK satır: `id`, başlık, kategori, `anlati` (urun_icerik/
  siber_disi ise `false`), `onem` + eksen, ilk/son gün, gün ve kayıt sayısı,
  `sektor[]`, `hedef_ulke[]`, `aktor_ulke[]`, `aktor[]`, `kurban[]`,
  `cve[]`, `urun[]`, `istismar`, `olcek{}`, `kaynaklar[]`, `kayitlar[]`.
- **Kimlik `olaylar.json` ile AYNIDIR** (`olay_kimlik.json` üzerinden
  devralınır); iki dosya aynı olaya aynı `id` ile atıf yapar.
- Olay düzeyi kapsam (4.461 olay, 2026-09-25, sözlük taramaları sonrası):
  sektör %59, hedef ülke %47, ürün %28, kurban %21, CVE %19, aktör %18,
  fail ülke %11, ölçek %7. Olay düzeyinde
  fail Çin 155, Rusya 124, İran 102, Kuzey Kore 62; hedefte ABD 973.
  İran olay düzeyinde hedefte 122, failde 102.
- Çok değerli alanlar olay boyunca BİRLEŞTİRİLİR, sıra korunur (ilk görülen
  önce) — sözlük sırası yanlılığı olmasın. Ölçekte tür başına en büyük
  TEKİL değer alınır; kümülatif değer `*_kumulatif` olarak ayrı yazılır,
  "yılın en pahalı saldırısı" sorgusuna girmez.
- `.csv` düz tablodur (çok değerli alanlar `;` ile) — elektronik tabloda
  açılabilir.
- **Üretim hattı her arşiv yazımından sonra türetilmiş veriyi DOĞRU SIRADA
  tazeler** (`_turetilmis_veriyi_tazele`): kurban `topla` → önem `topla` →
  kapsam künyesi → olay kaydı (`olaylar.json` + `olay_kimlik.json`) → tablo.
  Künye ve etiket depoları da buradadır; ölçüldü (25 Eylül) künye 23 Eylül'de
  kalmış 5.043 kayıt gösteriyordu (arşivde 5.109) ve önem deposu 5.043'teydi
  (arşivde 5.106) — bayat payda aylık normalizasyonu sessizce bozar. SIRA ŞART: olay
  kaydı kalıcı kimlikleri üretir, tablo onları DEVRALIR. Ölçüldü
  (24 Eylül): yalnızca tablo tazelenince tablo 4.429 olaya çıkarken
  `olaylar.json` 4.399'da kalmış, yeni 30 olay kalıcı kimlik alamamıştı.
  Başarısızlık raporu DÜŞÜRMEZ; hepsi türetilmiş veridir.

### Tematik sorgu — `scripts/arsiv_ara.py` (BAŞLIK YETMEZ)
Kategori/varlık alanları bir TEMAYI karşılamaz: "İran-İsrail savaşında
siberin kullanımı" birden çok kategoriye yayılır. Araç başlık VE GÖVDE
tarar; `»` satırları paragraf sayılmaz.
- **Ölçüldü (2026-09-23):** İran/İsrail örüntüsü başlıkta 184, gövdeyle
  birlikte 755 kayıt. Aradaki 571 kaydın manşeti başka bir şeydir ama olay
  gövdede anlatılır — başlık taraması onları SESSİZCE düşürür.
- Kalıplar VE ile bağlanır (`--kalip` birden çok kez); tek kalıp içindeki
  `|` VEYA'dır. `--tema` hazır kalıp kümeleri: `iran_israil`, `kinetik`,
  `rusya_ukrayna`, `yasal_duzenleme`.
- Çıktı bir SAYI değil, her eşleşme için KANIT CÜMLESİDİR (`--kanit`).
  Gövde taraması gürültü de getirir (ilk ölçümde Epstein ve Notepad++
  haberleri düşmüştü); süzme gözle yapılır, "N olay bulundu" denip
  geçilmez. `·` işareti tema yalnızca gövdede geçiyor demektir.
- Sonuç `olay_kaydi.kumele` ile olaya indirgenir ve `onem` ile sıralanır;
  aylık dağılım `arsiv_kapsam.json` gün sayısına normalize EDİLMELİDİR.

### ANALİZ ÖNCESİ TEK KOMUT — `scripts/yilsonu_hazirla.py --yaz`
Dört adımı doğru SIRADA koşturur. Sıra önemlidir: varlık ve önem alanları
ARŞİVE yazılır, kapsam künyesi ile olay kaydı arşivden TÜRETİLİR; türetilenler
önce koşarsa eski arşivi ölçer ve rapor sessizce eski sayılarla kurulur.
1. `retro_etiket durum` — önem etiketi eksiği var mı (yazmaz)
2. `retro_etiket denetim` — kafes dışı etiket = ölçek kayması (çıkış 1)
3. `varlik_cikar --yaz` — `» varlik` satırlarını arşive yazar
4. `teknik_cikar --yaz` — `» teknik` satırlarını arşive yazar
5. `olcek_cikar --yaz` — `» olcek` satırlarını arşive yazar
6. `arsiv_kapsam --yaz` → `data/arsiv_kapsam.json`
7. `olay_kaydi --yaz` → `data/olaylar.json` + `data/olay_kimlik.json`
8. `olay_tablosu --yaz` → `data/olay_tablosu.json` + `.csv` (ÇAPRAZ SORGU)
`--yaz` verilmezse hiçbir dosyaya dokunulmaz. Hepsi fikir-değişmezdir; ne
zaman koşulduğu önemli değil, analizden hemen önce bir kez yeter.

### Analiz yapılırken UYULACAK kurallar
- Kapsam **1 Ocak 2026 sonrası**dır, ama derinlik gün gün DEĞİŞİR:
  1 Ocak – 8 Şubat günde 3 kayıt, 13 Şubat sonrası ortalama 23. Aylık
  ortalamalar da düz değil: Haziran 31,6 kayıt/gün iken Temmuz 12,9.
  **Ham aylık toplam "olay sayısı" DEĞİL, "o ay kaç haber çekilebildiği"dir**
  — her sayım `arsiv_kapsam.json`daki gün sayısına normalize edilmelidir.
- **16 gün arşivde hiç YOK**, 1 gün (21 Haziran) boş: 27 Ocak, 9-12 Şubat,
  8 Mart, 13/16/17/20/23 Nisan, 5 ve 20 Mayıs, 5/11/16/21 Haziran. Rapor bu
  listeyi açıkça yazmalı; eksik gün "olay olmadı" demek DEĞİLDİR.
- **10 günde aynı güne ait birden çok blok** vardır (aynı gün yeniden
  üretilmiş koşular, 784 kayıt). Bu günlerde aynı olay birden çok kez
  sayılabilir; `cok_bloklu_gun` listesi kontrol edilmeden trend kurulmamalı.
- Önem/kategori kırılımı **tüm yıl için tek ölçekte** yapılabilir: her
  kayıtta `» sonradan | onem` vardır. Denetlendi (2026-09-25): 5.109
  kaydın tamamı etiketli, kafes dışı 0, medyan tüm aylarda 50-59. Sistemin `puan` alanı yalnızca
  23 Ağustos sonrasındadır ve AYRI ölçektir — sıralamaya sokulmaz.
- Sayım **olay** bazında isteniyorsa `data/olay_tablosu.json` kullanılır
  (tüm alanlar bağlı); ham kayıt sayımı aynı olayın tekrarlarını olay sanar.
  `olaylar.json` aynı kimlikleri taşır ama yalnızca çekirdek alanları içerir.
- Kaynak/tarih satırı ayrışmayan 9 kayıt ayrı ele alınmalı, sessizce
  toplama katılmamalıdır. Erişim etiketi 5.080 kayıtta `AÇIK`, 20 kayıtta
  `ÖZET` (2026-09-25 künyesi).
- **DOĞRULANDI (2026-09-25)** — künye ile tablo arşivle birebir: künye
  5.109 kayıt / 252 gün (251 kayıtlı + 21 Haziran boş), aylık toplam
  5.109, eksik gün listesi ölçümle aynı; tablo 4.461 olay, kimlikler
  `olaylar.json` ile bire bir, kayıt toplamı 5.109, çift rollü ülke 0,
  tekrarlı kimlik 0, ilk gün > son gün 0. Rastgele 6 olayda birleştirilmiş
  sektör/ülke/aktör alanları arşivden yeniden hesaplananla AYNI.
- Tabloda `onem` değeri olayın kayıtlarının EN BÜYÜĞÜDÜR (ortalama
  ALINMAZ). Kafes dışı görünen 136 olayın tamamı `urun_icerik`/
  `siber_disi` tavanından (39) gelir — kayma değil, kural; hepsi
  `anlati=false` taşır.
- Tablodaki ölçek değerleri **para birimi ekli METİNDİR** ("825000000EUR").
  USD ile EUR doğrudan karşılaştırılamaz; "en pahalı" sorgusu birim
  ayrıştırmalı ve `*_kumulatif` alanlarını dışarıda bırakmalıdır.
  8 olayda kaynak listesi boştur.
- Sayılar arşivden ÖLÇÜLEREK verilir; bellekten ya da tahminle değil.

## SİBER POLİTİKA HABERİ MANŞET OLABİLİR (kullanıcı kararı, 2026-10-01)

1 Ekim raporunda "ABD'de Yapay Zeka Güvenliği İçin Gönüllü Mutabakat
İmzalanması" (93 puan, `politika_hukuk`) KRİTİK 3'teyken Pass 5 kalite
kapısında silindi ve rapora hiç girmedi; gerekçesi hiçbir yerde kayıtlı
değildi. Yapısal engel yoktu — `politika_hukuk` `KATEGORI_ONCELIK`'te 9 ile
ikinci sıradadır, `KRITIK3_HARIC_KATEGORILER`'de değildir ve manşet seçim
promptu "devlet politikalarını bağlayan gelişme her şeyin önünde" der.
Tıkanma tek yerdeydi: Pass 5.

ÖLÇÜLDÜ (son 30 gün, `data/skorlama_log.jsonl`): Pass 5 politika haberlerinin
**%43'ünü** siliyordu (174/407); sonraki kategori %20. Mükerrer bayrağı
OLMAYAN 122 haber düştü; 80 puan ve üstündeki 35'i tek tek okundu ve 27'si
gerçek haberdi — FBI siber stratejisi (94), Trump–teknoloji mutabakatı (93),
G7 post-kuantum çağrısı (92), CISA/NSA 17 aktif tehdit rehberi (89), Birleşik
Krallık Yüksek Mahkemesi'nin casus yazılım kararı (86), FERC CIP-014-4 onayı
(82), Zelensky ve Birleşik Krallık siber atamaları (83). Yalnızca 4'ü çöptü
(SANS'ın Almanya eğitim anlaşması, "AI Kill Switch Act" köşe yazısı, iki
satıcı/analiz yazısı). 75-80 bandında oran bozulur, 70 altı ise promptun KENDİ
"ÇIKAR" örnekleriyle doludur (Stratom CMMC öz değerlendirmesi, Entrust
duyurusu, CyAS şema ilanı) — eşik bu yüzden **80**'dir.

KURALLAR:
- **Pass 5'in işi METİN kalitesidir**, "bu haber yeterince haber mi" yargısı
  DEĞİL; o yargı skorlamada verilmiştir. 93 puan verip sonra "kriter dışı"
  demek kendi kendisiyle çelişkidir. `main.p5_editoryal_sinir`: KONTROL 3
  ("kriter dışı") ve SPEKÜLASYON gerekçeli kaldırma, puanı
  `KALITE_EDITORYAL_ESIK` (80) ve üstünde olan kayıtlar için deterministik
  olarak REDDEDİLİR. Beklenen etki: günde ~0,9 gerçek haber kurtulur, ~0,13
  çöp geri gelir (7:1) ve geri gelen çöp puan sıralaması değişmediği için
  manşete değil gövdeye düşer.
- **KONTROL 1/2 (bozuk/İngilizce metin) ve KONTROL 4 (kopya) MUAFTIR** — her
  puanda kaldırabilirler. Onlar metin hatası ve mükerrerdir, editoryal yargı
  değil; mükerrerin kaldırılmasını engellemek aynı olayı iki kez yayımlardı.
- **Pass 5 artık her kaldırma için gerekçe döndürür** (`neden` alanı:
  `kontrol1/kontrol2/kontrol3/spekulasyon/kontrol4`) ve gerekçe
  `kalite_denetim.jsonl`'daki `manset_karar_izi`'ne `p5_kalite` /
  `p5_editoryal_sinir` katmanı olarak yazılır. Gerekçe bildirilmezse sınır
  devreye GİRMEZ (eski davranış korunur), yalnızca iz kaydedilir.
- Kural `create_html` içinde değil AYRI fonksiyondadır, çünkü `create_html`
  testlerde hiç koşmaz (30 Eylül'de bir `NameError` üretime öyle sızmıştı).
  Regresyon: `tests/test_p5_editoryal_sinir.py`.

## AUDITOR'IN GÖRELİ GEREKÇESİ PUANLA SINANIR (ölçüm, 2026-10-03)

3 Ekim raporunda günün ortak en yüksek puanlı iki TEMİZ haberi manşete hiç
girmedi; manşet 87 / 83 / **78** ile kapandı (78'lik haber Apple'ın macOS
Full Disk Access duyurusuydu). Zincir tek bir yerden başlıyordu: manşet seçim
denetimi (`_audit_kritik3_selection`) 93 puanlı Mississippi fidye yazılımı
haberini (`stratejik_kurum_saldirisi`, mukerrer=0) madde 3 ile — "gövdedeki
uluslararası operasyon ve kritik finansal zafiyet haberlerinin gerisinde
kalıyor" — manşetten çıkardı. Oysa maddenin ÖLÇÜTÜ promptun kendi metninde
yazılıdır: "gövdedeki haberlerin ÇOĞU bundan daha önemliyse". Denetime
gösterilen 12 gövde haberinin yalnızca BİRİ (94) ondan yüksekti.

Yerine giren 93 puanlı haber (İranlı devlet hackerının iadesi) bir sonraki
katmanda çapraz-gün mükerreri çıktı — o eleme DOĞRUYDU. Ama çıkarılan haber
`_manset_yasak`'a KALICI yazıldığı için yedek havuzunda bir daha hiç
değerlendirilemedi; boşluk 60 puanlı habere düştü, `manset_puan_tersinelik`
onu 78'e çekebildi. İki 93 gövdede kaldı.

KURALLAR:
- **Madde 3 GÖRELİDİR ve puanla sınanır** (`main.auditor_goreli_sinir`,
  `AUDITOR_GORELI_MADDE`): gösterilen gövde haberlerinin ÇOĞUNLUĞU işaretli
  manşetten yüksek puanlı değilse işaret deterministik olarak REDDEDİLİR ve
  gerekçe `manset_karar_izi`'ne `auditor_goreli_sinir` katmanı olarak yazılır.
  Pass 5'in editoryal sınırının (`p5_editoryal_sinir`) aynı ilkesi: bir habere
  93 puan verip ardından "gövdenin altında kalıyor" demek kendi kendisiyle
  çelişkidir. Çoğunluk, LLM'e GÖSTERİLEN pencereden sayılır
  (`AUDITOR_GOVDE_PENCERE`, 12) — prompt ile sayım aynı kümeye bakar.
- **KALICI YASAK YALNIZCA NİTELİK YARGISINA AİTTİR.** Madde 1/2 ("siber değil",
  "olay yok") haberin KENDİSİ hakkındadır, kalıcı kalır. Madde 3 günün
  havuzuna görelidir: artık yalnızca o anki takasta dışarıda tutulur, yasak
  kümesine GİRMEZ — yerine giren aday ölürse haber geri dönebilir.
- Prompt artık `madde` alanı döndürür; madde bildirilmezse eski davranış
  korunur (seçim hatası sayılır, yasak yazılır).
- Regresyon: `tests/test_auditor_goreli_sinir.py` (kural) +
  `tests/test_kritik3_butunluk.py` (kablolama).

## SAYFA ŞABLONUNDAKİ KOD ADI OLAY BAĞI KURMAZ (ölçüm, 2026-10-03)

Aynı günün gölge kümelemesinde FBI'ın ShinyHunters'a teslim çağrısı ile
OpenAI modellerinin yüzden fazla kuruma sızması haberi
`ortak=ad:killsec,kod:killsec topic=0.13` ile AYNI_GELISME sayıldı. "killsec"
iki haberin de ÖN PLANINDA (başlık/paragraf) değil, The Register'ın kenar
çubuğundaki "Teen suspected of running KillSec..." bağlantısında geçiyordu:
iki haberin ortak yanı SAYFA ŞABLONUYDU. Aynı sahte eşleşme çapraz-günde de
kuruluyordu (2 Ekim KillSec operasyonu ↔ 3 Ekim FBI çağrısı) ve 91 puanlı FBI
haberine `mukerrer` bayrağı taktırıyordu — yani manşet yedeği olmasını da
engelliyordu.

İki kusur birlikte çalışıyordu, ikisi de düzeltildi (`src/olay_iliski.py`):
- **Gövde düzeyi `kod:` tek başına YÜKSEK DERECE değildir.** Kod adı çıkarımı
  SEZGİSELDİR ve tam metni tarar (kenar çubuğu, "Related:" listesi, yayıncı
  menüsü). Ortak kod adı iki tarafın da ön planında geçmiyorsa artık
  `GOVDE_KOD_ADI_KONU_MIN` (0,35) konu desteği ister, 0,10 değil. Bu ders
  `ayni_olay` filtre (1)'de ölçülmüştü ama `iliski_belirle` o kapıyı hiç
  taşımıyordu — iki tanım aynı çift için ayrı yanıt veriyordu. CVE muaftır
  (regexle tanımlı, sezgisel değil).
- **AYNI BELİRTEÇ İKİ KEZ SAYILMAZ** (`_ayirt_edici_sayisi`). CamelCase bir ad
  hem özel ad hem kod adı sezgisine takılıyor, küme `{ad:killsec,kod:killsec}`
  oluyor ve küme UZUNLUĞUNA bakan `MIN_ORTAK_AD=2` kapısı TEK sözcükle
  açılıyordu. Sayım artık sınıf değil BELİRTEÇ sayar.

ÖLÇÜLDÜ: `data/dedup_golden.json` ölçümü değişmedi (18/23 etiket, 20/23
politika — düzeltme öncesi/sonrası birebir aynı). Son 31 günün ortak-anahtarlı
8.997 çifti yeniden karara bağlandı: **yalnızca 1 çiftin kararı değişti**
(KillSec↔ShinyHunters, AYNI_GELISME → ILISKISIZ). Yani gerçek mükerrer
kaybedilmiyor. Regresyon: `tests/test_olay_iliski.py`.

## ÇAPRAZ-GÜN MANŞET KARARI KALICIDIR (ölçüm, 2026-10-04)

4 Ekim raporu "OpenAI Modellerinin Avustralya Hükümet Sistemlerine Yetkisiz
Erişimi" (95) ile açıldı; **kaynak tarihi 30.09'du** ve aynı olay zaten
24 Eylül (Medicare portalı), 29 Eylül (Avustralya hükümet siteleri + canlı
internet erişiminin durdurulması) ve 3 Ekim (yüzden fazla kurum)
raporlarındaydı — yani dört günlük bir tekrar manşetin birincisi oldu.

Boru hattı bunu DOĞRU yakalamıştı: `_dedup_kritik3_cross_day_llm` haberi
"son 30 günde raporlanmış olayın tekrarı" diye manşetten çıkardı. Üç katman
sonra `yayin_yonetmeni_takas` onu gövdede görüp geri manşete çıkardı.
Sebep: bu katman kararını HİÇBİR YERE yazmıyordu. `_manset_disi_ids`
yalnızca `_manset_yasak`a, kategoriye ve olay defterinin **MANŞET** tekrar
sayısına bakar; "bu olay son 30 günde GÖVDEDE raporlandı" bilgisi
hiçbirinde yoktu.

KURAL: başarılı bir takas sonrası çıkarılan haber `_manset_yasak`a yazılır —
çapraz-gün kararı haberin KENDİSİ hakkındadır (günün havuzuna göreli
değildir), dolayısıyla kalıcıdır. Yedek bulunamayıp YERİNDE BIRAKILAN haber
yasaklanmaz: o hâlâ manşettir. Aynı ders auditor kararı (2026-08-25,
"ABD'de yaşlıları dolandıran şebeke") ve olay defteri (2026-08-21, Siemens
PLC) için ölçülüp kayda geçmişti; manşete dokunan bu ÜÇÜNCÜ katman
kapsanmamıştı. Regresyon: `tests/test_kritik3_capraz_gun.py`.

### Pazar/pazartesi arz çöküşü YAPISALDIR (ölçüm, 2026-10-05)
Rapor 4 Ekim'de 6, 5 Ekim'de 3 habere düştü. Bu bir regresyon DEĞİL, haftalık
desen: 20-21 Eylül 4 ve 5 haber, 27-28 Eylül 8 ve 5, 4-5 Ekim 6 ve 3 (aday
sayısı hafta içi 54-91 iken pazar/pazartesi 18-28). Sebep arzın kendisi —
kaynaklar hafta sonu yayın yapmıyor, 96 saatlik pencere ve 7 günlük link
dedup kalanı eliyor (`rss_errors.txt`: Dark Reading 13 haberin 12'si "daha
önce raporlanmış"). 3 haberlik rapor `REPORT_KITLIK_HAVUZ`/`REPORT_FLOOR_MIN`
kuralına UYGUNDUR (taze havuz 9 → taban 3) ve 2026-09-14'te ölçülmüştür:
yeniden deneme raporu iyileştirmiyor, zayıflatıyor. Bu günlerde KRİTİK 3'ün
puan bandı zorunlu olarak düşer (5 Ekim: 97/85/**76**) — kural ihlali değil,
havuzun tamamı o kadardır.

## HAFTA SONU PENCERESİNİ UZATMAK KAZANÇ GETİRMEZ (ölçüm, 2026-10-05)

Araç: `scripts/pencere_olc.py` (yalnızca OKUR). Doğrudan ölçüm — feed'i çekip
96-168 saat bandındaki maddeleri saymak — BU ORTAMDAN YAPILAMAZ: egress tüm
dış siteleri 403 ile kesiyor (`scripts/feed_test.py` ile aynı kısıt, canlı
probe ile doğrulandı). Vekil ölçüm arşivin kendisidir: her kaydın kaynak
satırında yayın tarihi, blok başlığında rapor tarihi yazılı.

ÖLÇÜLDÜ (son 60 gün, 1.051 kayıt): gecikmelerin **%94,2'si 0-1 gün**; 2 gün
%2,6, 3 gün %1,0, 4+ gün %1,2. Pazar medyanı 1 gün (ortalama 1,09, maks 4),
pazartesi medyanı 0. Yani pencere BAĞLAYICI DEĞİL — sınırda birikme yok.
4 gün ve üstü gelen 23 kaydın 16'sı CERT-FR, kalanı da `LOW_CADENCE_SOURCES`
ya da arıza sonrası telafi penceresinde (168s) OLAN kaynaklar; düz 96s
kaynaklarda bu band fiilen boş.

İkinci ölçüm (`data/rss_errors.txt`, günlük ortalama): ince günlerin kaybı
pencere değil DEDUP'tır — 4 Ekim pazar 38 madde "daha önce raporlanmış" + 24
benzerlik, pencere 0; 5 Ekim pazartesi tek pencere kaybı IranWire'ın bayat
aynasıydı ve `_recently_failed_sources` onu sonraki koşuda zaten 168s'e
alıyor. Pencereyi uzatmak bu kayıpların hiçbirini geri getirmez; getirdiği
şey ÖNCEKİ GÜNLERDE YAYIMLANMIŞ haberlerin yeniden havuza girmesi, yani
4 Ekim'de düzeltilen çapraz-gün tekrar baskısının artmasıdır.

KARAR: pencere 96s/168s olarak KALIR. `main.NEWS_WINDOW_HOURS` yorumundaki
"pencereyi büyütmek havuzu büyütmez" gerekçesi 60 günlük veriyle doğrulandı.

## OLAY DEFTERİ TEMİZLİĞİ (ölçüm + düzeltme, 2026-10-05)

Soru şuydu: katmanlar arası kararlar bir HAFIZA dosyasına yazılsa, bir
katmanın "bu mükerrer" kararını diğeri bilir miydi? Ölçüm, hafızanın EKSİK
değil KİRLİ olduğunu gösterdi. Araç: `scripts/defter_olc.py` (yalnızca OKUR;
`--kural` / `--yasak` / `--kume`).

**ÖLÇÜM SÖZLÜKLE YAPILMALIDIR.** İlk koşuda betik `OlaySozlugu` kurmadan
ölçtü ve defteri olduğundan KİRLİ gösterdi (385 olay, 18 günlük küme):
sözlüksüz koşuda `analytic/careers/operatio/threats/cybersec/infrastr` gibi
İngilizce menü sözcükleri özel ad sayılıyor. Üretim sözlüğü (son 30 günün
görünümleri, DF > %3 jenerik) bunları zaten eliyor. Betik artık sözlüğü
kendisi kurar; aşağıdaki sayılar üretimle birebirdir.

KİRLENME, ÜÇ YOLDAN GELİYORDU (son 31 gün, 93 gerçek manşet):
- **Geçişli zincirlenme.** `views` yalnızca en yeni ÜÇ görünümü tutuyordu,
  yani kümenin KÖK görünümü üçüncü eklemeden sonra kayboluyor ve D yalnızca
  C ile eşleşerek kümeye giriyordu (A'yla hiç karşılaştırılmadan). `kumele`
  geçişli birleştirmeyi 2026-09-29'da tam bu yüzden bırakmıştı; defter o
  dersi almamıştı. Çare: `CAPA_ALANI` — kök görünüm hiç döndürülmez,
  YENI_GELISME bağı YALNIZCA çapaya karşı kurulur, dönen temsilciler ancak
  AYNI_GELISME ile bağ kurar (gerçek devam haberi sözcükleri değişse bile
  kümede kalır).
- **Marka aktör adı `kod:` yolundan kimlik oluyordu.** Kullanıcı kararı
  (2026-09-28) `dedup.same_event`'e uygulanmıştı, `olay_kimlikleri`'ne hiç
  taşınmamıştı; `kod:` YÜKSEK DERECE olduğu için tek başına ve 0,10 konu
  desteğiyle bağ kuruyordu. ÖLÇÜLDÜ: FBI personel ihlali + Florida Motorlu
  Araçlar + ShinyHunters↔Clop + Oracle PeopleSoft `ortak=ad:shinyhun,
  kod:shinyhunters topic=0.10-0.16` ile TEK olaydı (6 gün, **4 manşet günü**)
  — ortak kurban, CVE, kod adı YOK. O kayıt yüzünden sonraki her ShinyHunters
  haberi "olay zaten 4 kez manşet oldu" diye manşete kapanıyordu: 27 Eylül
  arızasının defter tarafı budur. `ad:` yolu da düzeltildi — ikinci ad yolu
  (`_ortak_adlar`) aktör köklerini hiç düşürmüyordu.
- **Salt konu örtüşmesi satıcı bültenlerini birleştiriyordu.** Elastic Kibana,
  Microsoft, Apple, Squid, Oracle VirtualBox, Apache Zookeeper, HPE Aruba,
  Synology, PHP, Mozilla, Nessus ve Apache HTTP bültenleri 0,42-0,54 konu
  örtüşmesiyle tek olaya bağlanmıştı (10 gün, 12 satıcı) — birleşme gerekçeleri
  ayrık CVE listelerini zaten yazıyordu. Çare `_celisen_yapisal_kimlik`: iki
  taraf da yapısal kimlik (CVE/kod/paket) taşıyor ve kesişim BOŞSA salt konu
  yolu çalışmaz. Taraflardan biri kimliksizse kural devreye girmez.

SONUÇ (ölçüldü, öncesi → sonrası): en büyük küme **11 → 5 gün**, 5 günü aşan
küme **8 → 0**, olay sayısı 413 → 437, gerçek manşetlerin "zaten manşet oldu"
görünenleri **12 → 8**. Kalan en geniş kümeler GERÇEK (OpenAI ajanlarının wiki
ele geçirmeleri 5 gün / 2 manşet; Mozilla-Synology-Squid bülten kümesi 5 gün
ama **0 manşet günü** — manşet kuralını etkilemiyor).
KAPILAR DEĞİŞMEDİ: `dedup_golden` 15/21 · 18/23 · 20/23 (öncesi/sonrası
birebir), `zincir_olc` süzgeçli 0 düşürme ve manşet çeşitliliği 1 vaka
(öncesi/sonrası birebir). Regresyon: `tests/test_olay_iliski.py`.

**"Olay daha önce gövdede raporlandıysa manşet olamaz" kuralı HÂLÂ
REDDEDİLİYOR**: temizlikten sonra bile 93 gerçek manşetin 31'i (%33) takılıyor
(öncesinde 38 / %41). Defter bir SEZGİSELDİR; manşet hakkını ona tek başına
bağlamak raporu boşaltır. Mevcut kural (`manset_gunu_sayisi >=
MANSET_TEKRAR_SINIRI`) yeterlidir ve artık daha temiz bir kayda bakıyor.

SERBEST METİNLİ "AJAN HAFIZASI" DOSYASI BU SORUNU ÇÖZMEZ. Karar taşıyıcıları
hattın kendi veri yapılarıdır (`_manset_yasak`, `_manset_izi`, `eleme_nedeni`,
defter) ve bilgi zaten oradaydı — 4 Ekim arızası bir katmanın o kümeye
YAZMAMASIYDI, dosya olsa aynı katman dosyaya da yazmazdı. Prozaik bir hafıza
dosyası ayrıca (a) LLM tarafından yeniden YORUMLANIR (projenin ölçümle
kaldırdığı kayma geri gelir), (b) yeni bir durum dosyası ve reset prosedürü
doğurur (defter tam bu yüzden kalıcı dosya DEĞİL), (c) şema kapısı olmadığı
için enjeksiyona açıktır. Kalan yapısal iş: manşete dokunan yedi katmanın
`top3`'ü doğrudan değiştirmek yerine karar DÖNDÜRMESİ ve tek aracının
yazması.

## MANŞET ARACISI — KARARIN TEK YAZARI (2026-10-05)

KRİTİK 3'ü yedi katman değiştirebiliyor ve her biri kararını KENDİ elleriyle
yazıyordu: `hasattr` kontrolü + `_manset_yasak.add` + `_manset_karar_kaydet`
üçlüsü dört ayrı yerde kopyalanmıştı. Kopyalanan idiomu yeni katman yazarı
ATLAR; aynı arıza ÜÇ KEZ ölçüldü — auditor kararı (2026-08-25), olay defteri
(2026-08-21, Siemens PLC), çapraz-gün (2026-10-04, OpenAI/Avustralya).

- `_manset_yasagi_koy` **`_manset_yasak`ın TEK YAZARIDIR**; fikir değişmezdir
  ve yasağı ize de yazar (`yasak:<katman>`) — "karar vardı, izi yoktu" durumu
  bir daha adli inceleme gerektirmesin. Koşu başı `set()` sıfırlaması tek
  istisnadır ve yorumla işaretlidir.
- `_manset_takas` takası ize yazar ve KALICILIĞA TABLODAN karar verir:
  `MANSET_KALICI_KATMAN` (haberin KENDİSİ hakkındaki yargılar) ve
  `MANSET_GORELI_KATMAN` (günün havuzuna göreli olanlar). Çağıran yer
  kalıcılık kararı VERMEZ; tabloda olmayan katman güvenli tarafta kalır
  (yasak yazılmaz, iz yazılır).
- **SON KAPININ İKİ KARARI AYRI SINIFTADIR**: `kapi_rapor_ici*` gerekçesi
  "bugünün raporunda aynı olay iki kez var" demektir ve GÖRELİDİR (yarın o
  haber tek başına manşet olabilir); `kapi_capraz_gun*` ise "son 30 günde
  raporlanmıştı" demektir ve KALICIDIR. Katman adı gerekçeye göre ayrışır
  (`son_mukerrer_kapisi_ici` / `_capraz`) — tek ad ikisini aynı kefeye
  koyuyordu.
- **MALİYET DEĞİŞMEZ** (kullanıcı sorusu, 2026-10-05): aracı LLM çağrısı
  yapmaz, eklemez, birleştirmez; katmanlar bugünkü promptlarıyla aynı
  çağrıları yapar. Aracıya "çelişen kararları LLM'e sor" eklenmedi ve
  eklenmemelidir — çelişki deterministik öncelikle çözülür. Regresyon
  `tests/test_manset_araci.py` bu nötrlüğü de sabitler.

DAVRANIŞ FARKI TEK YERDE: son kapının ÇAPRAZ-GÜN takasında düşen haber artık
yasak alıyor (eskiden yalnızca iz yazılıyordu), yani sonraki üç katman
(tersinelik / çeşitlilik / dominans) onu manşete geri getiremiyor — 4 Ekim
kuralının aynısı. Aynı-gün (`_ici`) takası ESKİSİ GİBİ yasak yazmaz.
Kapılar değişmedi: `dedup_golden` 15/21 · 18/23 · 20/23 ve `zincir_olc`
(süzgeçli 0 düşürme, çeşitlilik 1 vaka) öncesi/sonrası birebir; 723 test
geçiyor. "KRİTİK 3 asla 2'ye düşmez" korunur — her katman temiz yedek yoksa
manşeti yerinde bırakır.

### FAZ 2 — LİSTEYİ DE ARACI DEĞİŞTİRİR (2026-10-05)

Takas mekaniği yedi yerde kopyalanmıştı: `yeni_top3[yeni_top3.index(x)] = y`,
ardından giren haberi gövde listelerinden çıkar, düşeni gövdenin BAŞINA koy.
Kopya mekanik hiçbir KORUMA taşımıyordu — aynı id iki kez manşete girse,
liste üçten ikiye düşse ya da manşette olmayan bir id takas edilmeye
çalışılsa hiçbir yerde fark edilmezdi; oysa "KRİTİK 3 ASLA 2'YE DÜŞMEZ" bu
projenin en çok tekrarlanan kuralıdır.

- `_manset_takasi_uygula(katman, top3, top10, kalan, dusen, giren, neden,
  inen_govdeye=True)` takası uygular, gövde muhasebesini yapar ve kararı
  `_manset_takas` üzerinden yazar (kalıcılık yine TEK TABLODAN). HER ZAMAN
  yeni liste döndürür — çağıranın listesi yerinde değişmez.
- `_manset_takas_gecerli` değişmezleri denetler (düşen manşette olmalı, giren
  manşette OLMAMALI, ikisi aynı olmamalı). İhlalde takas UYGULANMAZ, liste
  olduğu gibi döner ve **karar da yazılmaz** — olmayan bir takasın izi
  yanıltıcıdır. Güvenli düşüş, istisna DEĞİL: manşet mekaniği raporu
  düşürmemeli.
- `inen_govdeye=False` son mükerrer kapısı ve auditor/çapraz-gün içindir:
  orada düşen haber ya mükerrerdir (gövdeye inmesi onu ikinci kez yayımlamak
  olur) ya da gövde listesi o katmanda hiç yoktur.
- TEK İSTİSNA yayın yönetmeninin İKİ YÖNLÜ takasıdır (inen haber gövdede
  ÇIKANIN yerini alır, sıra korunur): liste mekaniği kendisinde kalır ama
  artık `_manset_takas_gecerli` denetiminden ve aracının karar yazımından
  geçer. Yapı testi (`test_katmanlar_takasi_elle_yapmaz`) bu istisnayı
  yorum işaretiyle tanır, başka elle takasa izin vermez.
- `_dedup_kritik3_ici` listeyi DEĞİŞTİRMEZ, `append` ile KURAR; liste
  mekaniği uymadığı için orada yalnızca karar yazımı aracıdan geçer.

Kazanç ölçülebilir: yönetmen aynı `cikan`ı iki takasta önerirse eskiden
manşette MÜKERRER id oluşuyordu, artık ikinci takas reddediliyor. Kapılar
değişmedi (`dedup_golden` 15/21 · 18/23 · 20/23, `zincir_olc` süzgeçli 0
düşürme ve çeşitlilik 1 vaka, defter sahte "zaten manşet" 8); 730 test
geçiyor.

## ÜLKE ADI VE TEK ÇOK SÖZCÜKLÜ AD OLAY KİMLİĞİ DEĞİLDİR (ölçüm, 2026-10-06)

6 Ekim raporu mekanik olarak temizdi (25 haber, değişmez ihlali 0, kaçak 0) ama
günün EN BÜYÜK haberi manşete girmedi: Danimarka nüfus kayıt sisteminden
**8,8 milyon kişinin CPR verisinin** sızması (95 puan,
`stratejik_kurum_saldirisi`, mukerrer=0) gövdede kaldı; manşet 95/91/**83** ile
kapandı ve 83'lük haber ABD Senatosu'nun sağlık siber yasasıydı.

ARIZA ZİNCİRİ (tamamı tekrar üretilebilir):
1. Olay defteri bu haberi 4 Ekim'in MANŞETİ olan Danimarka Teknik Üniversitesi
   ihlaliyle (200 bin kişi, apayrı kurum, apayrı olay) aynı olay saydı:
   `ortak=ad:danimark,ad:denmark topic=0.17`.
2. `_manset_disi_ids` → `manset_gunu_sayisi=1` → haber manşete KAPANDI.
3. Yayın yönetmeni takası reddedildi ("olay son 30 günde 1 kez manşet oldu")
   VE `manset_puan_tersinelik` adayı `haric=manset_disi` ile havuzdan çıkardı:
   **tek sahte birleşme İKİ kapıyı birden kapattı.**
4. Tersinelik elde kalan en iyi adayı (91) alıp 78'lik manşeti değiştirdi;
   95 gövdede kaldı.

KÖK SEBEPLER:
- **ÜLKE ADI KİMLİK SAYILIYORDU.** Coğrafya olayın NEREDE olduğunu söyler, NE
  olduğunu söylemez; bir ülkede aynı ay birbirinden bağımsız onlarca olay olur.
  Bu, 28 Eylül'deki "marka aktör adı tek başına kanıt değildir" kararının
  coğrafi karşılığıdır. Çare `_COGRAFI_AD`: ülke/yer kökleri `ad:` kimlik
  kümesinden düşer (hem `olay_kimlikleri` hem `_ortak_adlar` yolunda).
  TR adların TEK KAYNAĞI `scripts/varlik_cikar.ULKE`'dir; İngilizce karşılıklar
  `olay_iliski` içinde tutulur (o sözlük Türkçe arşiv metni tarar) ve senkron
  `test_cografi_ad_ulke_sozlugunu_kapsar` ile sabitlenir.
- **MIN_ORTAK_AD SÖZCÜK KÖKÜ SAYIYORDU, VARLIK DEĞİL.** Tek bir çok sözcüklü
  ad ("Check Point", "Hugging Face", "Coast Guard", "Known Exploited",
  "Temsilciler Meclisi", "Active Directory", "Uzak Masaüstü Hizmetleri") ya da
  aynı adın iki dildeki yazımı ("Danimarka"/"Denmark") iki kök üretip
  `MIN_ORTAK_AD=2` kapısını TEK BAŞINA açıyordu. Çare `_varlik_sayisi`: iki kök
  İKİ TARAFIN metninde de YAN YANA geçiyorsa aynı adın parçasıdır ve tek kimlik
  sayılır. Kural ELEME DEĞİL SAYIM düzeltmesidir — başka ayırt edici ad da
  ortaksa (`ad:check,ad:point,ad:jsceal` → {checkpoint, jsceal}) birleşme
  eskisi gibi kurulur. 3 Ekim'deki `_ayirt_edici_sayisi` yalnızca AYNI
  sözcüğün farklı SINIFLARINI (ad:/kod:) birleştiriyordu; bu onun genellemesi.
- **DF SÖZLÜĞÜ BU İKİ SINIFI YAKALAYAMAZ**: 'danimark' ve 'denmark' derlemde
  2/589 geçişle NADİRDİR, yani ölçüm onları ayırt edici sanır. Eşik ayarıyla
  çözülmez, kural KATEGORİK olmalıdır.
- **ÜÇ TANIM YİNE AYRIŞMIŞTI**: aynı çift için `dedup.same_event` False,
  `mukerrer_karari` FARKLI, `iliski_belirle` ise YENI_GELISME diyordu. Defter
  iki ölçülmüş tanımdan DAHA GEVŞEKTİ.

ÖLÇÜLDÜ (son 31 gün, üretim sözlüğüyle, öncesi → sonrası):
- defter birleşmesi **150 → 129** (21 sahte birleşme düştü), olay 439 → 460
- tek varlığa dayanan birleşme **3 → 0**, coğrafi 0 → 0
- gerçek manşetlerin "zaten manşet oldu" görünenleri **9 → 7**
- 6 Ekim vakası: `YENI_GELISME` → `ILISKISIZ`, `manset_gunu_sayisi` 1 → **0**
  (haber artık manşete açık)
- KAPILAR DEĞİŞMEDİ: `dedup_golden` 15/21 · 18/23 · 20/23, `zincir_olc`
  süzgeçli 0 düşürme + çeşitlilik 1 vaka — hepsi birebir aynı; 734 test geçiyor.
- Kalan 7 "zaten manşet" vakasının hepsi gerçek devam haberi (Florida DMV,
  İran/Telegram, ShinyHunters Hollanda, Bitget, Denizcilik/Sahil Güvenlik).

YAPILMADI — TÜRKÇE ÖN PLAN SÜZGECİ: zincir kuralındaki (2026-09-29) "ortak kök
haberin TÜRKÇE başlık/paragrafında da geçmeli" filtresi defter için de ölçüldü:
9 birleşmeyi düşürüyor ama ikisi GERÇEK (Denizcilik↔Sahil Güvenlik tankerleri,
CISA KEV). `_varlik_sayisi` o dokuzun yedisini daha dar bir mekanizmayla zaten
kapatıyor; süzgeç ek risk getirip tekil değer katmıyor.

Araç: `scripts/kimlik_olc.py` (yalnızca OKUR) her birleşmeyi kanıt sınıfına
ayırır: yapısal / adlandırılmış / tek_varlik / cografi / salt_konu.
Regresyon: `tests/test_olay_iliski.py` (Danimarka↔DTU ayrı olay, Check Point
raporlayan firma, ülke kökü kimlik değil, ULKE senkronu).


## 📌 BEKLEYEN İŞ — KRİTİK 3 GİRİŞ ARACISI (plan, 2026-10-07)

7 Ekim raporunda 3 Ekim'in üçüncü manşeti (Linux arka kapılarının e-posta
güvenlik araçlarını taklit etmesi) DÖRT GÜN SONRA yeniden manşet oldu. Defter
doğru biliyordu (`same_event` çapraz-gün True, `manset_gunu_sayisi=1`); haberi
içeri alan `_kritik3_dominans_takasi` kendi havuz süzgecini kullanıyor ve
`_manset_disi_ids`'i HİÇ çağırmıyor.

ÖLÇÜLDÜ (son 31 gün, 93 yayımlanmış manşet): **8'i (%8,6)** defterin "bu olay
zaten manşet oldu" dediği haberdi. Kapı dağılımı: `kritik3_dominans` 3,
`manset_capraz_gun_llm` 2, ilk LLM seçimi 2, `yayin_yonetmeni_takas` 1.
8 günün 7'sinde gövdede defter-temiz aday vardı (11-22 aday); yalnızca 5 Ekim
kıtlık gününde yoktu.

KÖK SEBEP: uygunluk ("bu aday manşete girebilir mi?") KATMAN BAŞINA elle
kodlanıyor — yedi kapıdan dördü defter tekrar kapısını, biri (dominans) hem
onu hem çapraz-günü uygulamıyor, biri (yönetmen) aday başına değil HAVUZ
üzerinden uyguluyor. 5 Ekim'de ÇIKIŞ tarafı merkezîleştirildi (manşet
aracısı); GİRİŞ tarafı hâlâ dağınık.

PLAN: `KRITIK3_PLAN.md` — tek uygunluk yüklemi (`_manset_uygun_mu`, aday
başına, kapılar sabit sırada), `_kritik3_yedek_bul`'un onun ince sarmalayıcısı
olması (G3 artık içeride, çağıran unutamaz), dominans ve yönetmenin yükleme
bağlanması, ilk seçimin de sınanması, yapı testleri ve kabul ölçütleri
(tekrar manşet 8 → 1, KRİTİK 3 hiç 2'ye düşmez, golden/zincir ölçümleri
birebir aynı, LLM maliyeti nötr). Üç tanımın (`same_event` /
`iliski_belirle` / `mukerrer_karari`) ayrışması AYRI adımdır (P6).

## İKİ AYNI-OLAY TANIMI KALIR (ölçüm, 2026-10-07)

Manşet yolunda iki tanım iş görüyor: `ayni_olay`→`mukerrer_karari` (çapraz-gün
eleme + manşet uygunluğu) ve `iliski_belirle` (OLAY DEFTERİ'ni kuran, yani
"bu olay kaç kez manşet oldu" sorusunu yanıtlayan tanım). Araç:
`scripts/tanim_olc.py` (yalnızca OKUR).

ÖLÇÜLDÜ (son 31 gün, ortak anahtarlı 14.600 çapraz-gün çifti): ayrışma
**%1,42** (207 çift). Defter 240 çift bağlıyor, manşet yolu 67 — defter ~4 kat
GEVŞEK. **HİÇBİRİ ÜSTÜN DEĞİL:** defter manşet yolunun kaçırdığı gerçek devam
haberlerini yakalıyor (OpenAI/DseWiki, Grindr HIV davası, AB Siber Dayanıklılık
Yasası, ChatGPT/Gmail), manşet yolu da defterin kaçırdıklarını (245 ↔ 240
milyon dolarlık kripto hırsızlığı, Claude yetkisiz erişim). Tek tanıma indirmek
İKİ YÖNDE kayıp verir — **yapılmadı**.

Gevşekliğin manşete maliyeti ölçüldü: 31 günde 33 gövde adayı defter yüzünden
manşet havuzundan düştü, 23'ü YALNIZCA defter tanımıyla, 5'i o günün en zayıf
manşetinden yüksek puanlıydı.

**DÜZELTME (aynı gün, vaka metinleri okununca):** o beşten FBI ↔ Accenture
"sahte birleşme" DEĞİLDİR. Metinler okundu: 29 Eylül FBIJobs.gov/ShinyHunters
sızması, 6 Ekim aynı olayda rolü olan Accenture yüklenicisinin görevden
alınması — AYNI ihlalin YENİ gelişmesi. Defter DOĞRU bağlıyor (kanıt kökleri
jenerik olsa da), asıl kusur `ayni_olay`ın onu AYIRMASIDIR, yani manşet yolu
bu çiftte ÇOK SIKI. İlk değerlendirme kanıt köklerine bakıp sonuca atlamıştı.

İKİ ADAY DÜZELTME REDDEDİLDİ: (a) zincir ayarındaki süzgeçler (DF %0,5 +
Türkçe ön plan) 190 bağın 69'unu düşürüyor ama 6 Ekim ölçümü bunun GERÇEK
birleşmeleri de düşürdüğünü kaydetmişti; (b) `_bitisik_gecer`'i tek tarafa
gevşetmek bağı 240→233 yapıyor ve ölçülen vakaların HİÇBİRİNİ çözmüyor.

### AYNI ADIN İKİ DİLDEKİ YAZIMI TEK KİMLİKTİR (ölçüm + düzeltme, 2026-10-07)

`_ayni_ad_iki_dilde`, 6 Ekim'deki `_varlik_sayisi` kuralının devamıdır: orada
aynı adın iki PARÇASI (Check Point), burada aynı adın iki DİLİ birleştirilir.
İKİ ŞART BİRLİKTE: ortak önek ≥4 karakter VE köklerden yalnızca BİRİ Türkçe ön
planda geçiyor (öteki İngilizce kaynak metninden gelir). İkinci şart zorunlu —
tek başına önek benzerliği gerçekten ayrı iki adı ('microsoft'/'micron')
birleştirebilirdi.

ÖLÇÜLDÜ (son 31 gün): defter bağı 240 → **235**; düşen BEŞ bağın BEŞİ DE
sahte — ABD Enerji Bakanlığı'nın üç ayrı olayı (CESER/Sandia'nın C2E2 yapay
zeka aracı, başkanlık kararnamesi kapsamında görüş toplama, küçük şebeke
finansmanı) `ad:energy,ad:enerji` ile, "Eski NSA Direktörü" ile "ABD Ulusal
Siber Direktörü" ve "CIA siber istihbaratı" `ad:director,ad:direktör` ile tek
olay sayılıyordu. 89 puanlı DOE haberi o yüzden manşet havuzundan düşmüştü;
yalnızca defter yüzünden kapanan ve günün en zayıf manşetinden yüksek puanlı
aday **5 → 4**. Kalan üçü: 09-22 `ad:gert,ad:global` (sahte), 09-16 Tajin ↔
Xinbi (tartışmalı), 09-30 FBI (28 Eylül kuralı zaten düzeltti).

KAPILAR: `dedup_golden` dört-değerli **22/28 → 23/28**, davranış 24/28 →
25/28 (yalnızca DOE vakası düzeldi); `same_event` 19/25, `mukerrer_golden`
33/32/38, `zincir_olc` süzgeçli 6 düşürme + çeşitlilik 1 vaka — hepsi birebir
aynı. Olay sayısı 475 → 477. 762 test geçiyor.

NOT: bu kural ilk ölçümde "1 gerçek + 4 sahte düşürüyor, net kayıp" diye
REDDEDİLMİŞTİ. Fark, DOE 09-08 ↔ 09-12 çiftinin metinlerinin OKUNMASIDIR:
başlıklar benzer ("Elektrik Şebekesi Güvenliği") ama biri bir yapay zeka
aracının geliştirilmesi, öteki bir kararname kapsamında görüş toplamadır —
AYRI olay. Başlığa bakıp "gerçek devam haberi" demek hataydı.

### `mukerrer_golden` YENİDEN ÖLÇÜYOR — GÖRÜNÜMLER GÖMÜLDÜ (2026-10-07)

Set yalnızca GÜN + BAŞLIK tutuyor, görünümleri `rapor_gecmis`ten okuyordu; o
dosya 30 günde döndüğü için 38 çiftin TAMAMI "geçmişten düşmüş, atlandı" diye
atlanıyordu. Yani elle etiketli referans aylarca ölçüyor sanılırken HİÇBİR ŞEY
ölçmüyordu; arıza P6 ölçümünde fark edildi. Görünümler git geçmişindeki anlık
görüntülerden geri alındı (08-24 çok bloklu bir gündür, o günün beş görünümü
yalnızca daha eski commit'lerde duruyordu) ve artık setin İÇİNDE `a`/`b`
alanlarında — `dedup_golden` ile aynı sözleşme. Alanlar rapor geçmişindeki
biçimle birebir aynıdır (paragraf 500 / full_text 400 karakter kırpık), yani
ölçüm özgün koşuyla aynı girdiyi görür.

ÖLÇÜLDÜ (şimdi → özgün koşu, 2026-08-24):
same_event **33/38** (27), dört-değerli **32/38** (22), ayni_olay **38/38**
(23 — o gün ikisinin OR'uydu). Kazanç KODDANDIR, pencereden değil: sözlük
güncel derlemden (703 görünüm) ya da ağustos derleminden (533) kurulduğunda
skor BİREBİR aynı, sözlüksüz koşuda yalnızca dört-değerli 1 puan düşüyor.
Aradaki fark marka aktör adı, coğrafi ad, `_varlik_sayisi`, çelişen yapısal
kimlik ve gövde kod adı kapısı düzeltmelerinin toplamıdır.

**38/38 BİR KALİTE KANITI DEĞİL, ÖRNEKLEM İÇİ UYUMDUR:** `ayni_olay`ın eleme
süzgeçleri tam bu 38 çifte bakılarak seçildi. Sayı REGRESYON EŞİĞİ olarak
kullanılır (`tests/test_mukerrer_golden.py`), kalite iddiası olarak değil.
Yeni ölçüm `dedup_golden` ile birlikte okunmalıdır (15/21 · 18/23 · 20/23).

SÖZLÜK GÖMÜLMEZ: DF sözlüğü güncel derlemden kurulur (`dedup_olc` da öyle
yapar) — üretimde de her gün yeniden kurulur. Bu sette pencere etkisi ölçülüp
SIFIR bulundu, ama yeni çift eklenirse yeniden ölçülmelidir.

### `dedup_golden`da GÖRÜNÜM GÖMÜLÜ — ŞEKİL VAKANIN PARÇASIDIR (2026-10-07)

Denetlendi: 23 çiftin TAMAMINDA `a`/`b` görünümü ve dört alanın hepsi var;
bu tasarımdan beri böyle (`scripts/golden_set_kur.py`: "çıktı KENDİ KENDİNE
YETERLİDİR, çünkü `haberler_ham.txt` her gün üzerine yazılır"). Ölçüm
yalnızca gömülü görünümleri okur, DF sözlüğünü güncel geçmişten kurar —
`mukerrer_golden` ile aynı sözleşme.

ŞEKİL DAĞILIMI: 12 çift kaynak↔kaynak, 8 çift kaynak↔TR, 8 çift TR↔TR
(son beşi 2026-10-07'de MANŞET KAPISININ şekli için eklendi: FBI/Accenture
YENI_GELISME — `ayni_olay` kaçırıyor; Danimarka CPR↔DTU ILISKISIZ; Linux
e-posta taklidi AYNI_GELISME — yalnızca defter kapısı tutuyor;
OpenAI/Avustralya AYNI_GELISME — üç tanım da doğru; DOE şebeke ILISKISIZ —
`_ayni_ad_iki_dilde` ile düzeltildi).
`ham` kaynaklı tarafta `tr_title`/`paragraph` BİLEREK boştur: o vakalar
ÜRETİM ÖNCESİ karşılaştırmayı (günün ham maddesi ↔ Türkçe geçmiş) yeniden
üretir ve `_dedup_body_cross_day` tam bu şekli görür. Yani eksiklik değil,
vakanın aşamasıdır.

HEPSİNİ TR↔TR YAPMAK ÖLÇÜLDÜ VE YAPILMADI: Türkçe taraf git geçmişinden geri
alınınca "İran su altyapısı ↔ CISA Minnesota" çifti etikete OTURUYOR
(ILISKISIZ → YENI_GELISME, yani dört-değerli hatalarından biri aslında ŞEKİL
ARTEFAKTIYDI) ama hâlen doğru olan iki çift BOZULUYOR (4 eyalet↔Suisun City
YENI→AYNI, Cisco ASA/FTD AYNI→YENI). Net kayıp.

BİLİNEN BOŞLUK: P3'ten sonra manşet kapısı (`_manset_uygun_mu`) TR↔TR şeklini
kullanıyor ve o şekil 23 vakanın yalnızca 3'ünde temsil ediliyor. Yeni vaka
eklenirken TR↔TR şekline öncelik verilmelidir. Dağılım
`tests/test_dedup_golden.py::test_gorunum_sekli_dagilimi_sabit` ile
sabitlendi — yeni vaka testi güncellemeye zorlar, şekil sessizce kaymaz.

### `ayni_olay` GEREKÇENİN ÖN EKİNE GÖRE YÖNLENDİRİR (ölçüm, 2026-10-07)

FBI/Accenture çiftini neden ayırdığı incelendi. `same_event` onu
`actor:shinyhunters+kimlik:bürosu,soruştur+topic=0.14` ile BİRLEŞTİRİYOR;
`ayni_olay` ise gerekçenin ÖN EKİNE bakıp süzgeç seçiyor. Ön ek `actor:`
olduğu için süzgeç (5) devreye giriyor ve aktör eşleşmesinden
`AKTOR_KONU_MIN` (0,25) konu desteği istiyor — konu 0,145, dolayısıyla False.
Gerekçenin `+kimlik:bürosu,soruştur` yarısı, ki onu DF sözlüğüyle yargılayacak
süzgeç (3) vardır, HİÇ OKUNMUYOR. Yani kusur eşikte değil YÖNLENDİRMEDE:
bileşik gerekçe yalnızca ilk bileşenine göre, en sıkı kapıda yargılanıyor.

YENİDEN YÖNLENDİRME ÇÖZÜM DEĞİL (ölçüldü, son 31 gün): bileşik
`actor:+kimlik:` gerekçeli çift yalnızca **5** tane; `ayni_olay` bunların
4'ünü ayırıyor ve **3 ayırma DOĞRU** — Trump Mobile ↔ ShinyHunters
(`kimlik:killsec`, 3 Ekim'in sayfa şablonu artefaktı), FBI/Accenture ↔ Rey'in
Ürdün'de yakalanması, Hollanda yakalaması ↔ teslim çağrısı. Süzgeç (3)'e
yönlendirmek 1 vakayı düzeltip 3'ünü bozardı.

DAHA SERTİ: 3. vaka (FBI/Accenture ↔ Rey yakalaması, ayırma DOĞRU) ile
4. vaka (FBI/Accenture ↔ FBI personel ihlali, ayırma YANLIŞ) her
deterministik sinyalde AYNIDIR — aynı aktör, aynı ortak adlar
(`bürosu`/`soruştur`), aynı konu örtüşmesi (0,14). Hiçbir eşik ya da
yönlendirme değişikliği ikisini ayıramaz; bu, deterministik tanımın ÇÖZÜNÜRLÜK
SINIRIDIR.

Boru hattının ikinci şansı VAR: çift LLM hakemine taşınıyor
(`aday_benzerligi` 5,81 · `ADAY_BENZERLIK_MIN` 0,55 · aday sayısı 1), yani
deterministik ayırma son söz değildir. Vaka `dedup_golden`da bilinçli olarak
BAŞARISIZ durur — çözünürlük sınırını ölçmeye devam etsin.

### HAKEM KARARI ÖLÇÜLEBİLİR HALE GETİRİLDİ — `scripts/hakem_olc.py` (2026-10-07)

Deterministik tanımın çözünürlük sınırına takılan çiftlerde karar LLM
hakemine kalıyor ama **hakemin ne dediği bugüne dek hiç ölçülmedi**. Betik
ÜRETİM YOLUNU çağırır (`main.HaberSistemi._mukerrer_llm_hakem`) — prompt,
parti boyutu, önbellek ve yanıt ayrıştırması üretimdekiyle aynıdır; kopya
prompt KURMAZ.

KAPSAM üretimden türetilir: hakeme yalnızca `llm_adaylari`nın taşıdıkları
(ortak aday anahtarı + `ADAY_BENZERLIK_MIN`) sorulur. Varsayılan kapsam
KARARSIZ çiftlerdir — `ayni_olay` ile etiket ayrışıyor: 28 golden çiftin
**12'si** (İran su altyapısı, Patch Tuesday, Kimwolf, Delta Wi-Fi, SIM,
Mozilla GPG, Gunra, CEVA, DeadLock, Suisun City ve iki yeni TR↔TR vakası:
FBI/Accenture ile Linux e-posta taklidi). `--hepsi` 21 çifte çıkar ve
kontrol grubunu ekler (etiketi ILISKISIZ olanlarda hakem SAHTE BİRLEŞTİRME
yapıyor mu). 7 çift hakeme HİÇ ULAŞMAZ ve betik bunu yazar (ör. Deepfake
sertifika çiftinin ortak aday anahtarı yok).

MALİYET: 12 çift tek partiye sığar (`MUKERRER_HAKEM_BATCH`=12), yani
varsayılan kapsam **1 çağrı**, `--hepsi` 2 çağrı.

ANAHTARSIZ ORTAMDA ÖLÇÜM YAPILAMAZ ve betik bunu söyler: anahtar yoksa
çıkış kodu 2 ile DURUR, sonuç uydurmaz. Bu geliştirme ortamında
`GEMINI_API_KEY` yok ve `generativelanguage.googleapis.com` 403 veriyor
(`pencere_olc.py`'deki egress duvarının aynısı), dolayısıyla **FBI/Accenture
çiftine hakemin ne dediği HENÜZ ÖLÇÜLMEDİ** — anahtarlı bir koşuda
`python scripts/hakem_olc.py --vaka "FBI ihlali"` ile ölçülecek.

`--kuru` LLM'i çağırmadan boru hattını sınar (sahte yanıt) ve çıktısını
"KARAR DEĞİLDİR" diye işaretler; anahtar harcamadan betiğin kendisini
doğrulamak içindir. Sahte yanıt çift numarasını İSTEMDEN okur: ilk sürüm her
parti için 1..n üretiyordu ve üretim numaraları GLOBAL olduğu için ikinci
parti yanıtsız görünüyordu — sahte yanıt da üretimin sözleşmesine uymalı,
yoksa kuru koşu olmayan bir hata gösterir.

## 8 EKİM: İKİ BULGU — BİRİ ARIZA, BİRİ BENİM OKUMA HATAM (ölçüm, 2026-10-08)

Rapor mekanik olarak temizdi (28 haber, değişmez ihlali 0, rapor-içi ve
çapraz-gün kaçağı 0, tarih düzeltmesi 0) ama manşet 90 / 80 / **97** kapandı.

**(A) SIRA DOĞRUYDU, KAYIT EKSİKTİ — DÜZELTME BENDE.** "Sıralama uygulanmamış"
dedim; yanlıştı. `_kritik3_sirala` sırayı ETKİN öncelikle (`_kat_oncelik`)
dizer ve 97 puanlı haber (Google alan adı sertifikaları) `apt_dogrulanmadi=1`
taşıyor — doğrulanmamış `nation_state_apt` iddiası önceliğini 10'dan 4'e
kaybeder, dolayısıyla ÜÇÜNCÜ sıra kuralın kendisidir. Hatanın kaynağı:
`kalite_denetim.jsonl`'daki `manset_sirasi` yalnızca puan tutuyordu ve ben
kategoriyi ARŞİVDEN okuyup yeniden hesapladım — arşiv atıf bayrağını TAŞIMAZ.
Kayıt artık `kat`, `oncelik` (etkin) ve `apt_dogrulanmadi` da yazıyor; sıra
kendini açıklıyor. Regresyon: `test_manset_sirasi_kaydi_onceligi_de_yazar`.
Davranış DEĞİŞMEDİ — yalnızca gözlemlenebilirlik.

**(B) RAPORLAYAN TARAFIN ADI OLAY KİMLİĞİ DEĞİLDİR.** Günün BİRİNCİ manşeti
olay defterinde `ortak=ad:center,ad:unit topic=0.11` ile — Palo Alto **Unit
42**, yani raporlayan taraf — Kubernetes yetki yapılandırmaları, CL-CRI-1171
ve İran/Irak haberleriyle TEK olay sayılıyordu (küme 5 gün, 1 manşet günü) ve
"bu olay zaten manşet oldu" bayrağı alıyordu. Aynı mekanizma 95 puanlı Hafnium
ödül haberini de yönetmen kapısında düşürdü ("olay son 30 günde 1 kez manşet
oldu"), bu yüzden üçüncü manşet 80'de kaldı: gövdede 95/91/91/87/85 puanlı beş
UYGUN aday vardı ve `manset_puan_tersinelik` (eşik 10, fark 15) ateşlenmedi —
çünkü havuzu `_manset_disi_ids`'in `haric` kümesiyle süzüyor ve o küme aynı
sahte bayrağı taşıyordu. Tek sahte birleşme hem #1'i kirletti hem #3'ü zayıf
bıraktı (6 Ekim Danimarka vakasının aynı deseni).

ÇARE — JENERİK ORTAK AD (`_MANSIZ_AD`'a eklendi): `unit`, `center`, `centre`,
`manageme`, `manager`, `access`, `educatio`, `global`, `enterpri`, `director`,
`direktör`, `city`. Özel ad sezgisi Başlık Düzeni metinde bunları özel ad
sanıyor, DF sözlüğü de yakalayamıyor (derlemde nadir geçtikleri için "ayırt
edici" görünürler — 6 Ekim'deki `danimark`/`denmark` dersinin aynısı: eşikle
çözülmez, kural KATEGORİK olmalı).

ÖLÇÜLDÜ (son 31 gün, önce → sonra):
- defter bağı **226 → 210**; düşen 16 bağın **16'sı da sahte** (elle okundu):
  Web3 ↔ Kubernetes/CL-CRI-1171/İran-Irak, AWS AgentCore ↔ aynı küme, CISA
  bülteni ↔ Check Point (`manageme`), F5 BIG-IP ↔ SolarWinds Access Rights
  Manager, Fortra BoKS ↔ ikisi, Transluce araştırması ↔ OpenAI/SEC erişimi
  (`educatio`), Birleşik Krallık polis verileri ↔ Londra'da mülk yönetimi
  (`city`), Orta Doğu üretim tesisi ↔ NightEagle (`global`), ayrık CVE'li üç
  Check Point bülteni.
- tanım ayrışması %1,42 → **%1,12**; defterin tek başına bağladığı çift
  190 → 159; olay sayısı 496 → **504**
- 8 Ekim #1: `manset_gunu_sayisi` 1 → **0** (sahte bayrak kalktı)
- yayımlanmış manşette defter tekrarı 5 → 5 AMA BİLEŞİM DEĞİŞTİ: 8 Ekim sahte
  bayrağı düştü, 28 Eylül Birleşik Krallık polis verileri GERÇEK tekrar olarak
  ortaya çıktı (21 Eylül manşetiyle `ad:dyson,ad:guardian,ad:london
  topic=0.54`) — daha önce `city` çöp kümesinin içinde saklıydı. Sayı aynı,
  kayıt daha doğru.
- KAPILAR BİREBİR AYNI: `dedup_golden` 19/25 · 23/28 · 25/28,
  `mukerrer_golden` 33/32/38, `zincir_olc` süzgeçli 8 düşürme + çeşitlilik
  1 vaka, kabul ölçümü 6 ret / 5 takas / 1 yerinde / manşet sayısı bozulan
  gün 0. 765 test geçiyor.

KURUM ADI SÖZCÜKLERİ BİLEREK DIŞARIDA: `bürosu`, `investig`, `soruştur`
(Federal Soruşturma Bürosu), `meclisi`, `temsilci`, `hazine`, `yasası`
eklenince 8 bağ daha düşüyor ama aralarında FBI ihlali ↔ Accenture
yüklenicisi çifti VAR ve o birleşme GERÇEK (bkz. `dedup_golden`). Ölçüm:
Tier A 210 bağ, Tier B 202 — fazladan 8 bağın biri elle etiketli gerçek
vakayı kaybettiriyor. Regresyon:
`test_kurum_adi_sozcukleri_jenerik_listede_degildir`.

NOT — HAFNIUM VAKASI KANITLANMADI: üretim defterin sorgusunu ÜRETİM
görünümüyle yapıyor (tr_title + paragraf + İngilizce başlık + 2500 karakter
gövde), saklanan görünüm ise kırpık; o yüzden yönetmenin id 64'ü düşürme
kararı çevrimdışı yeniden ÜRETİLEMEDİ. Mekanizma artık kapalı ama bu TEK
vakanın düzeldiği ölçülmedi — ölçülmesi için kaynak gövdesinin saklanması
gerekir (aynı sınır `kucuk_model_olc` ölçümünde de kayıtlıdır).


### ÖLÇÜMÜN İKİ BOŞLUĞU KAPATILDI (2026-10-08)

**KAYNAK GÖVDE DEPOSU — `data/kaynak_govde.jsonl`.** Üretim hattı her koşuda
o günün kaynak gövdelerini (kayıt başına 2000 karakter) ayrı bir depoya
yazıyor; tavan GÜN cinsinden ve `rapor_gecmis` ile hizalı (30 gün), böylece
replay iki kaynağı aynı pencerede görür. Satır cinsinden tavan yanlış olurdu:
kalabalık bir gün tek başına pencereyi yer. Gövdeyi `skorlama_log`a eklemek
o dosyayı ~12 MB'a çıkarır ve her koşuda TAMAMI yeniden yazılır — arşivdeki
"boyut sorun değil, YAZIM sorundu" dersinin aynısı, bu yüzden AYRI dosya.
Aynı gün yeniden üretimde o günün satırları çoğalmaz; yazım hatası raporu
DÜŞÜRMEZ (skorlama logunun sözleşmesi). Regresyon:
`tests/test_kaynak_govde.py`. BUNUNLA ÖLÇÜLEBİLİR HALE GELEN İKİ ŞEY:
Hafnium sınıfı kararların çevrimdışı yeniden üretimi ve küçük model
denemesinin gövdeli yeniden ölçümü — ikisi de "veri birikmesini bekler",
depo 2026-10-08'de boştur.

**HAKEM ÖLÇÜMÜ ANAHTARIN BULUNDUĞU YERDE KOŞAR.** `scripts/hakem_olc.py`
hazırdı ama bu ortamda anahtar yok ve egress 403 veriyor. Yeni iş akışı
`.github/workflows/hakem_olc.yml` (`workflow_dispatch`) betiği üretimin
kendi sırlarıyla koşturur: `vaka` girdisi varsayılan "FBI ihlali", `hepsi`
onay kutusu kontrol grubunu ekler. Rapor üretmez, commit'lemez, veri
dosyalarına dokunmaz; maliyet 1-2 LLM çağrısı. Sonuç Actions logunda
görünür — oradan okunup buraya kayda geçirilmelidir.
## İKİ MANŞET KAÇAĞI + ZAMAN AŞIMI (ölçüm + düzeltme, 2026-11-06)

**ZAMAN AŞIMI.** 6 Kasım'da üç slotun üçü de raporu BİTİRDİ ama 25 dakikalık
`timeout-minutes` sınırına commit'ten 3 saniye önce takıldı; hiçbir şey push
edilmediği için her slot sıfırdan çekip LLM hattını yeniden ödedi (günün
maliyeti ×3, rapor yok). Koşu süresi son 30 günde 8-23,5 dk arasında ve
artıyordu. Sınır 50 dk; "çöktüyse issue aç" adımı `cancelled()` durumunda da
çalışıyor (zaman aşımı işi `cancelled` yapar, `failure()` görmüyordu).
Başlık-Kısaltma bütçesi 256 → 2048 (başlık başına 3-4 kesilme tekrarı
yapıyordu; koşunun 74 çağrısına 34 tekrar ekleniyordu), Kritik3-Uzunluk
2048 → 4096.

**(A) STABLECOIN İHRAÇÇISI OLAY KİMLİĞİ DEĞİLDİR.** 30 Ekim'de 6,3 milyar
dolarlık Binance soygunu (100) defterde 1 Ekim'in Bitget manşetiyle
`ortak=ad:circle,ad:tether topic=0.11` üzerinden AYNI_GELISME sayıldı (iki
borsanın gövdesinde de fonları donduran Tether/Circle geçiyor), "zaten
manşet oldu" diye manşete kapandı; auditor "Binance daha önemli" dediği halde
yerine 93 puanlı Belçika haberi girdi. `circle`/`tether` `_MANSIZ_AD`'a
eklendi (raporlayan taraf — Unit 42 — dersinin aynısı). Koşu çevrimdışı
yeniden oynatıldı: Binance artık uygun. Kapılar birebir aynı, saklı
görünümlerle defter bağı 128 → 128 (sinyal yalnızca gövdede).

**(B) MANŞET ÇAPRAZ-GÜN LLM İŞARETİ KANITLA SINANIR**
(`olay_iliski.capraz_gun_kaniti`). 5 Kasım'da Fransa Ulusal Kan Hizmeti'ne
soğutma saldırısı (99) "son günlerin tekrarı" denip manşetten çıkarıldı ve
kalıcı yasak aldı; dokuz geçmiş soğutma haberinin hiçbiriyle ortak kimlik
yok, iki tanım da FARKLI diyor — kampanyanın YENİ KURBANIYDI ve promptun
kendisi "yeni kurban → YENİ haber" der. Prompt artık eşleşen geçmiş kaydı
(`gecmis`) ve ortak özel adı (`ortak`) istiyor; işaret yalnızca (1) iki
ölçülmüş tanımdan biri bağlıyorsa ya da (2) bildirilen ad iki haberin
paragraf/gövdesinde de cümle ortasında büyük harfle geçiyorsa kabul edilir
(ülke, jenerik kurum sözcüğü, aktör adı sayılmaz). Reddedilen işaret
`capraz_gun_kanit_siniri` katmanıyla ize yazılır. ÖLÇÜLDÜ (son 3 ayın
ölçülebilen 7 işareti): deterministik kanıt 4'ünde var; kalan 3'ün 2'si
gerçekten yanlıştı (bu vaka, 24 Eylül CISA kılavuzu), biri doğruydu
(29 Eylül OpenAI/Avustralya) ve (2) yolu onu 'Medicare' ile korur. Gövde
katmanı aynı promptu kullanır, yalnızca id okur (`parse_cross_day_dupes` iki
biçimi de ayrıştırır). Maliyet nötr. Regresyon: `tests/test_capraz_gun_kanit.py`.

**GÖZLENEN → DÜZELTİLDİ:** "Dayanaksız mükerrer elemesi" 30 Ekim'de Binance
ID 41'i eşi raporda dururken geri almıştı — bkz. aşağıdaki geri alma bölümü.

### GENEL DENETİM — RAPOR KAYBINA KARŞI ÜÇ ÖNLEM (2026-11-06)
- **SÜRE BEKÇİSİ** (`main.sure_doldu_mu`): koşu 33. dakikayı geçerse
  kozmetik onarımlar (başlık kısaltma, gövde paragraf uzatma, resmi dil,
  sosyal çeviri), 38. dakikayı geçerse manşet paragraf uzatması ATLANIR.
  Seçim/mükerrer/manşet katmanları hiçbir zaman atlanmaz. Atlananlar ve
  koşu süresi `kalite_denetim.jsonl`'a (`atlanan_onarimlar`,
  `kosu_dakika`) yazılır — süre eğilimi artık kayıttan izlenir. Eşikler
  ortam değişkeniyle ayarlanabilir; test, eşiğin iş akışı sınırının en az
  10 dk altında kaldığını sabitler.
- **RAPOR DİSKTEYSE DÜŞMEZ** (`_rapor_sonrasi_adim`): HTML yazıldıktan sonraki
  geçmiş/arşiv/temizlik adımlarından biri istisna atarsa eskiden süreç
  çöküyor, push adımı atlanıyor ve hazır rapor kayboluyordu. Artık her adım
  yalıtılır, hata Actions'ta `::warning` olarak görünür. Yapı testi bu
  adımların doğrudan çağrılmasını yasaklar.
- **ÖNBELLEK TAŞMASI** (`olay_iliski._ONBELLEK_SINIRI` 4096 → 50000): ~800
  geçmiş görünüm × çıkarım türleri sınırı aşıyor, önbellek bir koşuda 45 kez
  tamamen silinip baştan doluyordu. Ölçüldü: defter kurulumu 20,2 → 9,1 sn,
  32 adayın manşet sorgusu 37,8 → 6,5 sn (üretimde manşet sorgusu koşu başına
  birkaç kez ~95 adayla yapılır). Sosyal çeviri bütçesi 2048 → 4096 (her
  koşuda kesilip ikinci çağrıya düşüyordu).
- HAKEM ÇİFT SAYISI BÜYÜMÜYOR (ölçüldü, aynı gün): çapraz-gün hakemi 30 Ekim
  281, 5 Kasım 221, 6 Kasım 238 kararsız çift sordu (+ rapor içi 41-53);
  koşu başına 26-34 çağrı, 4-7 olumlu karar. Geçmiş penceresi 30 gün ve aday
  başına komşu sayısı (`ADAY_UST_SINIR`) sabit olduğundan sayı havuz
  büyüklüğüyle oynar, zamanla birikmez. Önceki "açık risk" notu yanlıştı;
  dokunulmadı.

### "DAYANAKSIZ MÜKERRER" GERİ ALMASI GERÇEK TEKRARLARI GERİ GETİRİYORDU (2026-11-06)
`_son_grup_bosalmasi` mükerrer diye elenen haberi yalnızca `ayni_olay`
ile sınayıp geri alıyordu; eleyen katmanlar ise defter, `mukerrer_karari` ya
da LLM hakemiyle karar vermişti. Tanımlar ayrışınca kazanan hep "geri al"
oluyordu: koşu başına **8-19 haber** geri alındı (30 Ekim 17, 5 Kasım 8,
6 Kasım 19). Gerçek tekrarlar rapora döndü: 5 Kasım'da Binance soygununun
beşinci gün tekrarı (98) ve önceki günün cPGuard/OpsShield olayı; 30 Ekim'de
LLM hakeminin "ID 62 ile aynı olay" dediği Binance ID 41, eşi raporda
dururken geri alındı ve rapor soygunu iki kez taşıdı.
ÇARE: (1) önce ÇAPA KAYDI (`_mukerrer_capa_zinciri`) — eleyen katmanın adını
verdiği eş raporda duruyorsa eleme dayanaklıdır; (2) dayanak = ölçülmüş üç
tanımdan biri (`ayni_olay`, `mukerrer_karari`, defter `AYNI_GELISME`).
`same_event` BİLEREK dışarıda (mukerrer_golden'da 5 sahte pozitif):
NIKKE↔OpsShield, Chrome 157↔156 gibi gerçekten ayrı olayları bağlıyordu ve o
elemeleri geri almak katmanın asıl işidir.
ÖLÇÜLDÜ (koşu günlükleriyle çevrimdışı): 5 Kasım 8 → 5 geri alma (Binance,
OpsShield, sahte yükleyici kampanyası dışarıda; NIKKE, Chrome 157, Xen,
WordPress geri dönüyor); 30 Ekim 17 → 11 (Binance ikinci kopyası, PHP2Shell,
ABD iflas mahkemeleri↔BAE Systems dışarıda). BEDEL: 30 Ekim'de eski kuralın
zaten elediği 2-3 düşük puanlı haber (60-82: NIST yapay zekâ ajanları ↔ NIST
su sektörü, ABD yerel seçim siteleri) defterin şüpheli AYNI_GELISME bağı
yüzünden dışarıda kalıyor. Regresyon: `tests/test_son_grup_bosalmasi.py`.

### GÜNLÜK TAM KOŞU SINIRI (kullanıcı kararı, 2026-11-07)
6 Kasım'da kaydedilemeyen üç koşu + başarılı yedek = dört tam ücretli koşu
(~3 $). Günde 6 tetik slotu var (cron-job.org `repository_dispatch` 09/10/11
UTC + GitHub `schedule` yedeği, saatlerce gecikmeli). Artık bir günde en
fazla **2** tam koşu: `scripts/kosu_sayaci.py` sayacı (`data/tam_kosu_sayaci.json`)
ANA İŞTEN ÖNCE push eder — zaman aşımında sondaki commit adımı koşmadığı için
sona yazılan sayaç kaybolurdu. Başarılı rapor varsa koşu sayılmaz (main.py
zaten erken çıkar). Sınır dolunca adım hata verir, ana iş koşmaz, issue adımı
haber verir; BEDELİ: iki deneme de düşerse o gün otomatik rapor çıkmaz —
manuel tetik muaftır. Regresyon: `tests/test_kosu_sayaci.py`.

### TEKRAR MANŞET "GÜNCELLEME" ETİKETİ + HAFTALIK ÖZET FİLTRESİ (kullanıcı kararı, 2026-11-08)
8 Kasım (pazar, 8 aday) raporu 3 haberdi ve üç manşetin üçü de tekrardı:
Crédit Mutuel Arkéa'nın 133 milyon dolarlık soygunu 5 Kasım'da gövdedeydi,
ARTEX 25 Ekim manşetinin devamıydı, üçüncüsü Help Net "Week in review"
özetiydi (soğutma kampanyası, 6-7 Kasım manşeti). Sistem üçünü de tekrar diye
işaretledi; zafiyet son çare adayı SonicWall da tekrardı; KRİTİK 3 ikiye
düşmediği için hepsi yerinde kaldı. Sayaç doğru çalıştı (1/2, sonraki iki
slot 20 sn'de çıktı).
- **GÜNCELLEME ETİKETİ** (`_guncelleme_isaretle`, seçenek a): tekrar olduğu
  bilinip temiz yedek bulunamadığı için yerinde bırakılan manşet raporda
  "🔄 GÜNCELLEME — bu olay son günlerde raporlandı" etiketiyle çıkar.
  İşaret noktaları: manşet çapraz-gün LLM, son kapının ÇAPRAZ-GÜN kararı
  (rapor-içi kopya güncelleme sayılmaz), Pass 4'te "manşet oldu" kapısının
  3 garantisi için uygulanmadığı adaylar. Render YALNIZCA son manşette kalan
  işaretlileri etiketler. Etiket başlık div'inin DIŞINDADIR (arşiv yazımı
  `top3-card-title` metnini okur). İz katmanı `manset_guncelleme_etiketi`.
  **İKİ AYRI ETİKET** (kullanıcı kararı, 2026-11-08): "↩️ TEKRAR — daha önce
  raporlandı" (yeni olgu yok) ve "🔄 GELİŞME — daha önce raporlanan olayda
  yeni gelişme". Tür `_guncelleme_turleri`'nde belirlenir: önce
  deterministik `mukerrer_karari` (TAM_MUKERRER → tekrar, GELISME → gelişme;
  kalite denetiminin tanımı), yoksa işaretleyen katmanın ipucu (çapraz-gün
  LLM → tekrar, son kapı "gelişme" → gelişme), o da yoksa gelişme. 8 Kasım
  yeniden oynatması: Crédit Mutuel Arkéa ve ARTEX → GELİŞME, haftalık özet →
  TEKRAR. Ek LLM çağrısı yok.
- **HAFTALIK ÖZETLER HABERE GİRMEZ** (`FEED_BASLIK_GURULTU_ONEKLERI`): "Week
  in review", "Weekly Recap" (baştaki emoji atılarak), "Weekly Roundup" —
  feed aşamasında, LLM maliyetinden ÖNCE elenir. Ölçüldü (64 gün): 25 kayıt,
  84-97 puanla gövdeye girenler vardı; geçmiş başlıklarda yanlış eşleşme 0.
  Patch Tuesday özetleri bilerek dışarıda (gerçek ayın yama haberi).
Regresyon: `tests/test_feed_gurultu.py`, `tests/test_zafiyet_son_care.py`.

### UNVAN/GÜN ADI KİMLİK DEĞİL + OTOMATİK TETİK SAAT PENCERESİ (2026-11-10)
- 10 Kasım: İtalya Dışişleri Bakanı Tajani'nin verilerinin sızması (93,
  Meloni Rus yanlısı hackerları suçladı) "olay 2 kez manşet oldu — eşleşen:
  26 Ekim Japonya PHP / yapay zeka simülasyonu" denip manşete kapandı; ortak
  yan yalnızca "Bakanı/Minister" unvanıydı. Unvanlar (`minister`, `bakanı`,
  `başbakan`, `presiden`…) ve gün adları (`friday`, `monday`…) `_MANSIZ_AD`'a
  eklendi. ÖLÇÜLDÜ (son 31 gün): defter bağı 10 azaldı, 10'u da sahte
  (Moldova↔Polonya Pegasus, CISA kampanyası↔İngiltere pilotları `monday`,
  Florida↔Burger King Japonya `thursday`…); sahte "zaten manşet" 6 → 5;
  `dedup_golden` 25/28, `mukerrer_golden` 33/32/38, `zincir_olc` 0 düşürme —
  birebir aynı. Üretim kümesi çevrimdışı birebir üretilemedi (saklı görünümle
  eşleşme yok), ama kanıt kökleri logda yazılı ve artık kimlik sayılmıyor.
- GitHub `schedule` yedeği 12 saat gecikip TR 00:14'te koştu ve 10 Kasım
  raporunu gece yarısı üretti; gündüz slotları "rapor var" deyip atladı.
  `daily.yml` "Saat penceresi" adımı: otomatik tetik yalnızca TR 09:00-20:59
  arasında koşar (manuel muaf). Pencere dışı koşu sayaç ARTIRMAZ, issue AÇMAZ.
- 12 Kasım: Polonya ePUAP kapatması (99, günün en yüksek puanı) yalnızca
  `ad:digital,ad:dijital` ("Dijital İşler Bakanlığı" ↔ "Polis Dijital
  Servisi") ortaklığıyla 28 Ekim Birleşik Krallık polis tedarikçileri
  manşetine bağlandı; yönetmen takası reddedildi, haber gövdede kaldı
  (manşet 92/85/93). `digital`/`dijital` `_MANSIZ_AD`'a eklendi. Gövde
  deposuyla yeniden oynatıldı: YENI_GELISME → ILISKISIZ. Saklı görünümlü
  ölçümler (`kimlik_olc`, `defter_olc`, `dedup_golden`, `mukerrer_golden`,
  `zincir_olc`) birebir aynı — sinyal yalnızca gövdede.
- 13 Kasım: Unit 42'nin Cairn/otonom yapay zekâ kampanyası (94) iki kopyasıyla
  da rapordan düştü. Çapraz-gün katmanı onu 16 Ekim'in Linux casusluk
  haberine `ortak=ad:malwaret,kod:malwarethreat topic=0.11` ile bağladı —
  ortak olan tek şey Unit 42 sayfa şablonundaki "Categories:MalwareThreat
  Research". Kusur sayımdaydı: `ad:` kökü 8 karaktere kırpılır, `kod:` tam
  kalır; 8 karakterden uzun TEK sözcük İKİ kimlik sayılıyordu (3 Ekim
  `killsec` düzeltmesi yalnızca kısa adlarda çalışıyordu). `_belirtecler`
  ikisini tek belirteç sayar (`_ayirt_edici_sayisi` + `_varlik_sayisi`).
  ÖLÇÜLDÜ: `kimlik_olc` birleşme 127 → 124, `defter_olc` olay 612 → 615 (Falcon
  C2 ↔ UK Biobank ↔ BUGSTER sahte kümesi çözüldü); `dedup_golden`,
  `mukerrer_golden`, `zincir_olc` birebir aynı. Aynı gün tersinelik katmanı
  gövdeye inen manşeti `remaining` de taşırken ikinci kez yazıyordu (değişmez
  denetimi yakalamıştı) — düzeltildi.

### YAMALANMIŞ ZAFİYET BAŞKA KATEGORİ KILIĞINDA MANŞETE ÇIKAMAZ (2026-11-20)
20 Kasım'da WinGet moderasyon aracındaki yamalanmış, istismar kanıtı olmayan
açık `tedarik_zinciri` etiketiyle 94 puan alıp ikinci manşet oldu; "zafiyet
KRİTİK 3'e giremez" kuralı kategoriye baktığı için devre dışı kaldı. Yönetmen
onu Cold Relic ile değiştirdi, Cold Relic 18 Kasım tekrarı olarak düştü ve
WinGet geri döndü. `_enforce_apt_attribution` artık girişte (başlık + ilk 150
sözcük) hem yama hem varsayım ("could have ...") ifadesi taşıyan ve gerçek
olay izi (istismar, ihlal, kurban) OLMAYAN haberi `zafiyet_rutin`e indirir
(`_yamali_varsayimsal_zafiyet`). ÖLÇÜLDÜ (gövde deposu, 2.129 kayıt): kural 6
kayda uyuyor, 5'i zaten zafiyet, tek istisna WinGet. Daha geniş "zafiyet
sözcüğü var, saldırı sözcüğü yok" kuralı 73 kayda uyup politika/yapay zekâ
haberlerini yakaladı — reddedildi. Arşivdeki manşet taraması (264 manşet,
23 Ağu → 20 Kas) aynı sınıftan 2 olası vaka daha gösteriyor (11 Eki Chromium
typosquatting, 30 Ağu Claude Code); ikisinin gövdesi depoda olmadığı için
kurala uyup uymadıkları ölçülemedi. Regresyon: `tests/test_yamali_zafiyet.py`.

### AYNI GÜN YENİDEN ÜRETİMDE ARŞİV YAYIMLANAN RAPORU TAŞIR (2026-11-23)
23 Kasım'da 09:13 koşusu 6 haber üretti, taban 7 olduğu için (havuz 16)
başarısız sayıldı; 10:00 koşusu raporu yeniden üretip yayımladı (havuz 12,
taban 5). `save_summary_to_archive` "bugünün bloğu zaten var" deyip ikinci
koşuyu ATLIYORDU: yayımlanan 6 haberin yalnızca 1'i arşivdeydi, manşetteki
Kirsten Davies haberi hiç yoktu. ÖLÇÜLDÜ (son 30 günün raporları ↔ arşiv):
ayrışan tek gün 23 Kasım (9 Kasım'ın iki koşusu aynı rapordu).
ÇARE `_arsiv_gun_blogunu_degistir`: bugünün SON bloğu yenisiyle değişir,
eski günler birebir korunur. Etiket depoları (`retro_etiket`,
`kurban_etiket`) KONUMLA anahtarlandığı için o bloğun anahtarları silinir —
yoksa `|2` Cleverbridge etiketi yeni koşuda GL.iNet'e yapışırdı.
`guvenli_yaz`'ın budama kapısı GEVŞEMEDİ: `izinli_dusus` yalnızca eski
bloğun kayıt sayısı kadar açılır. Daha kötü rapor diske hiç yazılmadığı
için (`DİSKE YAZILMADI, iyi sürüm korunuyor`) arşive de ulaşmaz. Reset
prosedüründeki arşiv bloğu cerrahisi artık zorunlu değil, zararsızdır.
23 Kasım bloğu yayımlanan raporla değiştirildi (manşet/kategori/puan
ikinci koşunun skorlama kaydından); o 6 kaydın `» sonradan`/`» kurban`
etiketi YOK, `retro_etiket parti/yaz` ile doldurulmalıdır.
Regresyon: `tests/test_arsiv_gun_degistir.py`.

### SON KAPI HAKEMİNİN MANŞET İŞARETİ DE KANITLA SINANIR (2026-11-24)
24 Kasım'da günün en yüksek puanlı haberi — Bulgaristan'da beş yıl fark
edilmeyen hükümet casusluğu (96) — son mükerrer kapısındaki LLM hakemince
"Infoblox tedarik zinciri ve SharePoint veri ihlali" ile aynı olay sayılıp
manşetten düştü ve kalıcı yasak aldı; metinde ikisi de geçmiyor. 6 Kasım
kanıt kuralı (`capraz_gun_kaniti`) yalnızca manşet çapraz-gün katmanında
çalışıyordu. Artık son kapı hakeminin MANŞET işareti de sınanır; hakemin
olay tanımı `ortak` yerine kullanılır. Gövde kararları ÖLÇÜLMEDİ, eski
davranışta kalır. `_KANIT_JENERIK`'e ay adları ve işletim sistemi adları
eklendi (olay tanımındaki 'kasım' 64, 'android' 23 ilgisiz haberle kanıt
üretiyordu).
ÖLÇÜLDÜ (gövde deposu olan 12 manşet işareti, 26 Eki → 24 Kas, herhangi bir
geçmiş eşe karşı — üretim yalnızca hakemin eşine bakar, daha sıkıdır):
7 kabul (OpenAI ajanları, Sırbistan/Pegasus, CyberStrikeAI, Binance,
10 Kas soğutma, Equinor, Cold Relic — hepsi gerçek tekrar), 5 ret:
Bulgaristan ve 22 Kas BADBOX (öncesinde hiç raporlanmamıştı — iki hatalı
işaret düzelir) + üç soğutma kampanyası haberi (4 Kas SentinelOne
değerlendirmesi, 6 Kas ABD uyarısı, 17 Kas Copeland açıkları) — bunlar artık
manşette kalabilir; kampanya tekrarını defter `MANSET_TEKRAR_SINIRI` ile
tutmaya devam eder. `dedup_golden`'ın hakem yoluna düşen 5 gerçek çapraz-gün
mükerrerinin 5'i de kanıttan geçiyor (Mozilla GPG `llm_kanit:mozilla`,
Gunra/CEVA/DeadLock/Linux e-posta `deterministik:defter`).
Regresyon: `tests/test_son_kapi_hakem_kanit.py`.

### İNCE GÜNDE TEKRAR DENEME ARZ GETİRMEZ — İNCE BANT TABANI (2026-11-30)
30 Kasım'da 09:10 koşusu 7 haber üretti (taze havuz 17 → taban 8), başarısız
sayıldı; 10:05 koşusu da 7 haber üretti, gün yine "başarısız" kaldı. İkinci
koşu Kontrol 2 yüzünden AYNI ham dosyayı kullanır — arz değişmez, yalnızca
LLM yeniden zar atar. ÖLÇÜLDÜ (kayıtlı dört tekrar deneme, aday sayısı iki
koşuda birebir aynı): 09-14 3→4, 09-28 3→5, 11-23 6→6, 11-30 7→7. Kazanç
0-2 haber, bedel tam bir koşu. Son 30 günün yayımlanmış raporlarında taze
havuzu 11-20 olan günlerin verimi (haber/taze) 0,41-0,77.
ÇARE: `REPORT_INCE_HAVUZ` (20) / `REPORT_INCE_RATIO` (0,35) — taze 11-20
bandında oran 0,45 → 0,35. 11-23 ve 11-30 artık geçer; 09-28'in 3 haberi
(taze 16, verim 0,19) geçmez, yani gerçek zayıflık yeniden denemeyi hâlâ
tetikler. Taze > 20 olan normal günler DEĞİŞMEDİ (0,45), kıtlık kuralı
(≤10 → 3) aynen geçerli. Regresyon: `tests/test_file_operations.py`
(`test_ince_gun_tekrar_denemesi_olmaz`, `test_ince_bant_normal_gunu_etkilemez`).
NOT: `test_mukerrer_golden::test_taban_cizgisinin_altina_dusulmez` bu
değişiklikten ÖNCE de düşüyor (dört-değerli 31 < 32); 24 Kasım'da geçiyordu,
sözlüğü kuran güncel geçmişin kaymasıyla ilgili — ayrı incelenmeli.

### ÜCRETSİZ YEDEK ZİNCİRİ SAĞLAMLAŞTIRILDI (2026-12-28)
OpenRouter kredisi 16 Aralık'ta bitti (402); o günden beri raporu AI Studio
yedeği üretiyor. ÖLÇÜLDÜ (koşu günlükleri, 16-28 Aralık): 18 Aralık'ta rapor
yok (iki koşu zaman aşımı), 19/23/24 Aralık'ta 82 haber PUANSIZ. Sebepler ve
çareler (`main._gemini_zinciri`, `src/config.py`):
- `gemini-3.5-flash` günde 20 istek (3.6-flash ile AYNI kota). Kota dolunca
  model her çağrıda yeniden deneniyor, 15 sn bekleniyordu (18 Aralık: 26 dk
  salt bekleme). Artık günlük kota/404 modeli KOŞU BOYUNCA kapatır, beklenmez;
  iki zaman aşımı (504) da kapatır.
- Çok çağrılı/kozmetik geçişler (`GEMINI_HAFIF_ETIKETLER`) dar kotayı harcamaz;
  güçlü model skorlama, critique, Pass 2/5/6, manşet ve yönetmene kalır.
- Kesilme aynı modelde tekrarlanır, taban bütçe 24.576 (düşünme payı bütçeden
  yeniyor). Geçici yoğunlukta (503/504) zincir ikinci tur döner.
- `gemini-flash-latest` listeden çıktı (404). ListModels'te GÖRÜNMEK KANIT
  DEĞİLDİR: `2.5-flash-lite` de listede ama 404 veriyor. Model eklemeden önce
  `scripts/yedek_model_olc.py` (Actions → "LLM Yedek Probu", `model_olc`).
- MODEL SIRASI ÖLÇÜLDÜ (45'er haber, OpenRouter kararlarına karşı): 2.5-flash
  puan MAE 5,1-11,9; 3.1-flash-lite 13,3-20,5; 3.5-flash-lite tek ölçümde 9,4,
  sonrakiler 503. Bu yüzden lite modeller yalnızca zincirin SONUNDADIR.
  3.7/3.8-flash 120+ sn'de yanıtsız (504) — alınmadı.
- Puansız kalan haber 20'lik, sonra 10'luk partilerle yeniden sorulur; yine
  eksikse Actions uyarısı basılır. Başlıksız içerik bir kez daha sorulur.
Regresyon: `tests/test_llm_saglayici_yedegi.py`. Kalite farkı KAPANMADI:
2.5-flash zayıf modeldir, critique düzeltmesi günde 12 → ~1.
