"""Floelings sitesini üretir: İngilizce sayfalar kökte, Türkçe sayfalar tr/ altında.

Kullanım (sitenin kökünden):
    python3 -I tools/build.py [../floelings/docs/16-gizlilik.md]

Sayfa metinleri aşağıdaki PAGES sözlüğündedir. Gizlilik politikasının metni elle yazılmaz: uygulama reposundaki
docs/16-gizlilik.md'nin §16.1 (Türkçe) ve §16.2 (İngilizce) alıntı bloklarından birebir üretilir.
"""
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PRIVACY_SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "floelings" / "docs" / "16-gizlilik.md"
EMAIL = "floelings.info@gmail.com"
CSS_VERSION = "1"  # style.css değişince bir artır (Pages önbelleği 10 dk)
YEAR = "2026"

# ---------------------------------------------------------------- metinler

UI = {
    "en": {
        "lang_name": "English", "other": "tr", "other_label": "TR", "other_title": "Türkçe",
        "home": "Home", "guide": "How to play", "support": "Support", "privacy": "Privacy",
    },
    "tr": {
        "lang_name": "Türkçe", "other": "en", "other_label": "EN", "other_title": "English",
        "home": "Ana sayfa", "guide": "Nasıl oynanır", "support": "Destek", "privacy": "Gizlilik",
    },
}

INDEX = {
    "en": {
        "title": "Floelings: Hop before the ice sinks",
        "description": "Floelings is a one-finger penguin game. Collect chicks, mind the melting ice and hop before it sinks. Free, offline, with Game Center leaderboards.",
        "h1": "Gather your chicks. Mind the melt.",
        "lead": "A one-finger skill game for quick breaks. You are a penguin on melting ice: every chick you collect is worth points, but makes your floe heavier. One more chick, or hop now?",
        "cta": "Coming soon to the App Store",
        "cards": [
            ("Pull back, aim, let go", "Drag anywhere to pull back, watch the dotted line and let go. Land dead center for ×3, close to it for ×2."),
            ("Every chick is a reward and a weight", "Chicks hop into the basket on your back and raise your multiplier. They also make the ice melt faster. The choice is always yours."),
            ("Bears, hearts, hourglasses, trampolines", "Polar bears shove you into the sea, hearts win back a life, hourglasses slow the melt for 6 seconds and a trampoline carries you to the next level. The weather changes as you go: sunny, windy, rainy, stormy."),
            ("Compete with Game Center", "See your rivals' best scores, the top 100 in the world and challenge your friends. No account needed."),
            ("Free, fair and offline", "The whole game is free and works without the internet. There is no energy system, no loot boxes and nothing you can buy to win. The free version shows one small ad, only on the Results screen; a one-time Pro purchase removes it."),
            ("Requirements", "iPhone or iPad with iOS 26 or iPadOS 26 or later. English and Turkish."),
        ],
        "link_card": ("New to Floelings?", "Learn the rules in a minute. See how to play ›"),
    },
    "tr": {
        "title": "Floelings: Buz batmadan zıpla",
        "description": "Floelings, tek parmakla oynanan bir penguen oyunu. Yavruları topla, eriyen buza dikkat et, batmadan zıpla. Ücretsiz, internetsiz, Game Center sıralamalı.",
        "h1": "Yavruları topla. Buza dikkat et.",
        "lead": "Kısa molalar için tek parmakla oynanan bir beceri oyunu. Eriyen bir buzun üstündeki penguensin: topladığın her yavru puan getirir ama buzu ağırlaştırır. Bir yavru daha mı, yoksa şimdi mi zıplasan?",
        "cta": "Yakında App Store'da",
        "cards": [
            ("Geri çek, nişan al, bırak", "Ekranın herhangi bir yerinden geri çek, noktalı çizgiye bak ve bırak. Tam ortaya inersen ×3, yakınına inersen ×2."),
            ("Her yavru hem ödül hem yük", "Yavrular sırtındaki sepete atlar ve çarpanını artırır. Ama buzu da daha hızlı eritir. Karar her zaman senin."),
            ("Ayılar, kalpler, kum saatleri, trambolinler", "Kutup ayısı seni suya iter, kalp canını geri getirir, kum saati erimeyi 6 saniye yavaşlatır, trambolin seni sonraki seviyeye taşır. İlerledikçe hava değişir: güneşli, rüzgarlı, yağmurlu, fırtınalı."),
            ("Game Center ile yarış", "Rakiplerinin en iyi skorlarını ve dünyanın ilk 100'ünü gör, arkadaşlarına meydan oku. Hesap açman gerekmez."),
            ("Ücretsiz, adil ve internetsiz", "Oyunun tamamı ücretsiz ve internet olmadan oynanır. Enerji sistemi, sürpriz kutu ya da parayla alınan avantaj yok. Ücretsiz sürümde yalnız Sonuç sayfasında küçük bir reklam var; tek seferlik Pro satın alma onu kaldırır."),
            ("Gereksinimler", "iOS 26 ya da iPadOS 26 veya üzeri iPhone ya da iPad. Türkçe ve İngilizce."),
        ],
        "link_card": ("Floelings'e yeni mi başladın?", "Kuralları bir dakikada öğren. Nasıl oynanır ›"),
    },
}

