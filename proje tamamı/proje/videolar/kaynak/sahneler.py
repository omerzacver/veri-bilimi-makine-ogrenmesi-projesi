"""İki video için sahne arka planlarını (1920x1080) ve altyazı katmanlarını (1280x720) çizer."""
import math, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = Path("/home/claude/medya/kareler"); OUT.mkdir(parents=True, exist_ok=True)
FIG = Path("/home/claude/proje/repo/reports/figures")
EKR = Path("/home/claude/video/test")
FD = "/usr/share/fonts/opentype/inter/"
def F(w, s): return ImageFont.truetype(FD + {"l": "Inter-Light.otf", "r": "Inter-Regular.otf", "m": "Inter-Medium.otf",
                                               "s": "Inter-SemiBold.otf", "b": "Inter-Bold.otf"}[w], s)
W, H = 1920, 1080

# ------------------------------------------------------------------ yardımcılar
def dikey_gradyan(c1, c2, w=W, h=H):
    im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / (h - 1); d.line([(0, y), (w, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(c1, c2)))
    return im

def sigdir(img, kutu, kenar=None, golge=True, yaricap=18):
    x0, y0, x1, y1 = kutu
    g = img.copy(); g.thumbnail((x1 - x0, y1 - y0), Image.LANCZOS)
    return g

def yapistir(zemin, resim, kutu, arka="white", pad=18, yaricap=22, golge=True):
    x0, y0, x1, y1 = kutu
    r = resim.convert("RGB"); r.thumbnail((x1 - x0 - 2 * pad, y1 - y0 - 2 * pad), Image.LANCZOS)
    kw, kh = r.width + 2 * pad, r.height + 2 * pad
    kx, ky = x0 + (x1 - x0 - kw) // 2, y0 + (y1 - y0 - kh) // 2
    if golge:
        s = Image.new("RGBA", zemin.size, (0, 0, 0, 0)); ImageDraw.Draw(s).rounded_rectangle(
            [kx + 6, ky + 14, kx + kw + 6, ky + kh + 14], yaricap, fill=(0, 0, 0, 70))
        s = s.filter(ImageFilter.GaussianBlur(16)); zemin.paste(s, (0, 0), s)
    m = Image.new("L", (kw, kh), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, kw - 1, kh - 1], yaricap, fill=255)
    kart = Image.new("RGB", (kw, kh), arka); kart.paste(r, (pad, pad)); zemin.paste(kart, (kx, ky), m)
    return (kx, ky, kx + kw, ky + kh)

def metin_kutu(d, xy, metin, font, renk, max_w, satir_ara=1.25, hiza="la"):
    kelimeler, satirlar, s = metin.split(), [], ""
    for k in kelimeler:
        t = (s + " " + k).strip()
        if d.textlength(t, font=font) <= max_w: s = t
        else: satirlar.append(s); s = k
    satirlar.append(s)
    x, y = xy; h = font.size * satir_ara
    for i, sat in enumerate(satirlar):
        d.text((x, y + i * h), sat, font=font, fill=renk, anchor=hiza)
    return y + len(satirlar) * h

def altyazi(metin, ad, stil):
    im = Image.new("RGBA", (1280, 720), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = F("m", 25); maxw = 1040
    kel, sat, s = metin.split(), [], ""
    for k in kel:
        t = (s + " " + k).strip()
        if d.textlength(t, font=f) <= maxw: s = t
        else: sat.append(s); s = k
    sat.append(s)
    lh = 34; bh = len(sat) * lh + 26; bw = max(d.textlength(x, font=f) for x in sat) + 48
    x0 = (1280 - bw) / 2; y0 = 720 - 36 - bh
    if stil == "vlog":
        d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 14, fill=(20, 16, 14, 190))
        renk = (255, 250, 242)
    else:
        d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 12, fill=(255, 255, 255, 235))
        renk = (20, 33, 61)
    for i, x in enumerate(sat):
        d.text((640, y0 + 13 + i * lh + lh / 2), x, font=f, fill=renk, anchor="mm")
    im.save(OUT / f"alt_{ad}.png")

# ====================================================================== VLOG
KREM, TURUNCU, KAHVE, KOYU = (246, 239, 228), (232, 100, 60), (120, 78, 50), (40, 30, 26)

