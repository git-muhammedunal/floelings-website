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
- Önbellek: Pages `max-age=600` verir. `style.css`, `ice.js`, `game.js` bağlantılarında ortak sürüm eki var (`?v=3`); biri değişince `tools/build.py`'deki
  `CSS_VERSION` bir artırılır ve betik çalıştırılır. Tarayıcıda eski görünürse ⌘⇧R.
- Derleme sunucusu yok; düz HTML + tek CSS + iki JS. Push sonrası Pages 1–2 dakikada güncellenir.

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
assets/ice.js               buz biçimleri, deniz, belirme, ders sayfa geçişi (elle yazılır)
assets/game.js              oyunun canlı demoları (elle yazılır)
assets/game/*.png           oyunun Assets.xcassets'inden birebir: PenguinBody, PenguinFlipper, ChickBody, SplashDrop, WaveGlint
assets/logo.png             512 px, oyunun AppIcon-Light.png'sinden (sips; köşeler CSS ile yuvarlanır)
assets/apple-touch-icon.png 180 px, aynı kaynaktan
assets/favicon.png          64 px, aynı kaynaktan
tools/build.py              site üretici
.nojekyll, .gitignore (.DS_Store), README.md, project.md
```

## İçerik

- **İletişim:** `floelings.info@gmail.com` (kullanıcı kararı, 11 Ara 2026).
- **Ana sayfa:** oyunun başlama ekranı (bkz. Görünüm): buz harflerle "Floelings", "Collect chicks, leap before the ice sinks" /
  "Yavruları topla, buz batmadan zıpla", altta büyük erimiş buz "Coming soon to the App Store" / "Yakında App Store'da" (tıklanmaz;
  App Store kimliği alınınca bağlantı olur) ve orta boy buz "How to play". Aşağıda: penguen ve iki yavrunun durduğu levhada "Gather your
  chicks. Mind the melt." + giriş paragrafı; üç canlı demo + levha (kontrol `hop`; yavru = ödül + yük `chicks`; ayı/kalp/kum
  saati/trambolin sırayla döner); üçlü levha (Game Center; ücretsiz/adil/internetsiz; gereksinimler); penguenli "New to Floelings?" levhası.
  Sekme başlığı "Floelings: Hop before the ice sinks" / "Floelings: Buz batmadan zıpla".
- **Nasıl oynanır:** oyundaki How to play ekranının aynısı: dokuz kaydırmalı sayfa, her birinde oyundaki canlı demo + buz levhada simge,
  başlık, metin; altta sayfa noktaları ve "Next →" / "İleri →" buz düğmesi, solunda yalnız ok simgeli buz geri düğmesi "←"
  (erişilebilirlik adı "Back" / "Geri"; ilk sayfada soluk ve pasif), son sayfada ileri düğmesi "Let's play!" / "Hadi oyna!" (şimdilik ana
  sayfaya gider; yayından sonra App Store'a bağlanır). Klavyede sol/sağ ok da geçer. Simge renkleri `HowToPlayLesson.tint` ile aynı.
  Altında "Good to know" levhası (süre yok, ilk buz ilk dokunuşa dek erimez, duraklatma, ses/titreşim).
- **Destek:** e-posta kutusu + 10 soru (ücretsiz mi, Pro, geri yükleme, internet, cihazlar, sıralama, meydan okuma, ses/titreşim,
  reklam tercihleri, veri silme). Pro fiyatı sitede yazılmaz (ülkeye göre değişir).
- Mağaza görseli/ekran kaydırıcısı **yok**: tek App Store görseli eski arayüzü (geri sayım, eski puan) gösteriyor; yeni görseller
  çekilince Talkty'deki kaydırıcı (`talkty-website/assets/slider.js`) eklenecek (oyun §20.2).

## Görünüm

Site oyunun dünyasında geçer; tek görünüm vardır (koyu/açık ayrımı yok, oyun gibi). Renkler `Palette.swift`'ten.

- **Arka plan** (`world()`, `StartScene.swift`): gök #26386b (%20'ye dek) → #5f8fb8 %50 → #f4b48a %82 → #ffd2a6, dağlar #8fa9bf %75,
  ufukta güneş #ffc23d ve parıltısı; ufuk ana sayfada 42svh (en az 269 px), diğerlerinde 30svh. Altı sayfa sonuna dek deniz #428eb5 →
  #2b6f9c → #0c3256; üstünde `SeaMotion` ışık bantları (`canvas.waves`, 8 px hücre, ~30 fps) ve salınan parıltılar.
- **Ana sayfa girişi** (`StartView.runIntro` süreleri, yalnız CSS): gün doğumu 0 sn, buz 0,35, yavrular 0,75, ad 1,0, düğmeler 1,7; buz
  ±5 px, 3,4 sn salınır. Buz, penguen, yavru çizimleri ikonun 1024×1024 koordinatlarıyla SVG (`floe_art`, `penguin_art`, `chick_art`).
- **Buz harfler** (`wordmark()`, `IceWordmark`): ana sayfada 60, diğerlerinde 44 punto. **Buz levha ve düğme** (`assets/ice.js`): `IcePanel`
  ve `IceButtonStyle` biçimleri aynı tohumlarla SVG çizilir; JS yoksa yuvarlak köşeli düz buz görünür. Basılınca düğme suya gömülür.
- **Canlı demolar** (`assets/game.js`): `HowToPlayScene.swift`'in canvas karşılığı; küçük bir SpriteKit benzeri düğüm/eylem motoru, aynı
  düğümler, ölçüler, süreler. `<canvas data-lesson="hop">`; boşlukla ayrılan dersler sırayla oynar. Yalnız görünen demo çalışır, her
  görünüşte baştan başlar. **Oyunda ders sahnesi, düğüm ya da palet değişirse burada da elle güncellenir.** SF Symbols web'de
  kullanılamadığı için kalp, kum saati, el ve başlık simgeleri kendi çizimimizdir. Puan yazısı pencereden taşmasın diye içeri kaydırılır.
- Levhalar sayfa kaydıkça sudan çıkar gibi belirir. "Hareketi azalt" açıkken giriş, belirme, dalga ve bekleme hareketleri durur; ders
  demoları oyundaki gibi oynar.
- Yazı tipi yuvarlak (`ui-rounded`, sonra Arial Rounded); içerik en fazla 1000 px, metin sayfaları (destek, gizlilik) 760 px tek levha,
  dersler 480 px. 800 px üstünde demo ve levha yan yana, dönüşümlü.
- Yapışkan üst çubuk (56 px, gök rengi, bulanık): simge + "Floelings", Home · How to play · Support · Privacy, buz dil düğmesi (TR/EN).
  620 px altında "Home" ve marka yazısı gizli.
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

- **11 Ara 2026:** nasıl oynanır sayfasına geri düğmesi eklendi (kullanıcı: yalnız Next vardı, öncekine dönülemiyordu).
- **11 Ara 2026:** site oyunun tasarımına geçti, nasıl oynanır sayfası oyundaki ekranların aynısı oldu (kullanıcı kararı). Demolar video
  değil canvas: her boyutta net, küçük, iki dilde yazılı. Kaldırıldı: beyaz/koyu sade görünüm, numaralı ders listesi, düz kartlar.
- **11 Ara 2026:** site kuruldu (kullanıcı: "talkty-website gibi floelings-website"). İngilizce + Türkçe (kullanıcı kararı; oyun dünya
  geneline ve cihaz diline göre iki dilde), İngilizce kökte çünkü varsayılan dil İngilizce. Talkty'den farkı: sayfalar elle değil tek
  betikten üretilir (iki dil × dört sayfada üst çubuk/alt bilgi tekrarını önlemek için); kılavuz yerine "How to play". Reddedilen:
  yalnız İngilizce, yalnız Türkçe. CSS'te Talkty'deki hata baştan önlendi: `.hero` ve `.doc` yalnız üst/alt dolgu verir, `.wrap`'ın yan
  boşluğunu ezmez.