# Nasıl oynanır: metinler uygulamadaki "How to play" sayfalarıyla birebir (Floelings/UI/HowToPlayView.swift + Localizable.xcstrings).
GUIDE = {
    "en": {
        "title": "How to play Floelings",
        "description": "The rules of Floelings: hop, collect chicks, mind the melt, aim for the middle and reach the next level.",
        "h1": "How to play",
        "meta": "The same nine lessons you find in the game with the How to play button.",
        "steps": [
            ("#ff9f2e", "Pull back, aim, let go", "Drag anywhere on the screen to pull back. The dotted line shows where you'll land. Pull farther to hop farther."),
            ("#8d9dae", "Collect the chicks", "Land on a floe with chicks and they hop into your basket. Each chick is worth 5 points, and every 4 chicks raise your multiplier."),
            ("#4f9cc2", "Chicks are heavy", "A floe starts melting once you land on it. The more chicks you carry, the faster it melts. Hop before it sinks!"),
            ("#ffb547", "Aim for the middle", "Land dead center for Perfect (×3), close to it for Good (×2). The edge still counts, but only ×1."),
            ("#ff7a59", "Watch your lives", "Miss a floe or stay on a sinking one and you fall in. You lose a life and a chick, then swim on to the next floe. When all three lives are gone, the game ends."),
            ("#b89f78", "Mind the polar bear", "Some floes have a polar bear. Land there and it shoves you into the sea. There's always another floe you can reach with the same hop."),
            ("#ff7a59", "Win back a life", "When you've lost a life, a heart waits on a tiny, swaying floe. Land on it to win the life back."),
            ("#5fb8dc", "Hourglass: slow melt", "Land on an hourglass and every floe melts much slower for 6 seconds."),
            ("#6fae2e", "Trampoline: next level", "Every level ends with a trampoline floe that never melts. Stand on it and your aim line turns green: jump the long gap to the next level. Without the trampoline you can't make it."),
        ],
        "tips_h": "Good to know",
        "tips": [
            "There is no time limit. The game lasts until your three lives are gone.",
            "The first floe doesn't melt until your first touch, so take your time.",
            "You can pause any time with the button at the top right. The game also pauses by itself when you leave the app.",
            "Sound and vibration can be turned off on the start screen.",
        ],
    },
    "tr": {
        "title": "Floelings nasıl oynanır",
        "description": "Floelings'in kuralları: zıpla, yavruları topla, erimeye dikkat et, ortayı hedefle ve sonraki seviyeye geç.",
        "h1": "Nasıl oynanır",
        "meta": "Oyunda Oyna'nın altındaki Nasıl oynanır düğmesindeki dokuz dersin aynısı.",
        "steps": [
            ("#ff9f2e", "Geri çek, nişan al, bırak", "Ekranın herhangi bir yerinden parmağını geri çek. Noktalı çizgi ineceğin yeri gösterir. Ne kadar çok çekersen o kadar uzağa zıplarsın."),
            ("#8d9dae", "Yavruları topla", "Yavrulu buza inince yavrular sırtındaki sepete atlar. Her yavru 5 puan; her 4 yavru çarpanını bir artırır."),
            ("#4f9cc2", "Yavrular ağırdır", "Buz, üstüne inince erimeye başlar. Ne kadar çok yavru taşırsan o kadar hızlı erir. Batmadan zıpla!"),
            ("#ffb547", "Ortayı hedefle", "Tam ortaya inersen Tam isabet (×3), yakınına inersen İyi (×2). Kenar da sayılır ama yalnız ×1."),
            ("#ff7a59", "Canlarına dikkat", "Buzu ıskalarsan ya da batan buzda kalırsan suya düşersin. Bir can ve bir yavru gider, sonra sıradaki buza yüzersin. Üç can da bitince oyun biter."),
            ("#b89f78", "Kutup ayısına dikkat", "Bazı buzlarda kutup ayısı durur. Oraya inersen seni suya iter. Yanında her zaman aynı zıplamayla varabileceğin başka bir buz vardır."),
            ("#ff7a59", "Canını geri al", "Bir can kaybettiysen küçük, salınan bir buzda kalp belirir. Üstüne inersen canın geri gelir."),
            ("#5fb8dc", "Kum saati: yavaş erime", "Kum saatine inersen 6 saniye boyunca bütün buzlar çok daha yavaş erir."),
            ("#6fae2e", "Trambolin: sonraki seviye", "Her seviye erimeyen trambolinli bir buzla biter. Üstüne çık, nişan çizgin yeşile döner: uzun boşluğun üstünden sonraki seviyeye zıpla. Trambolin olmadan o boşluk geçilmez."),
        ],
        "tips_h": "Bilmekte yarar var",
        "tips": [
            "Süre sınırı yok. Oyun üç canın bitene dek sürer.",
            "İlk buz ilk dokunuşuna kadar erimez, acele etme.",
            "Sağ üstteki düğmeyle istediğin an duraklatabilirsin. Uygulamadan çıkınca oyun kendiliğinden duraklar.",
            "Ses ve titreşimi başlama ekranından kapatabilirsin.",
        ],
    },
}

