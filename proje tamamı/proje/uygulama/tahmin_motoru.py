"""
YouTube Beğeni Tahmini — Tahmin Motoru
Ömer Yasin Ekici (363425022)

Eğitilmiş Karar Ağacı modelini (model_agaci.json) yükler ve
kullanıcının girdiği ham video bilgilerinden beğeni tahmini yapar.

Sadece Python'un standart kütüphanesini kullanır (ek kurulum gerekmez).
Özellik hesaplamaları, notebooks/01_veri_hazirlama_ve_eda.ipynb içindeki
özellik üretimiyle birebir aynıdır.
"""
import json
import math
import re
from pathlib import Path

GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]

ULKELER = {
    "US": "ABD", "GB": "İngiltere", "CA": "Kanada", "DE": "Almanya", "FR": "Fransa",
    "RU": "Rusya", "MX": "Meksika", "IN": "Hindistan", "JP": "Japonya", "KR": "Güney Kore",
}

KATEGORILER_TR = {
    "Autos & Vehicles": "Otomobil & Araçlar", "Comedy": "Komedi", "Education": "Eğitim",
    "Entertainment": "Eğlence", "Film & Animation": "Film & Animasyon", "Gaming": "Oyun",
    "Howto & Style": "Nasıl Yapılır & Stil", "Music": "Müzik", "News & Politics": "Haber & Politika",
    "Nonprofits & Activism": "Aktivizm & STK", "People & Blogs": "İnsanlar & Bloglar",
    "Pets & Animals": "Evcil Hayvanlar", "Science & Technology": "Bilim & Teknoloji",
    "Shows": "Programlar", "Sports": "Spor", "Travel & Events": "Seyahat & Etkinlikler", "Other": "Diğer",
}


def gun_dilimi(saat):
    if 6 <= saat < 12:
        return "Sabah"
    if 12 <= saat < 18:
        return "Öğlen"
    if 18 <= saat < 24:
        return "Akşam"
    return "Gece"


def buyuk_harf_kelime_var_mi(baslik):
    for kelime in re.findall(r"\w+", baslik):
        harfler = [c for c in kelime if c.isalpha()]
        if len(harfler) >= 2 and all(c.isupper() for c in harfler):
            return 1
    return 0


def etiket_sayisi(etiketler):
    """Etiketler virgül veya | ile ayrılmış olabilir."""
    parcalar = re.split(r"[|,\n]", etiketler or "")
    return len([p for p in parcalar if p.strip()])


def ozellikleri_hesapla(ulke, kategori, saat, gun_no, baslik, etiketler, aciklama, yorumlar_kapali=False):
    """Kullanıcının girdiği ham bilgilerden modelin beklediği 14 özelliği üretir."""
    baslik = baslik or ""
    aciklama = aciklama or ""
    saat = int(saat)
    gun_no = int(gun_no)
    return {
        "country": ulke,
        "category_name": kategori,
        "time_of_day": gun_dilimi(saat),
        "publish_hour": saat,
        "publish_day_of_week": gun_no,
        "tag_count": etiket_sayisi(etiketler),
        "title_length": len(baslik),
        "title_word_count": len(baslik.split()),
        "desc_length": len(aciklama),
        "is_weekend": int(gun_no >= 5),
        "has_uppercase_word": buyuk_harf_kelime_var_mi(baslik),
        "has_punctuation": int(bool(re.search(r"[!?！？]", baslik))),
        "has_link": int("http" in aciklama.lower()),
        "comments_disabled": int(bool(yorumlar_kapali)),
    }


