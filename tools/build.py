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
CSS_VERSION = "3"  # style.css, ice.js ya da game.js değişince bir artır (Pages önbelleği 10 dk)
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
        "tagline": "Collect chicks, leap before the ice sinks",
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
        "link_card": ("New to Floelings?", "Learn the rules in a minute."),
    },
    "tr": {
        "title": "Floelings: Buz batmadan zıpla",
        "description": "Floelings, tek parmakla oynanan bir penguen oyunu. Yavruları topla, eriyen buza dikkat et, batmadan zıpla. Ücretsiz, internetsiz, Game Center sıralamalı.",
        "tagline": "Yavruları topla, buz batmadan zıpla",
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
        "link_card": ("Floelings'e yeni mi başladın?", "Kuralları bir dakikada öğren."),
    },
}

# Nasıl oynanır: metinler uygulamadaki "How to play" sayfalarıyla birebir (Floelings/UI/HowToPlayView.swift + Localizable.xcstrings).
GUIDE = {
    "en": {
        "title": "How to play Floelings",
        "description": "The rules of Floelings: hop, collect chicks, mind the melt, aim for the middle and reach the next level.",
        "h1": "How to play", "prev": "Back", "next": "Next", "play": "Let's play!", "page": "Lesson",
        "steps": [
            ("hop", "#2b6f9c", "Pull back, aim, let go", "Drag anywhere on the screen to pull back. The dotted line shows where you'll land. Pull farther to hop farther."),
            ("chicks", "#8793a6", "Collect the chicks", "Land on a floe with chicks and they hop into your basket. Each chick is worth 5 points, and every 4 chicks raise your multiplier."),
            ("melt", "#4c9cc4", "Chicks are heavy", "A floe starts melting once you land on it. The more chicks you carry, the faster it melts. Hop before it sinks!"),
            ("aim", "#2b6f9c", "Aim for the middle", "Land dead center for Perfect (×3), close to it for Good (×2). The edge still counts, but only ×1."),
            ("fall", "#ff7a59", "Watch your lives", "Miss a floe or stay on a sinking one and you fall in. You lose a life and a chick, then swim on to the next floe. When all three lives are gone, the game ends."),
            ("bear", "#ff7a59", "Mind the polar bear", "Some floes have a polar bear. Land there and it shoves you into the sea. There's always another floe you can reach with the same hop."),
            ("heart", "#ff7a59", "Win back a life", "When you've lost a life, a heart waits on a tiny, swaying floe. Land on it to win the life back."),
            ("frost", "#5fa9cc", "Hourglass: slow melt", "Land on an hourglass and every floe melts much slower for 6 seconds."),
            ("trampoline", "#6fae2e", "Trampoline: next level", "Every level ends with a trampoline floe that never melts. Stand on it and your aim line turns green: jump the long gap to the next level. Without the trampoline you can't make it."),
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
        "h1": "Nasıl oynanır", "prev": "Geri", "next": "İleri", "play": "Hadi oyna!", "page": "Ders",
        "steps": [
            ("hop", "#2b6f9c", "Geri çek, nişan al, bırak", "Ekranın herhangi bir yerinden parmağını geri çek. Noktalı çizgi ineceğin yeri gösterir. Ne kadar çok çekersen o kadar uzağa zıplarsın."),
            ("chicks", "#8793a6", "Yavruları topla", "Yavrulu buza inince yavrular sırtındaki sepete atlar. Her yavru 5 puan; her 4 yavru çarpanını bir artırır."),
            ("melt", "#4c9cc4", "Yavrular ağırdır", "Buz, üstüne inince erimeye başlar. Ne kadar çok yavru taşırsan o kadar hızlı erir. Batmadan zıpla!"),
            ("aim", "#2b6f9c", "Ortayı hedefle", "Tam ortaya inersen Tam isabet (×3), yakınına inersen İyi (×2). Kenar da sayılır ama yalnız ×1."),
            ("fall", "#ff7a59", "Canlarına dikkat", "Buzu ıskalarsan ya da batan buzda kalırsan suya düşersin. Bir can ve bir yavru gider, sonra sıradaki buza yüzersin. Üç can da bitince oyun biter."),
            ("bear", "#ff7a59", "Kutup ayısına dikkat", "Bazı buzlarda kutup ayısı durur. Oraya inersen seni suya iter. Yanında her zaman aynı zıplamayla varabileceğin başka bir buz vardır."),
            ("heart", "#ff7a59", "Canını geri al", "Bir can kaybettiysen küçük, salınan bir buzda kalp belirir. Üstüne inersen canın geri gelir."),
            ("frost", "#5fa9cc", "Kum saati: yavaş erime", "Kum saatine inersen 6 saniye boyunca bütün buzlar çok daha yavaş erir."),
            ("trampoline", "#6fae2e", "Trambolin: sonraki seviye", "Her seviye erimeyen trambolinli bir buzla biter. Üstüne çık, nişan çizgin yeşile döner: uzun boşluğun üstünden sonraki seviyeye zıpla. Trambolin olmadan o boşluk geçilmez."),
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
        "mark": "Support", "h1": "Floelings Support",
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
        "mark": "Destek", "h1": "Floelings Destek",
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
    "en": {"mark": "Privacy", "heading": "### 16.2", "description": "What data Floelings handles, where it is stored and your rights.",
           "updated": "Last updated", "contact": "Contact",
           "re": r"\*\*(.+?)\*\* · Last updated: (.+?) · Contact: (.+)"},
    "tr": {"mark": "Gizlilik", "heading": "### 16.1", "description": "Floelings'in hangi verileri işlediği, nerede sakladığı ve haklarınız.",
           "updated": "Son güncelleme", "contact": "İletişim",
           "re": r"\*\*(.+?)\*\* · Son güncelleme: (.+?) · İletişim: (.+)"},
}

PAGES = ["index.html", "guide.html", "support.html", "privacy.html"]
NAV = [("index.html", "home"), ("guide.html", "guide"), ("support.html", "support"), ("privacy.html", "privacy")]

# ---------------------------------------------------------------- oyunun çizimleri (SVG)
# Kaynak: floelings/Floelings/UI/StartScene.swift ve IceLettering.swift (1024×1024 ikon koordinatları, aynı sayılar).


def oval(x, y, w, h, fill, extra=""):
    return f'<ellipse cx="{x + w / 2:g}" cy="{y + h / 2:g}" rx="{w / 2:g}" ry="{h / 2:g}" fill="{fill}"{extra}/>'


FLOE_TOP = "M180 703C180 655 255 625 340 612C450 595 590 592 690 606C780 619 854 655 854 703C854 790 740 846 610 846C480 846 330 828 270 795C215 765 180 745 180 703Z"


def floe_art() -> str:
    side = "".join(f'<path transform="translate(0 {d})" d="{FLOE_TOP}" fill="{"#63adc9" if d > 28 else "#7fc1dc"}"/>' for d in range(56, 1, -6))
    return (
        '<linearGradient id="floeG" gradientUnits="userSpaceOnUse" x1="300" y1="620" x2="760" y2="840"><stop stop-color="#fff"/><stop offset="1" stop-color="#eef8fc"/></linearGradient>'
        + oval(74, 600, 876, 376, "none", ' stroke="#fff" stroke-opacity=".18" stroke-width="4"')
        + oval(118, 606, 788, 338, "none", ' stroke="#fff" stroke-opacity=".32" stroke-width="5"')
        + oval(146, 656, 732, 270, "#062640", ' fill-opacity=".3"') + side
        + f'<path d="{FLOE_TOP}" fill="url(#floeG)" stroke="#fff" stroke-width="3"/>'
        + oval(307, 768, 82, 30, "#bde5f4") + oval(588, 772, 100, 36, "#bde5f4")
        + '<path d="M718 748L742 764L728 778L748 800" fill="none" stroke="#5fa9cc" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def penguin_art() -> str:
    dark, feet = "#1b2433", "#ff9f2e"
    flipper = '<path d="M405 460C365 466 322 525 322 578C322 600 330 613 345 613C375 613 398 595 405 570Z" fill="#1b2433"/>'
    eyes = "".join(oval(x, 399, 36, 40, dark) + oval(x + 17, 405, 14, 14, "#fff") + oval(x + 9, 423, 6, 6, "#fff") for x in (456, 532))
    return (
        '<linearGradient id="penG" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#2a3750"/><stop offset="1" stop-color="#1b2433"/></linearGradient>'
        + oval(420, 722, 184, 26, "#bde5f4", ' fill-opacity=".7"') + flipper + f'<g transform="translate(1024 0) scale(-1 1)">{flipper}</g>'
        + oval(419, 698, 86, 42, feet) + oval(519, 698, 86, 42, feet)
        + '<path d="M512 344C445 344 405 385 400 437C386 485 373 530 373 580C373 668 425 712 512 712C599 712 651 668 651 580C651 530 638 485 624 437C619 385 579 344 512 344Z" fill="url(#penG)"/>'
        + oval(412, 478, 200, 218, "#fff") + oval(419, 374, 112, 104, "#fff") + oval(493, 374, 112, 104, "#fff") + oval(438, 408, 148, 100, "#fff")
        + oval(429, 440, 37, 22, "#ffaebc") + oval(558, 440, 37, 22, "#ffaebc") + eyes
        + f'<path d="M486 441Q512 430 538 441Q536 466 512 478Q488 466 486 441Z" fill="{feet}"/>'
    )


def chick_art() -> str:
    dark, beak = "#1b2433", "#ff9f2e"

    def turned(x, y, angle, shape):
        return f'<g transform="translate({x} {y}) rotate({angle})">{shape}</g>'

    eyes = "".join(oval(x, 631, 18, 20, dark) + oval(x + 8, 634, 7, 7, "#fff") for x in (265, 299))
    return (
        '<linearGradient id="chkG" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#b0bdcb"/><stop offset="1" stop-color="#8793a6"/></linearGradient>'
        + oval(248, 714, 94, 24, "#bde5f4", ' fill-opacity=".7"')
        + "".join(turned(x, 598, a, oval(-8, -20, 16, 36, "#9aa3ae")) for x, a in ((284, -8), (302, 14)))
        + "".join(turned(x, 666, a, oval(-15, -30, 30, 60, "#8793a6")) for x, a in ((232, 28), (354, -28)))
        + oval(255, 711, 38, 20, beak) + oval(297, 709, 38, 20, beak)
        + oval(230, 592, 124, 126, "url(#chkG)") + oval(250, 612, 83, 68, "#eef8fc")
        + oval(253, 651, 18, 11, "#ffaebc") + oval(312, 651, 18, 11, "#ffaebc") + eyes
        + f'<path d="M281 650Q292 645 303 650Q302 661 292 667Q282 661 281 650Z" fill="{beak}"/>'
    )


def raft() -> str:
    chick = chick_art()
    return f"""<div class="raft" aria-hidden="true"><div class="bob"><svg class="rise-raft" viewBox="0 0 1024 1024">
        {floe_art()}
        {penguin_art()}
        <g class="hatch" style="--feet: 292px 728px">{chick}</g>
        <g transform="translate(442 9) translate(292 728) scale(.93) translate(-292 -728)"><g class="hatch" style="--feet: 292px 728px">{chick}</g></g>
      </svg></div></div>"""


def crew(chicks: int) -> str:
    """FloeCrew: levhanın üstünde duran penguen ve yavrular."""
    c = chick_art()
    extra = (c if chicks else "") + (f'<g transform="translate(442 9)">{c}</g>' if chicks > 1 else "")
    return f'<svg class="crew" aria-hidden="true" viewBox="200 338 624 412">{penguin_art()}{extra}</svg>'


def wordmark(text: str, size: int, tag: str) -> str:
    """IceWordmark: kalın yan yüz, eriyen alt yarı, çatlaklar, dalgalı dizilim."""
    lifts = [0, 0.03, -0.02, 0.04, 0]
    depth = max(4, round(size * 0.11))
    w, base = round(len(text) * size * 0.63 + size * 0.3), round(size * 1.0)
    h = base + round(size * 0.28) + depth
    spans, prev = "", 0.0
    for i, ch in enumerate(text):
        lift = lifts[i % 5] * size
        spans += f'<tspan dy="{prev - lift:.2f}">{html.escape(ch) if ch != " " else "&#160;"}</tspan>'
        prev = lift
    layers = f'<use href="#wm" y="{depth + 2}" fill="#0c3256"/>'
    layers += "".join(f'<use href="#wm" y="{d}" fill="{"#63adc9" if d > depth / 2 else "#7fc1dc"}"/>' for d in range(depth, 0, -1))
    layers += '<use href="#wm" fill="url(#wmG)"/>'
    x0, tw = w * 0.07, w * 0.86
    y0, th = base - size * 0.95, size * 1.19
    cracks = "".join("M" + "L".join(f"{x0 + tw * x:.1f} {y0 + th * y:.1f}" for x, y in c) for c in (
        ((0.035, 0.2), (0.06, 0.36), (0.04, 0.46), (0.065, 0.6)), ((0.4, 0.4), (0.425, 0.52), (0.405, 0.62), (0.43, 0.75)),
        ((0.7, 0.45), (0.685, 0.56), (0.71, 0.66), (0.695, 0.78)), ((0.94, 0.38), (0.925, 0.5), (0.95, 0.6))))
    label = f' aria-label="{html.escape(text)}"' if tag.startswith("h") else ' aria-hidden="true"'
    return f"""<{tag} class="wordmark" style="--ww: {w}px"{label}><svg aria-hidden="true" viewBox="0 0 {w} {h}">
      <defs>
        <text id="wm" x="{w / 2:g}" y="{base}" font-size="{size}" letter-spacing="{size * 0.01:g}" text-anchor="middle">{spans}</text>
        <linearGradient id="wmG" gradientUnits="userSpaceOnUse" x1="0" y1="{y0:g}" x2="0" y2="{y0 + th:g}"><stop offset=".2" stop-color="#fff"/><stop offset=".54" stop-color="#eef8fc"/><stop offset=".56" stop-color="#bde5f4"/><stop offset=".95" stop-color="#7fd0f0"/></linearGradient>
        <clipPath id="wmC"><use href="#wm"/></clipPath>
      </defs>
      {layers}
      <path clip-path="url(#wmC)" d="{cracks}" fill="none" stroke="#5fa9cc" stroke-opacity=".75" stroke-width="{max(1.5, size * 0.03):g}" stroke-linecap="round" stroke-linejoin="round"/>
    </svg></{tag}>"""


def world() -> str:
    def ridge(points):
        return "M" + "L".join(f"{x} {y}" for x, y in points) + "Z"

    left = [(-1400, 70), (-900, 34), (-640, 62), (-400, 70), (-180, 20), (-60, 60), (98, 14), (185, 46), (274, 0), (365, 70)]
    right = [(675, 70), (768, 16), (848, 48), (940, 22), (1090, 58), (1210, 12), (1420, 70), (1660, 30), (1920, 64), (2420, 70)]
    glints = [(8, 4, 52), (78, 5, 46), (16, 10, 34), (86, 12, 30), (5, 36, 44), (70, 38, 56), (30, 45, 38), (82, 50, 42), (10, 52, 50),
              (90, 82, 44), (4, 100, 52), (60, 124, 40), (93, 150, 50), (3, 176, 36), (48, 205, 46), (88, 236, 40), (7, 260, 50)]
    marks = "".join(f'<i style="--x:{x};--y:{y}svh;--w:{w};--p:{(x * 7 % 10) / 10:g}"></i>' for x, y, w in glints)
    return f"""  <div class="world" aria-hidden="true">
    <div class="sky">
      <svg class="mountains" viewBox="0 0 1024 70"><path d="{ridge(left)}{ridge(right)}" fill="#8fa9bf" fill-opacity=".75"/></svg>
      <div class="sun"></div>
    </div>
    <div class="sea"><canvas class="waves"></canvas><div class="glints">{marks}</div></div>
  </div>"""


_S = 'fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"'
_HEART = "M12 21.2C5 16 1.5 12.2 1.5 7.9 1.5 4.6 4 2.2 7 2.2c2 0 3.9 1.1 5 3 1.1-1.9 3-3 5-3 3 0 5.5 2.4 5.5 5.7 0 4.3-3.5 8.1-10.5 13.3Z"
ICONS = {
    "play": '<path d="M5 3.6c0-1.6 1.700-2.500 3.100-1.700l13 8.100c1.300.8 1.300 2.700 0 3.500l-13 8.100C6.700 22.500 5 21.500 5 20Z"/>',
    "prev": f'<path d="M21 12H4M11 5l-7 7 7 7" {_S}/>',
    "next": f'<path d="M3 12h17M13 5l7 7-7 7" {_S}/>',
    "question": '<path fill-rule="evenodd" d="M12 1a11 11 0 1 0 0 22 11 11 0 0 0 0-22Zm-1.300 12.800c0-3.100 3-3.200 3-5.200 0-1-.7-1.600-1.800-1.600s-1.800.6-2.100 1.700l-2.300-.6C8 6 9.700 4.700 12 4.700c2.500 0 4.300 1.500 4.300 3.800 0 3.200-3.100 3.400-3.100 5.300Zm1.300 5a1.600 1.600 0 1 1 0-3.200 1.600 1.600 0 0 1 0 3.200Z"/>',
    "hop": f'<path d="M9 13V5.500a1.800 1.800 0 0 1 3.600 0V11l5.400 1.200c1.500.3 2.500 1.600 2.300 3.100l-.6 4c-.2 1.600-1.500 2.700-3.100 2.700h-4c-1 0-2-.5-2.600-1.300L6 15.500c-1-1.600.8-3.200 2.200-2Z"/><path d="M3 8.500a7.500 7.500 0 0 1 4-6.500M14.500 2c2 .8 3.500 2.600 4 4.800" {_S}/>',
    "chicks": '<path fill-rule="evenodd" d="M12 3c5 0 8.500 4 8.500 9.500S17 22 12 22s-8.500-4-8.500-9.500S7 3 12 3ZM8.700 9a1.600 1.600 0 1 0 0 3.200 1.600 1.600 0 0 0 0-3.200Zm6.600 0a1.600 1.600 0 1 0 0 3.200 1.600 1.600 0 0 0 0-3.200ZM12 11.800l-2.300 1.500L12 16.500l2.300-3.200ZM11 .5h2L12.600 4h-1.200Z"/>',
    "melt": '<path d="M12 1.500c4 5 7.500 9 7.500 13.200a7.500 7.500 0 0 1-15 0C4.500 10.500 8 6.500 12 1.500Z"/>',
    "aim": f'<circle cx="12" cy="12" r="7.500" {_S}/><path d="M12 1.500v6M12 16.500v6M1.500 12h6M16.500 12h6" {_S}/>',
    "fall": f'<path d="{_HEART}"/><path d="M2 2l20 20" stroke="#fff" stroke-width="6"/><path d="M2 2l20 20" {_S}/>',
    "bear": '<ellipse cx="4.200" cy="11" rx="2.500" ry="3.300"/><ellipse cx="9" cy="5.500" rx="2.500" ry="3.500"/><ellipse cx="15" cy="5.500" rx="2.500" ry="3.500"/><ellipse cx="19.800" cy="11" rx="2.500" ry="3.300"/><path d="M12 11c3 0 6.500 4.500 6.500 7.500 0 2-1.500 3-3 3-1.300 0-2.300-.6-3.500-.6s-2.200.6-3.500.6c-1.500 0-3-1-3-3C5.500 15.500 9 11 12 11Z"/>',
    "heart": f'<path d="{_HEART}"/>',
    "frost": '<path fill-rule="evenodd" d="M5.500 1.500h13a1.300 1.300 0 0 1 0 2.600h-.6c0 3.700-1.700 6-4 7.900 2.300 1.900 4 4.200 4 7.900h.6a1.300 1.300 0 0 1 0 2.600h-13a1.300 1.300 0 0 1 0-2.600h.6c0-3.700 1.700-6 4-7.900-2.300-1.900-4-4.200-4-7.900h-.6a1.300 1.300 0 0 1 0-2.600ZM8.600 4.300c.1 1.500.5 2.600 1.200 3.600h4.400c.7-1 1.100-2.100 1.200-3.600Z"/>',
    "trampoline": '<path fill-rule="evenodd" d="M12 1a11 11 0 1 0 0 22 11 11 0 0 0 0-22Zm0 4.500 5.500 6-1.900 1.700-2.300-2.500V18h-2.600v-7.300l-2.300 2.500-1.900-1.700Z"/>',
}


def icon(name: str, cls: str = "icon") -> str:
    return f'<svg class="{cls}" aria-hidden="true" viewBox="0 0 24 24" fill="currentColor">{ICONS[name]}</svg>'


def ice_button(inner: str, href: str = "", cls: str = "") -> str:
    tag, attr = ("a", f' href="{href}"') if href else ("span", "")
    return f'<{tag} class="ice-btn {cls}"{attr}><span class="face">{inner}</span></{tag}>'


def panel(inner: str, cls: str = "", tag: str = "div") -> str:
    return f'<{tag} class="ice-panel {cls}"><div class="panel-in">{inner}</div></{tag}>'


def perched(inner: str, chicks: int, cls: str = "") -> str:
    return f'<section class="perched {cls}">{crew(chicks)}{panel(inner)}</section>'


def demo(lessons: str) -> str:
    return f'<div class="demo" aria-hidden="true"><canvas data-lesson="{lessons}" width="720" height="480"></canvas></div>'


# ---------------------------------------------------------------- iskelet


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def page(lang: str, name: str, title: str, description: str, main: str, game: bool = False) -> str:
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
    nav.append(f'        <li><a class="ice-btn compact" href="{other_href}" hreflang="{ui["other"]}" lang="{ui["other"]}" title="{ui["other_title"]}"><span class="face"><span>{ui["other_label"]}</span></span></a></li>')
    base = "https://git-muhammedunal.github.io/floelings-website/"
    en_abs = base + ("" if name == "index.html" else name)
    tr_abs = base + "tr/" + ("" if name == "index.html" else name)
    footer = " · ".join(f'<a href="{"./" if h == "index.html" else h}">{esc(ui[k])}</a>' for h, k in NAV[1:])
    script = f'\n  <script src="{a}assets/game.js?v={CSS_VERSION}" defer></script>' if game else ""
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
  <script src="{a}assets/ice.js?v={CSS_VERSION}" defer></script>{script}
</head>
<body{' class="home"' if name == "index.html" else ""}>
{world()}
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


def text_block(h: str, p: str) -> str:
    return f"<h2>{esc(h)}</h2><p>{esc(p)}</p>"


def build_index(lang: str) -> str:
    t = INDEX[lang]
    play = ice_button(f"<span>{esc(t['cta'])}</span>", cls="large melted")  # yayından sonra href ile App Store bağlantısı olur
    how = ice_button(f'{icon("question")}<span>{esc(UI[lang]["guide"])}</span>', "guide.html")
    demos = ["hop", "chicks", "bear heart frost trampoline"]
    features = "\n".join(
        f'      <section class="feature">\n        <div class="rise">{demo(d)}</div>\n        <div class="rise">{panel(text_block(h, p))}</div>\n      </section>'
        for d, (h, p) in zip(demos, t["cards"])
    )
    trio = "\n".join(f'        <div class="rise">{panel(text_block(h, p))}</div>' for h, p in t["cards"][3:])
    lh, lp = t["link_card"]
    main = f"""  <header class="hero">
    <div class="title">
      {wordmark("Floelings", 60, "h1")}
      <p class="sunlit"><span>{esc(t['tagline'])}</span></p>
    </div>
    {raft()}
    <div class="controls">
      {play}
      {how}
    </div>
  </header>

  <main class="wrap">
    <div class="features">
      {perched(text_block(t['h1'], t['lead']), 2, "intro rise")}
{features}
      <div class="trio">
{trio}
      </div>
      {perched(text_block(lh, lp) + how.replace('ice-btn "', 'ice-btn tinted"'), 1, "intro rise")}
    </div>
  </main>"""
    return page(lang, "index.html", t["title"], t["description"], main, game=True)


def build_guide(lang: str) -> str:
    t = GUIDE[lang]
    pages = "\n".join(
        f'      <section class="lesson" style="--tint: {c}"><div>{demo(k)}{panel(f"<h2>{icon(k, str())}<span>{esc(h)}</span></h2><p>{esc(p)}</p>")}</div></section>'
        for k, c, h, p in t["steps"]
    )
    dots = "".join(f'<button type="button" aria-label="{t["page"]} {i}"></button>' for i in range(1, len(t["steps"]) + 1))
    tips = "".join(f"<li>{esc(x)}</li>" for x in t["tips"])
    tips_panel = panel(f"<h2>{esc(t['tips_h'])}</h2><ul>{tips}</ul>")
    main = f"""  <main class="page">
    {wordmark(t['h1'], 44, "h1")}
    <div class="pager" tabindex="0">
{pages}
    </div>
    <div class="dots">{dots}</div>
    <div class="next-row"><button type="button" class="ice-btn large prev" aria-label="{esc(t['prev'])}"><span class="face">{icon("prev")}</span></button><a class="ice-btn large next" href="./"><span class="face"><span class="a"><span>{esc(t['next'])}</span>{icon("next")}</span><span class="b">{icon("play")}<span>{esc(t['play'])}</span></span></span></a></div>
    <div class="tips"><div class="rise">{tips_panel}</div></div>
  </main>"""
    return page(lang, "guide.html", t["title"], t["description"], main, game=True)


def sheet(mark: str, body: str) -> str:
    return f"""  <main class="wrap page">
    {wordmark(mark, 44, "div")}
    <article class="ice-panel sheet"><div class="panel-in">
{body}
    </div></article>
  </main>"""


def build_support(lang: str) -> str:
    t = SUPPORT[lang]
    faq = "\n\n".join(f"      <dt>{esc(q)}</dt>\n      <dd>{a}</dd>" for q, a in t["faq"])
    main = sheet(t["mark"], f"""    <h1>{esc(t['h1'])}</h1>
    <p class="meta">{t['meta']}</p>

    <div class="contact">
      <p class="mail"><a href="mailto:{EMAIL}">{EMAIL}</a></p>
      <p>{esc(t['reply'])}</p>
    </div>

    <h2>{esc(t['faq_h'])}</h2>
    <dl class="faq">
{faq}
    </dl>""")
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
    main = sheet(cfg["mark"], f"""    <h1>{esc(title)}</h1>
    <p class="meta">{cfg['updated']}: {esc(updated)} · {cfg['contact']}: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
    {body}""")
    return page(lang, "privacy.html", title, cfg["description"], main)


BUILDERS = {"index.html": build_index, "guide.html": build_guide, "support.html": build_support, "privacy.html": build_privacy}

for lang in ("en", "tr"):
    folder = ROOT if lang == "en" else ROOT / "tr"
    folder.mkdir(exist_ok=True)
    for name in PAGES:
        (folder / name).write_text(BUILDERS[name](lang), encoding="utf-8")
        print(f"{'' if lang == 'en' else 'tr/'}{name}")