SUPPORT = {
    "en": {
        "title": "Floelings Support",
        "description": "Support, contact and frequently asked questions for Floelings.",
        "h1": "Floelings Support",
        "meta": 'Questions, ideas or a bug to report? Write to us. The rules are on the <a href="guide.html">How to play</a> page.',
        "reply": "We usually reply within a few days.",
        "faq_h": "Frequently asked questions",
        "faq": [
            ("Is Floelings free?", "Yes. The whole game is free, and the free part will never shrink. The free version shows one small ad, only on the Results screen after a game. There are no ads during play."),
            ("What does Pro do?", "Pro is a one-time purchase that removes the ad for good. The game itself is exactly the same with or without Pro: Pro gives no extra lives, points or advantage."),
            ("How do I restore my Pro purchase?", "Open Scores (the trophy on the start screen), scroll to the bottom and tap Restore. Pro is also shared with your family if Family Sharing is on."),
            ("Do I need the internet?", "No. You can play completely offline. Game Center scores are sent when you are back online."),
            ("Which devices does it run on?", "iPhone and iPad with iOS 26 or iPadOS 26 or later."),
            ("My score doesn't show on the leaderboard.", "Make sure you are signed in to Game Center in iPhone Settings → Game Center. Your best score is sent again when you sign in."),
            ("How do I challenge my friends?", "Open Scores (the trophy on the start screen) and tap Challenge friends. Challenges run through Game Center."),
            ("How do I turn off sound or vibration?", "Use the speaker and vibration buttons under the game's name on the start screen."),
            ("Can I change my ad choices?", 'Yes. Turn tracking off in iPhone Settings → Privacy &amp; Security → Tracking. In the EEA, UK and Switzerland you can also change your consent under Scores → Privacy choices. Details: <a href="privacy.html">Privacy Policy</a>.'),
            ("How do I delete my data?", 'Floelings has no account; your settings and scores are stored only on your device. Deleting the game deletes them. Details: <a href="privacy.html">Privacy Policy</a>.'),
        ],
    },
    "tr": {
        "title": "Floelings Destek",
        "description": "Floelings için destek, iletişim ve sık sorulan sorular.",
        "h1": "Floelings Destek",
        "meta": 'Soru, öneri ya da hata bildirimi için bize yaz. Kurallar <a href="guide.html">Nasıl oynanır</a> sayfasında.',
        "reply": "Genellikle birkaç gün içinde yanıt verilir.",
        "faq_h": "Sık sorulanlar",
        "faq": [
            ("Floelings ücretsiz mi?", "Evet. Oyunun tamamı ücretsiz ve ücretsiz kısım hiçbir zaman daralmaz. Ücretsiz sürümde yalnız oyun sonundaki Sonuç sayfasında küçük bir reklam var. Oyun sırasında reklam yok."),
            ("Pro ne işe yarar?", "Pro, reklamı kalıcı olarak kaldıran tek seferlik bir satın almadır. Oyun Pro'yla da Pro'suz da birebir aynıdır: Pro fazladan can, puan ya da avantaj vermez."),
            ("Pro satın alımımı nasıl geri yüklerim?", "Başlama ekranındaki kupa düğmesiyle Skorlar'ı aç, en alttaki Geri yükle'ye dokun. Aile Paylaşımı açıksa Pro ailenle de paylaşılır."),
            ("İnternet gerekiyor mu?", "Hayır. Oyunu tamamen internetsiz oynayabilirsin. Game Center skorları bağlantı gelince gönderilir."),
            ("Hangi cihazlarda çalışır?", "iOS 26 ya da iPadOS 26 veya üzeri iPhone ve iPad."),
            ("Skorum sıralamada görünmüyor.", "iPhone Ayarlar → Game Center'dan giriş yaptığından emin ol. Giriş yapınca en iyi skorun yeniden gönderilir."),
            ("Arkadaşlarıma nasıl meydan okurum?", "Başlama ekranındaki kupa düğmesiyle Skorlar'ı aç ve Arkadaşlarına meydan oku'ya dokun. Meydan okumalar Game Center üzerinden çalışır."),
            ("Sesi ya da titreşimi nasıl kapatırım?", "Başlama ekranında oyunun adının altındaki hoparlör ve titreşim düğmeleriyle."),
            ("Reklam tercihlerimi değiştirebilir miyim?", 'Evet. iPhone Ayarlar → Gizlilik ve Güvenlik → İzleme\'den izni kapatabilirsin. AEA, Birleşik Krallık ve İsviçre\'de Skorlar → Gizlilik seçenekleri\'nden onayını da değiştirebilirsin. Ayrıntı: <a href="privacy.html">Gizlilik Politikası</a>.'),
            ("Verilerimi nasıl silerim?", 'Floelings\'te hesap yok; ayarların ve skorların yalnız cihazında durur. Oyunu silince silinirler. Ayrıntı: <a href="privacy.html">Gizlilik Politikası</a>.'),
        ],
    },
}