class TahminMotoru:
    def __init__(self, json_yolu):
        veri = json.loads(Path(json_yolu).read_text(encoding="utf-8"))
        self.kategorik = veri["kategorik"]
        self.sayisal = veri["sayisal"]
        a = veri["agac"]
        self.sol, self.sag = a["sol"], a["sag"]
        self.ozellik, self.esik, self.deger = a["ozellik"], a["esik"], a["deger"]
        self.q25 = {int(k): v for k, v in a["q25"].items()}
        self.q75 = {int(k): v for k, v in a["q75"].items()}
        self.bilgi = veri.get("bilgi", {})

    @property
    def ulkeler(self):
        return self._degerler("country")

    @property
    def kategoriler(self):
        return self._degerler("category_name")

    def _degerler(self, sutun):
        for k in self.kategorik:
            if k["sutun"] == sutun:
                return k["degerler"]
        return []

    def _vektor(self, oz):
        x = []
        for k in self.kategorik:
            deger = str(oz[k["sutun"]])
            x.extend(1.0 if deger == d else 0.0 for d in k["degerler"])
        for s in self.sayisal:
            v = float(oz[s["sutun"]])
            if s["log1p"]:
                v = math.log1p(v)
            x.append((v - s["ortalama"]) / s["olcek"])
        return x

    def _yaprak(self, oz):
        x = self._vektor(oz)
        dugum = 0
        while self.sol[dugum] != -1:
            dugum = self.sol[dugum] if x[self.ozellik[dugum]] <= self.esik[dugum] else self.sag[dugum]
        return dugum

    def log_tahmin(self, oz):
        return self.deger[self._yaprak(oz)]

    def tahmin(self, oz):
        """Tahmini beğeni ve benzer videoların tipik aralığı (alt-üst çeyrek)."""
        yaprak = self._yaprak(oz)
        return {
            "begeni": max(0, round(math.expm1(self.deger[yaprak]))),
            "alt": max(0, round(math.expm1(self.q25.get(yaprak, self.deger[yaprak])))),
            "ust": max(0, round(math.expm1(self.q75.get(yaprak, self.deger[yaprak])))),
        }

    def saatlik_tahmin(self, oz):
        """Diğer her şey aynı kalırken 24 saatin her biri için tahmin."""
        sonuc = []
        for saat in range(24):
            o = dict(oz, publish_hour=saat, time_of_day=gun_dilimi(saat))
            sonuc.append(self.tahmin(o)["begeni"])
        return sonuc