def vlog_cerceve(saat=None, etiket=None):
    im = dikey_gradyan((250, 236, 214), (238, 214, 190)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, 50, 230, 104], 27, fill=TURUNCU); d.text((145, 77), "● VLOG", font=F("b", 28), fill="white", anchor="mm")
    if saat:
        d.text((W - 70, 77), saat, font=F("s", 40), fill=KOYU, anchor="rm")
    if etiket:
        d.text((260, 77), etiket, font=F("m", 28), fill=KAHVE, anchor="lm")
    return im, d

def masa_cizimi(im, ekran_metni=None, kahve=True, gece=False):
    d = ImageDraw.Draw(im)
    # pencere
    pc = (60, 70, 110) if gece else (170, 215, 240)
    d.rounded_rectangle([1240, 170, 1760, 560], 18, fill=pc, outline=(255, 255, 255), width=14)
    d.line([1500, 170, 1500, 560], fill="white", width=10); d.line([1240, 365, 1760, 365], fill="white", width=10)
    if gece:
        d.ellipse([1590, 210, 1660, 280], fill=(250, 240, 200))
    else:
        d.ellipse([1580, 215, 1680, 315], fill=(255, 214, 120))
    # masa
    d.rectangle([0, 760, W, H], fill=(186, 134, 92)); d.rectangle([0, 740, W, 770], fill=(160, 110, 74))
    # laptop
    d.rounded_rectangle([420, 330, 1180, 740], 24, fill=(52, 52, 58))
    d.rounded_rectangle([450, 360, 1150, 712], 10, fill=(250, 250, 248))
    d.polygon([(340, 740), (1260, 740), (1300, 790), (300, 790)], fill=(90, 90, 98))
    if ekran_metni:
        metin_kutu(d, (800, 470), ekran_metni, F("s", 46), (30, 30, 30), 620, hiza="ma")
    if kahve:
        d.rounded_rectangle([1360, 610, 1500, 760], 18, fill=(255, 255, 255)); d.rectangle([1360, 610, 1500, 640], fill=TURUNCU)
        d.arc([1470, 640, 1550, 720], -90, 90, fill="white", width=16)
        for i, x in enumerate((1395, 1430, 1465)):
            d.line([(x, 590), (x + 12, 560), (x - 4, 530), (x + 10, 500)], fill=(255, 255, 255), width=6, joint="curve")
    return im

def sayac_karti(d, x, y, ust, buyuk, alt=None, w=500, renk=KOYU):
    d.rounded_rectangle([x, y, x + w, y + 230], 26, fill="white")
    d.text((x + 34, y + 34), ust, font=F("s", 24), fill=KAHVE)
    d.text((x + 34, y + 74), buyuk, font=F("l", 84), fill=renk)
    if alt: d.text((x + 34, y + 176), alt, font=F("r", 24), fill=(140, 110, 90))