PRIVACY = {
    "en": {"heading": "### 16.2", "description": "What data Floelings handles, where it is stored and your rights.",
           "updated": "Last updated", "contact": "Contact",
           "re": r"\*\*(.+?)\*\* · Last updated: (.+?) · Contact: (.+)"},
    "tr": {"heading": "### 16.1", "description": "Floelings'in hangi verileri işlediği, nerede sakladığı ve haklarınız.",
           "updated": "Son güncelleme", "contact": "İletişim",
           "re": r"\*\*(.+?)\*\* · Son güncelleme: (.+?) · İletişim: (.+)"},
}

PAGES = ["index.html", "guide.html", "support.html", "privacy.html"]
NAV = [("index.html", "home"), ("guide.html", "guide"), ("support.html", "support"), ("privacy.html", "privacy")]

# ---------------------------------------------------------------- iskelet


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def page(lang: str, name: str, title: str, description: str, main: str) -> str:
    ui = UI[lang]
    a = "" if lang == "en" else "../"  # varlıklara yol
    target = "" if name == "index.html" else name
    other_href = ("tr/" if lang == "en" else "../") + target  # aynı sayfanın öbür dili
    nav = []
    for href, key in NAV:
        cur = ' aria-current="page"' if href == name else ""
        link = "./" if href == "index.html" else href
        cls = ' class="home"' if key == "home" else ""
        nav.append(f'        <li{cls}><a href="{link}"{cur}>{esc(ui[key])}</a></li>')
    nav.append(f'        <li><a class="lang" href="{other_href}" hreflang="{ui["other"]}" lang="{ui["other"]}" title="{ui["other_title"]}">{ui["other_label"]}</a></li>')
    base = "https://git-muhammedunal.github.io/floelings-website/"
    en_abs = base + ("" if name == "index.html" else name)
    tr_abs = base + "tr/" + ("" if name == "index.html" else name)
    footer = " · ".join(f'<a href="{"./" if h == "index.html" else h}">{esc(ui[k])}</a>' for h, k in NAV[1:])
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{html.escape(description)}">
  <link rel="alternate" hreflang="en" href="{en_abs}">
  <link rel="alternate" hreflang="tr" href="{tr_abs}">
  <link rel="alternate" hreflang="x-default" href="{en_abs}">
  <meta name="theme-color" content="#26386b">
  <link rel="icon" type="image/png" href="{a}assets/favicon.png">
  <link rel="apple-touch-icon" href="{a}assets/apple-touch-icon.png">
  <link rel="stylesheet" href="{a}assets/style.css?v={CSS_VERSION}">
