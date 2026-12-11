# Floelings web sitesi: proje belgesi

Floelings iOS oyununun (ayrı repo: `../floelings`) tanıtım, nasıl oynanır, destek ve gizlilik sayfaları. GitHub Pages ile
yayınlanır. Talkty sitesinden (`../talkty-website`) uyarlandı. Bu belge siteyi sıfırdan bugünkü haline getirecek kadar
eksiksiz tutulur; her değişiklik aynı turda buraya işlenir.

## Yayın

- Repo: `https://github.com/git-muhammedunal/floelings-website` (**public**; ücretsiz hesapta Pages yalnız public repodan
  yayınlanır, oyunun kodu kendi reposunda kalır).
- Pages ayarı (kullanıcı yapar): Settings → Pages → Source "Deploy from a branch" → `main` / `/ (root)`.
- Adresler (App Store Connect'te İngilizce yerelleştirmeye İngilizce, Türkçeye Türkçe adres girilir):

| Ne | İngilizce | Türkçe |
|---|---|---|
| Ana sayfa (Marketing URL) | `https://git-muhammedunal.github.io/floelings-website/` | `…/floelings-website/tr/` |
| Destek (Support URL) | `…/support.html` | `…/tr/support.html` |
| Gizlilik (Privacy Policy URL; uygulamadaki `FloelingsLinks.privacyPolicy`) | `…/privacy.html` | `…/tr/privacy.html` |
| Nasıl oynanır | `…/guide.html` | `…/tr/guide.html` |

- `.nojekyll`: Jekyll kapalı, dosyalar olduğu gibi sunulur.
- Önbellek: Pages `max-age=600` verir. `style.css` bağlantısında sürüm eki var (`?v=1`); CSS değişince `tools/build.py`'deki
  `CSS_VERSION` bir artırılır ve betik çalıştırılır. Tarayıcıda eski görünürse ⌘⇧R.
- Derleme sunucusu yok; düz HTML + tek CSS. Push sonrası Pages 1–2 dakikada güncellenir.

## Üretim (`tools/build.py`)

Sekiz HTML dosyasının hepsi tek betikten üretilir; **HTML elle düzenlenmez**, metin betikte değiştirilip yeniden üretilir:

```sh
python3 -I tools/build.py                       # varsayılan kaynak ../floelings/docs/16-gizlilik.md
python3 -I tools/build.py <yol>/16-gizlilik.md  # başka yerdeki kaynakla
```

- Sayfa metinleri betikteki `INDEX`, `GUIDE`, `SUPPORT` sözlüklerinde (her biri `en` ve `tr`); ortak üst çubuk ve alt bilgi
  `page()` işlevinde, arayüz sözcükleri `UI`'da.
- **Gizlilik metni** elle yazılmaz: oyun reposundaki `docs/16-gizlilik.md`'nin §16.1 (Türkçe) ve §16.2 (İngilizce) alıntı
  bloklarından birebir alınır (Talkty `build_privacy.py` kalıbı). İlk alıntı satırından başlık ve tarih
  (`**Başlık** · Son güncelleme: … · İletişim: …` / `**Title** · Last updated: … · Contact: …`); `**N. Başlık.**` → `<h2>`,
  `• ` satırları → `<ul>`, satır ortasındaki ` • ` öncesi paragraf sonrası liste, boş satır → paragraf sonu, art arda satırlar
  → `<br>`, `**…**` → `<strong>`, `https://…` → bağlantı, e-posta → `mailto:`.
- **Nasıl oynanır** metinleri uygulamadaki "How to play" sayfalarıyla birebir (`Floelings/UI/HowToPlayView.swift` ve Türkçesi
  `Localizable.xcstrings`). Oyunda kural ya da ders metni değişince betikteki `GUIDE` elle güncellenir.
- Her sayfada `hreflang` (en, tr, x-default) bağlantıları; mutlak adres tabanı `https://git-muhammedunal.github.io/floelings-website/`.

## Dosya yapısı

```
index.html, guide.html, support.html, privacy.html          İngilizce (üretilir)
tr/index.html, tr/guide.html, tr/support.html, tr/privacy.html  Türkçe (üretilir)
assets/style.css            ortak stil (elle yazılır)
assets/logo.png             512 px, oyunun AppIcon-Light.png'sinden (sips; köşeler CSS ile yuvarlanır)
assets/apple-touch-icon.png 180 px, aynı kaynaktan
assets/favicon.png          64 px, aynı kaynaktan
tools/build.py              site üretici
.nojekyll, .gitignore (.DS_Store), README.md, project.md
```

## İçerik

- **İletişim:** `floelings.info@gmail.com` (kullanıcı kararı, 11 Ara 2026).
- **Ana sayfa:** alacakaranlık bandında 128 px simge, başlık "Gather your chicks. Mind the melt." / "Yavruları topla. Buza dikkat et."
  (oyunun ürün cümlesinden, `floelings/project.md` §1), giriş paragrafı (temel ikilem "Bir yavru daha mı, yoksa şimdi mi zıplasan?"),
  pasif "Coming soon to the App Store" / "Yakında App Store'da" kapsülü (App Store kimliği alınınca gerçek bağlantıyla değişir),
  altı kart (kontrol; yavru = ödül + yük; ayı/kalp/kum saati/trambolin + hava; Game Center; ücretsiz, adil, internetsiz + tek reklam
  + Pro; gereksinimler iOS/iPadOS 26, iPhone + iPad, İngilizce + Türkçe) ve nasıl oynanır bağlantı kartı. Sekme başlığı
  "Floelings: Hop before the ice sinks" / "Floelings: Buz batmadan zıpla".
- **Nasıl oynanır:** numaralı dokuz ders (renkli numara dairesi, renkler oyundaki öğelerden: turuncu gaga #ff9f2e, yavru #8d9dae,
  deniz #4f9cc2, altın #ffb547, can #ff7a59, ayı #b89f78, kalp #ff7a59, kum saati #5fb8dc, trambolin #6fae2e) ve "Good to know"
  (süre yok, ilk buz ilk dokunuşa dek erimez, duraklatma, ses/titreşim).
- **Destek:** e-posta kutusu + 10 soru (ücretsiz mi, Pro, geri yükleme, internet, cihazlar, sıralama, meydan okuma, ses/titreşim,
  reklam tercihleri, veri silme). Pro fiyatı sitede yazılmaz (ülkeye göre değişir).
- Mağaza görseli/ekran kaydırıcısı **yok**: tek App Store görseli eski arayüzü (geri sayım, eski puan) gösteriyor; yeni görseller
  çekilince Talkty'deki kaydırıcı (`talkty-website/assets/slider.js`) eklenecek (oyun §20.2).

## Görünüm

- Tek sütun, en fazla 760 px; sistem yazı tipi, 17 px gövde; başlıklarda `ui-rounded` (oyunun yuvarlak yazısına yakın).
- Renkler (açık / koyu, `prefers-color-scheme`): zemin #ffffff / #0b1726, kart #eef6fa / #13263b, metin #1b2433 (penguen) / #eef8fc
  (buz), ikincil #5b6b7c / #9fb3c6, çizgi #d3e2ec / #23405c, vurgu #2b6f9c (deniz) / #7fd0f0.
- Ana sayfa giriş bandı tam genişlik, oyun ikonunun paleti: gök #26386b → #5f6f9c → #c98aa6 → #ffd2a6, %72'de ufuk, deniz
  #4f9cc2 → #2b6f9c → #0c3256; beyaz yazı gölgeli, kapsül yarı saydam beyaz.
- Yapışkan üst çubuk (52 px, bulanık): simge + "Floelings", sağda Home · How to play · Support · Privacy ve dil düğmesi (TR/EN kapsül,
  aynı sayfanın öbür diline gider). 520 px altında "Home" gizli; 440 px altında marka yazısı gizli, yalnız simge.
- Alt bilgi: "© 2026 Muhammed Ünal" · e-posta · How to play · Support · Privacy.
- Sitede uzun tire (—) kullanılmaz (kullanıcının genel kuralı).

## Yapılacaklar

- **app-ads.txt:** AdMob, geliştirici sitesinin **alan adı kökünde** `app-ads.txt` arar (`https://git-muhammedunal.github.io/app-ads.txt`);
  bu repo `/floelings-website/` alt yolunda olduğu için oraya konan dosya okunmaz. AdMob yayıncı kimliği (`pub-…`) alınınca ayrı bir
  public `git-muhammedunal.github.io` reposu açılıp köküne tek satır yazılır:
  `google.com, pub-XXXXXXXXXXXXXXXX, DIRECT, f08c47fec0942fa0`. App Store'daki geliştirici web sitesi (Marketing URL) bu alan adında
  olmalı (oyun §20.2 madde 8).
- App Store bağlantısı: yayından sonra pasif kapsül gerçek bağlantı olur.
- Ekran görüntüleri: yeni App Store görselleriyle kaydırıcı.

## Karar kaydı

- **11 Ara 2026:** site kuruldu (kullanıcı: "talkty-website gibi floelings-website"). İngilizce + Türkçe (kullanıcı kararı; oyun dünya
  geneline ve cihaz diline göre iki dilde), İngilizce kökte çünkü varsayılan dil İngilizce. Talkty'den farkı: sayfalar elle değil tek
  betikten üretilir (iki dil × dört sayfada üst çubuk/alt bilgi tekrarını önlemek için); kılavuz yerine "How to play". Reddedilen:
  yalnız İngilizce, yalnız Türkçe. CSS'te Talkty'deki hata baştan önlendi: `.hero` ve `.doc` yalnız üst/alt dolgu verir, `.wrap`'ın yan
  boşluğunu ezmez.