def vlog():
    S = {}
    im, d = vlog_cerceve("08:47", "Proje haftası · son gün")
    masa_cizimi(im, "Bugün: dönem projesinin son haftası", kahve=False)
    d.text((120, 200), "Bir veri bilimi öğrencisinin günü", font=F("b", 60), fill=KOYU, anchor="lm")
    S["v01"] = im
    im, d = vlog_cerceve("09:12", "Kahve + proje sorusu")
    masa_cizimi(im, "Bu video yüklenmeden önce kaç beğeni alır?")
    S["v02"] = im
    im, d = vlog_cerceve("09:40", "Veri: Kaggle · 10 ülke")
    d.text((120, 200), "Önce veri", font=F("b", 72), fill=KOYU)
    sayac_karti(d, 120, 340, "HAM KAYIT", "375.942", "günlük trend listeleri")
    sayac_karti(d, 700, 340, "TEKİL VİDEO", "208.685", "tekrarlar silindikten sonra", renk=TURUNCU)
    sayac_karti(d, 1280, 340, "ÜLKE", "10", "ABD, Kanada, Japonya…")
    for i, u in enumerate(["ABD", "İngiltere", "Kanada", "Almanya", "Fransa", "Rusya", "Meksika", "Hindistan", "Japonya", "Kore"]):
        x = 120 + (i % 5) * 340; y = 660 + (i // 5) * 90
        d.rounded_rectangle([x, y, x + 310, y + 66], 33, fill=(255, 255, 255)); d.text((x + 155, y + 33), u, font=F("m", 28), fill=KAHVE, anchor="mm")
    S["v03"] = im
    im, d = vlog_cerceve("11:05", "Temizlik zamanı")
    d.text((120, 200), "Veri temizliği", font=F("b", 72), fill=KOYU)
    huni = [("208.685", "başlangıç", 1500), ("−4.870", "beğenisi kapalı", 1250), ("−22.622", "ülkeler arası tekrar", 1000),
            ("−693", "hatalı / eski kayıt", 750), ("180.500", "temiz video", 600)]
    for i, (a, b, w) in enumerate(huni):
        x = (W - w) // 2; y = 300 + i * 105
        son = i in (0, len(huni) - 1)
        d.rounded_rectangle([x, y, x + w, y + 90], 20, fill=TURUNCU if i == len(huni) - 1 else ("white" if son else (255, 246, 236)))
        renk = "white" if i == len(huni) - 1 else KOYU
        d.text((W // 2 - 20, y + 45), a, font=F("s", 42), fill=renk, anchor="rm"); d.text((W // 2 + 20, y + 45), b, font=F("r", 30), fill=renk, anchor="lm")
    S["v04"] = im
    im, d = vlog_cerceve("12:20", "Günün dersi")
    d.text((W // 2, 215), "Veri sızıntısı", font=F("b", 80), fill=KOYU, anchor="mm")
    for i, (ad, ok) in enumerate([("ülke, kategori, saat", True), ("başlık, etiket, açıklama", True), ("izlenme sayısı", False), ("yorum, beğenmeme", False)]):
        y = 330 + i * 125
        d.rounded_rectangle([460, y, 1460, y + 105], 24, fill="white")
        d.ellipse([500, y + 22, 560, y + 82], fill=(40, 150, 90) if ok else (220, 60, 50))
        d.text((530, y + 52), "✓" if ok else "✗", font=F("b", 40), fill="white", anchor="mm")
        d.text((600, y + 52), ad, font=F("m", 40), fill=KOYU if ok else (170, 60, 50), anchor="lm")
        d.text((1420, y + 52), "yüklemeden önce" if ok else "sonradan oluşur", font=F("r", 28), fill=(140, 110, 90), anchor="rm")
    S["v05"] = im
    im, d = vlog_cerceve("13:30", "Öğle arası · grafikler")
    d.text((120, 200), "Açıklamada link olunca…", font=F("b", 64), fill=KOYU)
    for i, (et, v, r) in enumerate([("link yok", 500, (210, 190, 170)), ("link var", 2250, TURUNCU)]):
        x = 220 + i * 560; h = int(440 * v / 2250)
        d.rounded_rectangle([x, 840 - h, x + 400, 840], 24, fill=r)
        d.text((x + 200, 840 - h - 95), et, font=F("m", 36), fill=KAHVE, anchor="mm")
        d.text((x + 200, 840 - h - 45), f"≈ {v:,}".replace(",", "."), font=F("s", 48), fill=KOYU, anchor="mm")
    d.text((1530, 520), "4,5×", font=F("b", 130), fill=TURUNCU, anchor="mm"); d.text((1530, 620), "daha fazla medyan beğeni", font=F("r", 30), fill=KAHVE, anchor="mm")
    S["v06"] = im
    im, d = vlog_cerceve("17:45", "Modellerin yarışı")
    d.text((120, 200), "Test R² skoru", font=F("b", 72), fill=KOYU)
    for i, (ad, v) in enumerate([("Doğrusal Regresyon", .281), ("Polinomsal Regresyon", .306), ("Karar Ağacı", .377)]):
        y = 330 + i * 165; w = int(1100 * v / .4)
        d.text((120, y + 47), ad, font=F("m", 36), fill=KOYU, anchor="lm")
        d.rounded_rectangle([560, y, 560 + w, y + 95], 22, fill=TURUNCU if i == 2 else (215, 190, 165))
        d.text((560 + w + 30, y + 47), f"{v:.3f}".replace(".", ","), font=F("s", 44), fill=KOYU, anchor="lm")
    S["v07"] = im
    im, d = vlog_cerceve("20:10", "En sevdiğim kısım: uygulama")
    yapistir(im, Image.open(EKR / "ham_01.jpg").crop((0, 0, 1389, 825)), (80, 140, 960, 860), arka=(255, 255, 255))
    yapistir(im, Image.open(EKR / "ham_03.jpg").crop((0, 0, 1389, 825)), (960, 140, 1840, 860), arka=(255, 255, 255))
    S["v08"] = im
    im, d = vlog_cerceve("20:25", "Analiz hazır")
    yapistir(im, Image.open(FIG / "16_uygulama_test_sonucu.png"), (200, 130, 1720, 865))
    S["v09"] = im
    im, d = vlog_cerceve("23:02", "Günün özeti")
    masa_cizimi(im, None, kahve=True, gece=True)
    for i, a in enumerate(["veri", "temizlik", "analiz", "model", "uygulama"]):
        x = 470 + i * 140
    metin_kutu(d, (800, 420), "veri → temizlik → analiz → model → uygulama", F("s", 44), KOYU, 620, hiza="ma")
    d.text((120, 200), "Görüşmek üzere!", font=F("b", 72), fill=KOYU, anchor="lm")
    d.rounded_rectangle([780, 560, 1020, 640], 40, fill=TURUNCU); d.text((900, 600), "♥ Beğen", font=F("b", 34), fill="white", anchor="mm")
    S["v10"] = im
    return S

# ====================================================================== EĞİTİM
LACI, LACI2, SARI, ACIK = (18, 30, 56), (30, 48, 86), (255, 196, 61), (232, 238, 250)

def egitim_cerceve(no, baslik):
    im = dikey_gradyan(LACI, (12, 20, 40)); d = ImageDraw.Draw(im)
    for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=(24, 38, 68))
    for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=(24, 38, 68))
    d.text((80, 70), "DERS · Karar Ağacı ile Beğeni Tahmini", font=F("s", 26), fill=(150, 170, 210))
    if no:
        d.rounded_rectangle([80, 130, 180, 200], 14, fill=SARI); d.text((130, 165), f"{no:02d}", font=F("b", 40), fill=LACI, anchor="mm")
        d.text((210, 165), baslik, font=F("b", 56), fill="white", anchor="lm")
    return im, d

def egitim():
    S = {}
    im, d = egitim_cerceve(None, "")
    d.text((W // 2, 420), "YouTube videosu kaç beğeni alır?", font=F("b", 86), fill="white", anchor="mm")
    d.text((W // 2, 530), "Makine öğrenmesiyle adım adım tahmin", font=F("l", 46), fill=ACIK, anchor="mm")
    d.rounded_rectangle([W // 2 - 200, 620, W // 2 + 200, 690], 35, fill=SARI); d.text((W // 2, 655), "Karar Ağacı · Regresyon", font=F("s", 28), fill=LACI, anchor="mm")
    S["e01"] = im
    im, d = egitim_cerceve(1, "Bu bir regresyon problemi")
    for i, (bas, ornek, sec) in enumerate([("Sınıflandırma", "spam mı? evet / hayır", False), ("Regresyon", "kaç beğeni? → 12.500", True)]):
        x = 200 + i * 800
        d.rounded_rectangle([x, 330, x + 720, 800], 30, fill=LACI2 if not sec else (40, 64, 112), outline=SARI if sec else (60, 80, 120), width=6 if sec else 2)
        d.text((x + 360, 420), bas, font=F("b", 56), fill=SARI if sec else ACIK, anchor="mm")
        d.text((x + 360, 520), "çıktı: " + ("kategori" if i == 0 else "sayı"), font=F("r", 36), fill=ACIK, anchor="mm")
        d.text((x + 360, 640), ornek, font=F("m", 40), fill="white", anchor="mm")
    S["e02"] = im
    im, d = egitim_cerceve(2, "Girdiler: yalnızca yükleme öncesi")
    oz = [("ülke", "10 ülke"), ("kategori", "Müzik, Oyun…"), ("yükleme saati / günü", "yerel saat"), ("başlık", "uzunluk, BÜYÜK harf, ! ?"),
          ("etiket sayısı", "virgülle ayrılan"), ("açıklama", "uzunluk, link")]
    for i, (a, b) in enumerate(oz):
        x = 140 + (i % 3) * 560; y = 300 + (i // 3) * 270
        d.rounded_rectangle([x, y, x + 520, y + 230], 26, fill=LACI2)
        d.text((x + 36, y + 60), a, font=F("s", 42), fill="white"); d.text((x + 36, y + 140), b, font=F("r", 30), fill=(170, 190, 225))
    d.text((W - 80, 165), "hedef → beğeni sayısı", font=F("s", 40), fill=SARI, anchor="rm")
    S["e03"] = im
    im, d = egitim_cerceve(3, "Hedefin logaritmasını alıyoruz")
    yapistir(im, Image.open(FIG / "01_hist_likes_ham_ve_log.png"), (120, 240, 1800, 865))
    S["e04"] = im
    im, d = egitim_cerceve(4, "Karar ağacı veriyi sorularla böler")
    def dugum(x, y, t, yaprak=False):
        w = 420 if not yaprak else 330
        d.rounded_rectangle([x - w // 2, y - 55, x + w // 2, y + 55], 22, fill=SARI if yaprak else "white")
        d.text((x, y), t, font=F("s", 32), fill=LACI, anchor="mm")
    cizgi = lambda a, b: d.line([a, b], fill=(150, 170, 210), width=6)
    cizgi((960, 320), (560, 500)); cizgi((960, 320), (1360, 500))
    cizgi((560, 540), (360, 700)); cizgi((560, 540), (760, 700)); cizgi((1360, 540), (1160, 700)); cizgi((1360, 540), (1560, 700))
    dugum(960, 300, "Açıklamada link var mı?")
    dugum(560, 520, "Ülke: ABD / İngiltere?"); dugum(1360, 520, "Kategori: Müzik?")
    for x, t in [(360, "≈ 900"), (760, "≈ 3.100"), (1160, "≈ 6.800"), (1560, "≈ 22.000")]: dugum(x, 730, t, yaprak=True)
    for (x, y), t in [((720, 400), "hayır"), ((1200, 400), "evet")]: d.text((x, y), t, font=F("m", 28), fill=(170, 190, 225), anchor="mm")
    d.text((W // 2, 840), "örnek gösterim  ·  yaprak = o gruptaki benzer videoların ortalama beğenisi", font=F("r", 32), fill=ACIK, anchor="mm")
    S["e05"] = im
    im, d = egitim_cerceve(5, "Aşırı öğrenme (overfitting)")
    yapistir(im, Image.open(FIG / "10_asiri_ogrenme_derinlik.png"), (200, 235, 1720, 865))
    S["e06"] = im
    im, d = egitim_cerceve(6, "GridSearch + 5 katlı çapraz doğrulama")
    yapistir(im, Image.open(FIG / "11_gridsearch_agac.png"), (100, 235, 1150, 865))
    for i, (a, b) in enumerate([("max_depth", "25"), ("min_samples_leaf", "30"), ("CV R²", "0,367")]):
        y = 270 + i * 195
        d.rounded_rectangle([1220, y, 1800, y + 170], 24, fill=LACI2)
        d.text((1260, y + 50), a, font=F("m", 32), fill=(170, 190, 225)); d.text((1260, y + 100), b, font=F("b", 58), fill=SARI)
    S["e07"] = im
    im, d = egitim_cerceve(7, "Test seti sonuçları")
    yapistir(im, Image.open(FIG / "12_model_karsilastirma.png"), (100, 240, 1820, 865))
    S["e08"] = im
    im, d = egitim_cerceve(8, "Model en çok neye bakıyor?")
    yapistir(im, Image.open(FIG / "15_ozellik_onemi.png"), (380, 235, 1540, 865))
    S["e09"] = im
    im, d = egitim_cerceve(9, "Dürüst model = gerçekçi model")
    for i, (ad, r2, ok) in enumerate([("İzlenme sayısıyla", "çok yüksek R²", False), ("Yalnızca yükleme öncesi", "R² = 0,377", True)]):
        x = 200 + i * 800
        d.rounded_rectangle([x, 330, x + 720, 800], 30, fill=LACI2, outline=(220, 70, 60) if not ok else SARI, width=6)
        d.text((x + 360, 430), ad, font=F("b", 46), fill="white", anchor="mm")
        d.text((x + 360, 560), r2, font=F("l", 62), fill=ACIK, anchor="mm")
        d.text((x + 360, 690), "kopya (sızıntı)" if not ok else "tahmin yüklemeden önce", font=F("s", 36), fill=(240, 110, 100) if not ok else SARI, anchor="mm")
    S["e10"] = im
    im, d = egitim_cerceve(None, "")
    d.text((W // 2, 420), "Teşekkürler!", font=F("b", 96), fill="white", anchor="mm")
    d.text((W // 2, 530), "github.com/omerzacver/veri-bilimi-makine-ogrenmesi-projesi", font=F("r", 38), fill=ACIK, anchor="mm")
    d.text((W // 2, 640), "Ömer Yasin Ekici · 363425022", font=F("m", 34), fill=SARI, anchor="mm")
    S["e11"] = im
    return S

if __name__ == "__main__":
    import json
    metinler = dict(l.split("|", 1) for l in Path("/home/claude/medya/kaynak/seslendirme.txt").read_text(encoding="utf-8-sig").splitlines() if "|" in l)
    for ad, im in {**vlog(), **egitim()}.items():
        im.save(OUT / f"bg_{ad}.png")
        altyazi(metinler[ad], ad, "vlog" if ad.startswith("v") else "egitim")
    print("ok", len(list(OUT.glob("bg_*.png"))))