</head>
<body>
  <nav class="nav">
    <div class="wrap">
      <a class="brand" href="./"><img src="{a}assets/logo.png" alt=""><span>Floelings</span></a>
      <ul>
{chr(10).join(nav)}
      </ul>
    </div>
  </nav>

{main}

  <footer>
    <div class="wrap">
      <span>© {YEAR} Muhammed Ünal</span>
      <span><a href="mailto:{EMAIL}">{EMAIL}</a> · {footer}</span>
    </div>
  </footer>
</body>
</html>
"""


# ---------------------------------------------------------------- sayfalar


def build_index(lang: str) -> str:
    t = INDEX[lang]
    a = "" if lang == "en" else "../"
    cards = "\n".join(
        f'      <div class="card">\n        <h2>{esc(h)}</h2>\n        <p>{esc(p)}</p>\n      </div>' for h, p in t["cards"]
    )
    lh, lp = t["link_card"]
    main = f"""  <div class="hero-band">
    <section class="wrap hero">
      <img src="{a}assets/logo.png" alt="{'Floelings app icon' if lang == 'en' else 'Floelings uygulama simgesi'}" width="128" height="128">
      <h1>{esc(t['h1'])}</h1>
      <p>{esc(t['lead'])}</p>
      <span class="cta soon">{esc(t['cta'])}</span>
    </section>
  </div>

  <main class="wrap">
    <section class="cards">
{cards}
      <a class="card link-card" href="guide.html">
        <h2>{esc(lh)}</h2>
        <p>{esc(lp)}</p>
      </a>
    </section>
  </main>"""
    return page(lang, "index.html", t["title"], t["description"], main)


def build_guide(lang: str) -> str:
    t = GUIDE[lang]
    steps = "\n".join(
        f'      <li style="--tint: {c}"><h3>{esc(h)}</h3><p>{esc(p)}</p></li>' for c, h, p in t["steps"]
    )
    tips = "\n".join(f"      <li>{esc(x)}</li>" for x in t["tips"])
    main = f"""  <main class="wrap doc">
    <h1>{esc(t['h1'])}</h1>
    <p class="meta">{esc(t['meta'])}</p>
    <ol class="steps">
{steps}
    </ol>

    <h2>{esc(t['tips_h'])}</h2>
    <ul>
{tips}
    </ul>
  </main>"""
    return page(lang, "guide.html", t["title"], t["description"], main)


def build_support(lang: str) -> str:
    t = SUPPORT[lang]
    faq = "\n\n".join(f"      <dt>{esc(q)}</dt>\n      <dd>{a}</dd>" for q, a in t["faq"])
    main = f"""  <main class="wrap doc">
    <h1>{esc(t['h1'])}</h1>
    <p class="meta">{t['meta']}</p>

    <div class="contact">
      <p class="mail"><a href="mailto:{EMAIL}">{EMAIL}</a></p>
      <p>{esc(t['reply'])}</p>
    </div>

    <h2>{esc(t['faq_h'])}</h2>
    <dl class="faq">
{faq}
    </dl>
  </main>"""
    return page(lang, "support.html", t["title"], t["description"], main)


def quote_block(text: str, heading: str) -> list[str]:
    lines = text.splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith(heading))
    block, seen = [], False
    for l in lines[start + 1:]:
        if l.startswith(">"):
            seen = True
            block.append(l[2:] if l.startswith("> ") else "")
        elif seen:
            break
    return block


def inline(text: str) -> str:
    t = esc(text)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(https://[^\s<]+[^\s<.,)])", r'<a href="\1">\1</a>', t)
    t = t.replace(EMAIL, f'<a href="mailto:{EMAIL}">{EMAIL}</a>')
    return t


def build_privacy(lang: str) -> str:
    cfg = PRIVACY[lang]
    quote = quote_block(PRIVACY_SRC.read_text(encoding="utf-8"), cfg["heading"])
    m = re.match(cfg["re"], quote[0])
    title, updated = m.group(1), m.group(2)
    out, para, items = [], [], []

    def flush():
        nonlocal para, items
        if para:
            out.append("<p>" + "<br>".join(inline(p) for p in para) + "</p>")
            para = []
        if items:
            out.append("<ul>\n" + "\n".join(f"  <li>{inline(i)}</li>" for i in items) + "\n</ul>")
            items = []

    def add_text(rest: str):
        # "metin: • madde" biçiminde satır içi liste başlangıcı
        if rest.startswith("• "):
            if para:
                flush()
            items.append(rest[2:])
        elif " • " in rest:
            before, after = rest.split(" • ", 1)
            if items:
                flush()
            para.append(before)
            flush()
            items.append(after)
        elif rest:
            if items:
                flush()
            para.append(rest)

    for raw in quote[1:]:
        if not raw.strip():
            flush()
            continue
        h = re.match(r"\*\*((?:\d+\. )?[^*]+?)\.?\*\*\s*(.*)", raw)
        if h:
            flush()
            out.append(f"<h2>{esc(h.group(1))}</h2>")
            add_text(h.group(2))
            continue
        add_text(raw)
    flush()

    body = "\n    ".join("\n    ".join(b.split("\n")) for b in out)
    main = f"""  <main class="wrap doc">
    <h1>{esc(title)}</h1>
    <p class="meta">{cfg['updated']}: {esc(updated)} · {cfg['contact']}: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
    {body}
  </main>"""
    return page(lang, "privacy.html", title, cfg["description"], main)


BUILDERS = {"index.html": build_index, "guide.html": build_guide, "support.html": build_support, "privacy.html": build_privacy}

for lang in ("en", "tr"):
    folder = ROOT if lang == "en" else ROOT / "tr"
    folder.mkdir(exist_ok=True)
    for name in PAGES:
        (folder / name).write_text(BUILDERS[name](lang), encoding="utf-8")
        print(f"{'' if lang == 'en' else 'tr/'}{name}")