# ======================================================================
#  Analiz: seviye, en iyi zaman ve "ne olur eğer" önerileri
# ======================================================================
class Analizci:
    """Tahmin motorunu veri tabanlı istatistiklerle (istatistikler.json) birleştirir."""

    def __init__(self, motor, istatistik_yolu):
        self.motor = motor
        self.ist = json.loads(Path(istatistik_yolu).read_text(encoding="utf-8"))

    # ---------------------------------------------------------- yardımcılar
    def _grup(self, oz):
        g = self.ist["ulke_kategori"].get(f"{oz['country']}|{oz['category_name']}")
        return g, self.ist["ulke"].get(oz["country"])

    def _tahmin(self, oz, **degisiklik):
        o = dict(oz, **degisiklik)
        if "publish_hour" in degisiklik:
            o["time_of_day"] = gun_dilimi(o["publish_hour"])
        if "publish_day_of_week" in degisiklik:
            o["is_weekend"] = int(o["publish_day_of_week"] >= 5)
        return self.motor.tahmin(o)["begeni"]

    # --------------------------------------------------------------- seviye
    def yuzdelik(self, oz, begeni):
        """Tahmin, aynı ülke ve kategorideki trend videoların yüzde kaçından fazla?"""
        grup, ulke = self._grup(oz)
        tablo = (grup or {}).get("yuzdelik") or ulke["yuzdelik"]
        noktalar = sorted((float(v), int(p)) for p, v in tablo.items())
        x = math.log1p(begeni)
        if x <= math.log1p(noktalar[0][0]):
            return noktalar[0][1]
        for (v0, p0), (v1, p1) in zip(noktalar, noktalar[1:]):
            l0, l1 = math.log1p(v0), math.log1p(v1)
            if x <= l1:
                return round(p0 + (p1 - p0) * (x - l0) / max(l1 - l0, 1e-9))
        return noktalar[-1][1]

    @staticmethod
    def seviye_adi(yuzde):
        if yuzde >= 90:
            return "Çok yüksek"
        if yuzde >= 70:
            return "Ortalamanın üstünde"
        if yuzde >= 30:
            return "Ortalama"
        return "Ortalamanın altında"

    # ------------------------------------------------------------ en iyi zaman
    def zaman_skorlari(self, oz):
        """Her (gün, saat) için model tahmini + eşitlikleri bozmak için veri skoru."""
        grup, ulke = self._grup(oz)
        veri_saat = (grup or ulke)["saat"]
        veri_gun = (grup or ulke)["gun"]
        skorlar = {}
        for g in range(7):
            for s in range(24):
                skorlar[(g, s)] = (self._tahmin(oz, publish_day_of_week=g, publish_hour=s),
                                   veri_saat[s] + veri_gun[g])
        return skorlar

    def en_iyi_zaman(self, oz):
        skorlar = self.zaman_skorlari(oz)
        (g, s), (begeni, _) = max(skorlar.items(), key=lambda kv: kv[1])
        model_duz = len({v[0] for v in skorlar.values()}) == 1
        return {"gun": g, "saat": s, "begeni": begeni, "kaynak": "veri" if model_duz else "model"}

    def saatlik_seri(self, oz, gun):
        """Seçilen gün için 24 saatlik seri. Model saati önemsemiyorsa gerçek veriden gelir."""
        model = [self._tahmin(oz, publish_day_of_week=gun, publish_hour=s) for s in range(24)]
        if max(model) != min(model):
            return model, "model"
        grup, ulke = self._grup(oz)
        return [round(math.expm1(v)) for v in (grup or ulke)["saat"]], "veri"

    # ---------------------------------------------------------------- öneriler
    def oneriler(self, oz, en_fazla=3, esik=0.10):
        """Modelle 'ne olur eğer' denemeleri: hangi değişiklik tahmini en çok artırır?"""
        temel = max(1, self._tahmin(oz))
        adaylar = []

        def dene(metin, **d):
            yeni = self._tahmin(oz, **d)
            if yeni > temel * (1 + esik):
                adaylar.append({"metin": metin, "begeni": yeni, "artis": yeni / temel, "degisiklik": d})

        if not oz["has_link"]:
            dene("Açıklamaya sosyal medya / web sitesi linki ekle", has_link=1, desc_length=oz["desc_length"] + 40)
        if oz["desc_length"] < 300:
            dene("Açıklamayı daha detaylı yaz (300+ karakter)", desc_length=400)
        en_iyi_etiket = max((n for n in (8, 12, 15, 20, 25, 30) if n != oz["tag_count"]),
                            key=lambda n: self._tahmin(oz, tag_count=n))
        dene(f"Etiket sayısını {en_iyi_etiket} civarına getir", tag_count=en_iyi_etiket)
        if not oz["has_uppercase_word"]:
            dene("Başlıkta bir kelimeyi BÜYÜK harfle vurgula (ör. NEW, OFFICIAL)", has_uppercase_word=1)
        uzunluklar = [n for n in (25, 40, 55, 70) if abs(n - oz["title_length"]) >= 10]
        if uzunluklar:
            n = max(uzunluklar, key=lambda n: self._tahmin(oz, title_length=n, title_word_count=max(1, n // 6)))
            dene(f"Başlığı {n} karakter civarına {'kısalt' if n < oz['title_length'] else 'uzat'}",
                 title_length=n, title_word_count=max(1, n // 6))
        if oz["comments_disabled"]:
            dene("Yorumları aç", comments_disabled=0)

        adaylar.sort(key=lambda a: a["artis"], reverse=True)
        return adaylar[:en_fazla]

    def hepsi_uygulanirsa(self, oz, oneriler, gun=None, saat=None):
        """Önerilerin en iyi kombinasyonu (ve en iyi zaman) uygulanırsa tahmin.
        Karar ağacında değişiklikler birbirini etkileyebildiği için tüm alt kümeler denenir."""
        from itertools import combinations
        zaman = {} if gun is None else {"publish_day_of_week": gun, "publish_hour": saat}
        en_iyi = self._tahmin(oz, **zaman)
        for k in range(1, len(oneriler) + 1):
            for grup in combinations(oneriler, k):
                d = dict(zaman)
                for o in grup:
                    d.update(o["degisiklik"])
                en_iyi = max(en_iyi, self._tahmin(oz, **d))
        return en_iyi


# ======================================================================
#  Video dosyasından süre okuma (MP4 / MOV — sadece standart kütüphane)
# ======================================================================
def video_suresi(yol):
    """MP4/MOV dosyasının süresini saniye olarak döndürür, okunamazsa None."""
    import struct
    try:
        with open(yol, "rb") as f:
            f.seek(0, 2)
            dosya_sonu = f.tell()

            def kutular(bas, son):
                konum = bas
                while konum + 8 <= son:
                    f.seek(konum)
                    boyut, tur = struct.unpack(">I4s", f.read(8))
                    baslik = 8
                    if boyut == 1:
                        boyut = struct.unpack(">Q", f.read(8))[0]
                        baslik = 16
                    elif boyut == 0:
                        boyut = son - konum
                    if boyut < baslik:
                        return
                    yield tur, konum + baslik, konum + boyut
                    konum += boyut

            for tur, ic, son in kutular(0, dosya_sonu):
                if tur == b"moov":
                    for tur2, ic2, _ in kutular(ic, son):
                        if tur2 == b"mvhd":
                            f.seek(ic2)
                            surum = f.read(1)[0]
                            f.read(3)
                            if surum == 1:
                                f.read(16)
                                olcek, sure = struct.unpack(">IQ", f.read(12))
                            else:
                                f.read(8)
                                olcek, sure = struct.unpack(">II", f.read(8))
                            return sure / olcek if olcek else None
    except (OSError, struct.error, IndexError):
        return None
    return None
