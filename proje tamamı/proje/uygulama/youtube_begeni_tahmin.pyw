"""
YouTube Beğeni Tahmini — Masaüstü Uygulaması
Ömer Yasin Ekici (363425022) — Veri Bilimi ve Uygulamalı Makine Öğrenmesi

Akış:  Ana ekran (Video Yükle)  →  6 kısa soru  →  Analiz

Sadece Python'un kendi kütüphanelerini kullanır (tkinter); ek kurulum gerektirmez.
"""
import math
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

KLASOR = Path(__file__).resolve().parent
sys.path.insert(0, str(KLASOR))

# Windows görev çubuğunda Python ikonu yerine uygulamanın kendi ikonu görünsün
if sys.platform == "win32":
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("OmerYasinEkici.YouTubeBegeniTahmini")
    except Exception:
        pass
from tahmin_motoru import (GUNLER, KATEGORILER_TR, ULKELER, Analizci, TahminMotoru,  # noqa: E402
                           gun_dilimi, ozellikleri_hesapla, video_suresi)

# ------------------------------------------------------------------ tasarım
ARKA = "#f6f5f2"
KART = "#ffffff"
CIZGI = "#e4e1da"
YAZI = "#151515"
SOLUK = "#7a766f"
SILIK = "#b9b5ad"
SIYAH = "#151515"
VURGU = "#d93025"
YESIL = "#1d7a4c"
HOVER = "#f0eee9"

F = "Segoe UI"
FS = "Segoe UI Semibold"
FL = "Segoe UI Light"

DILIMLER = [("Sabah", "06:00 – 12:00", range(6, 12)), ("Öğlen", "12:00 – 18:00", range(12, 18)),
            ("Akşam", "18:00 – 24:00", range(18, 24)), ("Gece", "00:00 – 06:00", range(0, 6))]

ADIMLAR = ["kategori", "format", "ulke", "baslik", "aciklama", "zaman"]


def sayi(n):
    return f"{int(round(n)):,}".replace(",", ".")


def yuvarla(n):
    """12.541 → 12.500 gibi okunaklı yuvarlama (3 anlamlı basamak)."""
    if n < 100:
        return int(n)
    basamak = 10 ** (int(math.log10(n)) - 2)
    return int(round(n / basamak) * basamak)


def sure_yazi(sn):
    sn = int(round(sn))
    return f"{sn // 3600}:{sn % 3600 // 60:02d}:{sn % 60:02d}" if sn >= 3600 else f"{sn // 60}:{sn % 60:02d}"


# ------------------------------------------------------------ küçük bileşenler
class Buton(tk.Label):
    def __init__(self, ebeveyn, metin, komut, birincil=True, buyuk=False, **kw):
        self.birincil = birincil
        self.renk = (SIYAH, "white") if birincil else (KART, YAZI)
        super().__init__(ebeveyn, text=metin, bg=self.renk[0], fg=self.renk[1], cursor="hand2",
                         font=(FS, 13 if buyuk else 11), padx=34 if buyuk else 22, pady=14 if buyuk else 9,
                         highlightthickness=0 if birincil else 1, highlightbackground=CIZGI, **kw)
        self.komut = komut
        self.aktif = True
        self.bind("<Button-1>", lambda e: self.aktif and self.komut())
        self.bind("<Enter>", lambda e: self.aktif and self.config(bg="#333333" if self.birincil else HOVER))
        self.bind("<Leave>", lambda e: self.config(bg=self.renk[0] if self.aktif else "#d6d3cc"))

    def etkin(self, durum):
        self.aktif = durum
        self.config(bg=self.renk[0] if durum else "#d6d3cc", cursor="hand2" if durum else "arrow",
                    fg=self.renk[1] if durum else "white")


class Secenek(tk.Frame):
    """Tıklanabilir seçim kartı."""

    def __init__(self, ebeveyn, baslik, alt, deger, secili_mi, sec, yukseklik=1):
        super().__init__(ebeveyn, bg=KART, cursor="hand2", highlightthickness=2,
                         highlightbackground=SIYAH if secili_mi else CIZGI)
        self.deger, self.sec, self.secili = deger, sec, secili_mi
        self.l1 = tk.Label(self, text=baslik, bg=KART, fg=YAZI, font=(FS, 12), anchor="w", cursor="hand2")
        self.l1.pack(fill="x", padx=16, pady=(12 if alt else 14 * yukseklik, 0 if alt else 14 * yukseklik))
        self.l2 = None
        if alt:
            self.l2 = tk.Label(self, text=alt, bg=KART, fg=SOLUK, font=(F, 9), anchor="w", justify="left",
                               cursor="hand2", wraplength=300)
            self.l2.pack(fill="x", padx=16, pady=(2, 12 * yukseklik))
        for w in (self, self.l1, self.l2):
            if w:
                w.bind("<Button-1>", lambda e: self.sec(self.deger))
                w.bind("<Enter>", lambda e: self._boya(HOVER))
                w.bind("<Leave>", lambda e: self._boya(KART))

    def _boya(self, renk):
        for w in (self, self.l1, self.l2):
            if w:
                w.config(bg=renk)


class Giris(tk.Frame):
    """Kenarlıklı, iç boşluklu metin kutusu."""

    def __init__(self, ebeveyn, degisken):
        super().__init__(ebeveyn, bg=KART, highlightthickness=1, highlightbackground=CIZGI)
        self.e = tk.Entry(self, textvariable=degisken, font=(F, 14), bg=KART, fg=YAZI, relief="flat",
                          highlightthickness=0, insertbackground=YAZI)
        self.e.pack(fill="x", padx=14, pady=12)
        self.e.bind("<FocusIn>", lambda e: self.config(highlightbackground=SIYAH))
        self.e.bind("<FocusOut>", lambda e: self.config(highlightbackground=CIZGI))

    def focus_set(self):
        self.e.focus_set()

    def icursor(self, i):
        self.e.icursor(i)


# ------------------------------------------------------------------ uygulama
class Uygulama(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("YouTube Beğeni Tahmini")
        self.configure(bg=ARKA)
        try:
            self.iconbitmap(default=str(KLASOR / "ikon.ico"))
        except tk.TclError:
            try:
                self.iconphoto(True, tk.PhotoImage(file=str(KLASOR / "ikon.png")))
            except tk.TclError:
                pass
        self.geometry("1200x760")
        self.minsize(1000, 680)
        try:
            self.state("zoomed")
        except tk.TclError:
            pass
        try:
            self.motor = TahminMotoru(KLASOR / "model_agaci.json")
            self.analiz = Analizci(self.motor, KLASOR / "istatistikler.json")
        except Exception as hata:
            messagebox.showerror("Dosya bulunamadı", f"Model dosyaları okunamadı:\n{hata}")
            self.destroy()
            return
        self.bind("<Return>", lambda e: self._enter())
        self.sifirla()

    # ----------------------------------------------------------------- durum
    def sifirla(self):
        self.s = {"dosya": None, "sure": None, "kategori": None, "format": None, "ulke": None,
                  "baslik": tk.StringVar(), "etiket": tk.StringVar(), "aciklama": "",
                  "yorum_kapali": False, "gun": None, "dilim": None}
        self.adim_no = -1
        self.ana_ekran()

    def _temizle(self):
        for w in self.winfo_children():
            w.destroy()
        self._devam = None

    def _enter(self):
        if getattr(self, "_devam", None) and self._devam.aktif and not isinstance(self.focus_get(), tk.Text):
            self._devam.komut()

    def _ust_bar(self, adim=None):
        bar = tk.Frame(self, bg=ARKA)
        bar.pack(fill="x", padx=40, pady=(26, 0))
        logo = tk.Frame(bar, bg=ARKA, cursor="hand2")
        logo.pack(side="left")
        tk.Label(logo, text="●", bg=ARKA, fg=VURGU, font=(F, 14), cursor="hand2").pack(side="left")
        tk.Label(logo, text=" Beğeni Tahmini", bg=ARKA, fg=YAZI, font=(FS, 13), cursor="hand2").pack(side="left")
        for w in [logo, *logo.winfo_children()]:
            w.bind("<Button-1>", lambda e: self._ana_sor())
        if adim is not None:
            tk.Label(bar, text=f"{adim + 1} / {len(ADIMLAR)}", bg=ARKA, fg=SOLUK, font=(F, 11)).pack(side="right")
            iz = tk.Frame(self, bg=CIZGI, height=3)
            iz.pack(fill="x", padx=40, pady=(14, 0))
            tk.Frame(iz, bg=SIYAH, height=3).place(relwidth=(adim + 1) / len(ADIMLAR), relheight=1)
        if self.s["dosya"]:
            bilgi = Path(self.s["dosya"]).name
            if self.s["sure"]:
                bilgi += f"  ·  {sure_yazi(self.s['sure'])}"
            tk.Label(bar, text=bilgi, bg=ARKA, fg=SOLUK, font=(F, 10)).pack(side="right", padx=24)

    def _ana_sor(self):
        if self.adim_no >= 0 and not messagebox.askyesno("Ana ekran", "Baştan başlamak istiyor musun?"):
            return
        self.sifirla()

    # ------------------------------------------------------------- ana ekran
    def ana_ekran(self):
        self._temizle()
        self._ust_bar()
        orta = tk.Frame(self, bg=ARKA)
        orta.place(relx=.5, rely=.46, anchor="center")
        tk.Label(orta, text="Videon kaç beğeni alır?", bg=ARKA, fg=YAZI, font=(FL, 34)).pack()
        tk.Label(orta, text="Yüklemeden önce öğren. Birkaç kısa soru, sonra analiz.",
                 bg=ARKA, fg=SOLUK, font=(F, 13)).pack(pady=(8, 40))
        self._devam = Buton(orta, "+   Video Yükle", self.video_sec, buyuk=True)
        self._devam.pack()
        gec = tk.Label(orta, text="dosya seçmeden devam et", bg=ARKA, fg=SOLUK, font=(F, 10, "underline"),
                       cursor="hand2")
        gec.pack(pady=(16, 0))
        gec.bind("<Button-1>", lambda e: self.adim(0))

        tk.Label(self, bg=ARKA, fg=SILIK, font=(F, 9),
                 text="Karar Ağacı modeli  ·  10 ülkeden 180.500 trend video  ·  Ömer Yasin Ekici — 363425022"
                 ).pack(side="bottom", pady=18)

    def video_sec(self):
        yol = filedialog.askopenfilename(
            title="Video seç",
            filetypes=[("Video dosyaları", "*.mp4 *.mov *.m4v *.mkv *.avi *.webm"), ("Tüm dosyalar", "*.*")])
        if not yol:
            return
        self.s["dosya"] = yol
        self.s["sure"] = video_suresi(yol)
        if self.s["sure"]:
            self.s["format"] = "kisa" if self.s["sure"] <= 60 else "uzun"
        ad = Path(yol).stem.replace("_", " ").replace("-", " ").strip()
        self.s["baslik"].set(" ".join(ad.split())[:100])
        self.adim(0)

    # ---------------------------------------------------------------- adımlar
    def adim(self, no):
        self.adim_no = no
        self._temizle()
        self._ust_bar(no)
        sayfa = tk.Frame(self, bg=ARKA)
        sayfa.place(relx=.5, rely=.13, anchor="n", relwidth=.62)
        getattr(self, f"_adim_{ADIMLAR[no]}")(sayfa)

        alt = tk.Frame(self, bg=ARKA)
        alt.place(relx=.5, rely=.93, anchor="s", relwidth=.62)
        geri = tk.Label(alt, text="←  Geri", bg=ARKA, fg=SOLUK, font=(F, 11), cursor="hand2")
        geri.pack(side="left")
        geri.bind("<Button-1>", lambda e: self.adim(no - 1) if no > 0 else self._ana_sor())
        son = no == len(ADIMLAR) - 1
        self._devam = Buton(alt, "Analiz et" if son else "Devam  →", self._ilerle)
        self._devam.pack(side="right")
        self._kontrol()

    def _baslik(self, ebeveyn, soru, aciklama=None):
        tk.Label(ebeveyn, text=soru, bg=ARKA, fg=YAZI, font=(FL, 26), anchor="w").pack(fill="x")
        if aciklama:
            tk.Label(ebeveyn, text=aciklama, bg=ARKA, fg=SOLUK, font=(F, 11), anchor="w", justify="left").pack(
                fill="x", pady=(6, 0))
        tk.Frame(ebeveyn, bg=ARKA, height=26).pack()

    def _kartlar(self, ebeveyn, secenekler, anahtar, sutun=4, yukseklik=1):
        izgara = tk.Frame(ebeveyn, bg=ARKA)
        izgara.pack(fill="x")
        for c in range(sutun):
            izgara.columnconfigure(c, weight=1, uniform="k")

        def sec(deger):
            if ADIMLAR[self.adim_no] == "aciklama":
                self._aciklama_kaydet()
            self.s[anahtar] = deger
            self.adim(self.adim_no)

        for i, (baslik, alt, deger) in enumerate(secenekler):
            Secenek(izgara, baslik, alt, deger, self.s[anahtar] == deger, sec, yukseklik).grid(
                row=i // sutun, column=i % sutun, sticky="nsew", padx=5, pady=5)

    def _adim_kategori(self, p):
        self._baslik(p, "Videon ne hakkında?", "En yakın kategoriyi seç.")
        sira = ["Music", "Entertainment", "Comedy", "Gaming", "People & Blogs", "Howto & Style", "Film & Animation",
                "News & Politics", "Sports", "Science & Technology", "Education", "Pets & Animals",
                "Autos & Vehicles", "Travel & Events", "Nonprofits & Activism", "Shows", "Other"]
        mevcut = set(self.motor.kategoriler)
        self._kartlar(p, [(KATEGORILER_TR.get(k, k), None, k) for k in sira if k in mevcut], "kategori")

    def _adim_format(self, p):
        not_ = "Video dosyanın süresine göre seçildi, istersen değiştir." if self.s["sure"] else "Videonun türünü seç."
        self._baslik(p, "Kısa mı, uzun mu?", not_)
        self._kartlar(p, [("Kısa video", "Reels / Shorts  ·  60 saniyeye kadar, dikey", "kisa"),
                          ("Uzun video", "Klasik YouTube videosu  ·  1 dakikadan uzun", "uzun")],
                      "format", sutun=2, yukseklik=2)

    def _adim_ulke(self, p):
        self._baslik(p, "İzleyicilerin nerede?", "Videonun hitap ettiği ülkeyi seç.")
        sira = ["US", "GB", "CA", "DE", "FR", "RU", "MX", "IN", "JP", "KR"]
        self._kartlar(p, [(ULKELER.get(k, k), None, k) for k in sira if k in self.motor.ulkeler], "ulke", sutun=5)

    def _adim_baslik(self, p):
        self._baslik(p, "Başlık ve etiketler", "Videonun başlığını ve etiketlerini yaz. Etiketleri virgülle ayır.")
        tk.Label(p, text="Başlık", bg=ARKA, fg=SOLUK, font=(F, 10), anchor="w").pack(fill="x")
        g = Giris(p, self.s["baslik"])
        g.pack(fill="x", pady=(4, 22))
        g.focus_set()
        g.icursor("end")
        tk.Label(p, text="Etiketler", bg=ARKA, fg=SOLUK, font=(F, 10), anchor="w").pack(fill="x")
        Giris(p, self.s["etiket"]).pack(fill="x", pady=(4, 8))
        self.l_sayac = tk.Label(p, text="", bg=ARKA, fg=SILIK, font=(F, 10), anchor="w")
        self.l_sayac.pack(fill="x")
        for v in (self.s["baslik"], self.s["etiket"]):
            if not v.trace_info():
                v.trace_add("write", lambda *_: self._kontrol())

    def _adim_aciklama(self, p):
        self._baslik(p, "Açıklama", "Video açıklamasını yapıştır. Boş da bırakabilirsin.")
        kutu = tk.Frame(p, bg=KART, highlightthickness=1, highlightbackground=CIZGI)
        kutu.pack(fill="x")
        self.t_aciklama = tk.Text(kutu, height=9, wrap="word", font=(F, 12), bg=KART, fg=YAZI, relief="flat",
                                  padx=12, pady=10, insertbackground=YAZI)
        self.t_aciklama.pack(fill="both")
        self.t_aciklama.insert("1.0", self.s["aciklama"])
        self.t_aciklama.bind("<KeyRelease>", lambda e: self._aciklama_kaydet())
        self.t_aciklama.focus_set()
        tk.Frame(p, bg=ARKA, height=22).pack()
        self._kartlar(p, [("Yorumlar açık", None, False), ("Yorumlar kapalı", None, True)], "yorum_kapali", sutun=2)

    def _aciklama_kaydet(self):
        try:
            self.s["aciklama"] = self.t_aciklama.get("1.0", "end-1c")
        except tk.TclError:
            pass

    def _adim_zaman(self, p):
        self._baslik(p, "Ne zaman yükleyeceksin?", "Henüz karar vermediysen \"Sen öner\" de, en iyi zamanı biz bulalım.")
        tk.Label(p, text="Gün", bg=ARKA, fg=SOLUK, font=(F, 10), anchor="w").pack(fill="x", padx=5)
        self._kartlar(p, [("Sen öner", None, None)] + [(g, None, i) for i, g in enumerate(GUNLER)], "gun", sutun=4)
        tk.Frame(p, bg=ARKA, height=18).pack()
        tk.Label(p, text="Saat (yerel)", bg=ARKA, fg=SOLUK, font=(F, 10), anchor="w").pack(fill="x", padx=5)
        self._kartlar(p, [("Sen öner", None, None)] + [(ad, aralik, ad) for ad, aralik, _ in DILIMLER],
                      "dilim", sutun=5)

    def _kontrol(self):
        if not getattr(self, "_devam", None):
            return
        ad = ADIMLAR[self.adim_no] if self.adim_no >= 0 else None
        tamam = {"kategori": self.s["kategori"] is not None, "format": self.s["format"] is not None,
                 "ulke": self.s["ulke"] is not None, "baslik": bool(self.s["baslik"].get().strip())}.get(ad, True)
        self._devam.etkin(tamam)
        if ad == "baslik" and hasattr(self, "l_sayac"):
            try:
                n = len(self.s["baslik"].get())
                e = len([x for x in self.s["etiket"].get().replace("|", ",").split(",") if x.strip()])
                self.l_sayac.config(text=f"{n} karakter  ·  {e} etiket")
            except tk.TclError:
                pass

    def _ilerle(self):
        if ADIMLAR[self.adim_no] == "aciklama":
            self._aciklama_kaydet()
        if self.adim_no < len(ADIMLAR) - 1:
            self.adim(self.adim_no + 1)
        else:
            self.yukleniyor()

    # ---------------------------------------------------------------- analiz
    def yukleniyor(self):
        self._temizle()
        self._ust_bar()
        etiket = tk.Label(self, text="Analiz ediliyor", bg=ARKA, fg=YAZI, font=(FL, 24))
        etiket.place(relx=.5, rely=.45, anchor="center")

        def nokta(i=0):
            if i < 4:
                etiket.config(text="Analiz ediliyor" + "." * (i % 4))
                self.after(220, nokta, i + 1)
            else:
                self.analiz_ekrani()
        nokta()

    def _hesapla(self):
        s = self.s
        oz = ozellikleri_hesapla(s["ulke"], s["kategori"], 12, 0, s["baslik"].get(), s["etiket"].get(),
                                 s["aciklama"], s["yorum_kapali"])
        skorlar = self.analiz.zaman_skorlari(oz)
        saatler = range(24) if s["dilim"] is None else next(r for ad, _, r in DILIMLER if ad == s["dilim"])
        gunler = range(7) if s["gun"] is None else [s["gun"]]
        (gun, saat), _ = max(((k, v) for k, v in skorlar.items() if k[0] in gunler and k[1] in saatler),
                             key=lambda kv: kv[1])
        oz = dict(oz, publish_day_of_week=gun, publish_hour=saat, is_weekend=int(gun >= 5),
                  time_of_day=gun_dilimi(saat))
        tahmin = self.motor.tahmin(oz)
        en_iyi = self.analiz.en_iyi_zaman(oz)
        oneriler = self.analiz.oneriler(oz)
        return {
            "oz": oz, "tahmin": tahmin, "gun": gun, "saat": saat,
            "yuzde": self.analiz.yuzdelik(oz, tahmin["begeni"]),
            "en_iyi": en_iyi, "seri": self.analiz.saatlik_seri(oz, en_iyi["gun"]),
            "oneriler": oneriler,
            "hepsi": self.analiz.hepsi_uygulanirsa(oz, oneriler, en_iyi["gun"], en_iyi["saat"]),
        }

    def analiz_ekrani(self):
        r = self._hesapla()
        s = self.s
        self._temizle()
        self._ust_bar()
        sayfa = tk.Frame(self, bg=ARKA)
        sayfa.place(relx=.5, rely=.10, anchor="n", relwidth=.84)
        sayfa.columnconfigure(0, weight=5, uniform="s")
        sayfa.columnconfigure(1, weight=4, uniform="s")

        # --- 1. Tahmin kartı
        k1 = self._kart(sayfa, 0, 0)
        tk.Label(k1, text="TAHMİNİ BEĞENİ", bg=KART, fg=SOLUK, font=(FS, 9), anchor="w").pack(fill="x")
        tk.Label(k1, text=f"≈ {sayi(yuvarla(r['tahmin']['begeni']))}", bg=KART, fg=YAZI, font=(FL, 48),
                 anchor="w").pack(fill="x", pady=(4, 0))
        tk.Label(k1, text=f"Olası aralık: {sayi(yuvarla(r['tahmin']['alt']))} – "
                          f"{sayi(yuvarla(r['tahmin']['ust']))} beğeni",
                 bg=KART, fg=SOLUK, font=(F, 11), anchor="w").pack(fill="x")
        tk.Frame(k1, bg=KART, height=20).pack()
        self._seviye_cubugu(k1, r["yuzde"], s)
        tk.Label(k1, text=f"Hesaplanan yükleme zamanı: {GUNLER[r['gun']]} {r['saat']:02d}:00", bg=KART, fg=SILIK,
                 font=(F, 9), anchor="w").pack(fill="x", pady=(14, 0))

        # --- 2. En iyi zaman kartı
        k2 = self._kart(sayfa, 0, 1)
        e = r["en_iyi"]
        tk.Label(k2, text="EN İYİ YÜKLEME ZAMANI", bg=KART, fg=SOLUK, font=(FS, 9), anchor="w").pack(fill="x")
        tk.Label(k2, text=f"{GUNLER[e['gun']]}  ·  {e['saat']:02d}:00", bg=KART, fg=YAZI, font=(FL, 30),
                 anchor="w").pack(fill="x", pady=(4, 0))
        if e["begeni"] > r["tahmin"]["begeni"] * 1.05:
            artis = round((e["begeni"] / max(1, r["tahmin"]["begeni"]) - 1) * 100)
            alt, renk = f"Bu zamanda ≈ {sayi(yuvarla(e['begeni']))} beğeni  (+%{artis})", YESIL
        elif s["gun"] is None and s["dilim"] is None:
            alt, renk = "Tahmin bu zamana göre hesaplandı.", SOLUK
        else:
            alt, renk = "Seçtiğin zaman zaten en iyilerden.", YESIL
        tk.Label(k2, text=alt, bg=KART, fg=renk, font=(FS, 11), anchor="w").pack(fill="x")
        seri, kaynak = r["seri"]
        self._mini_grafik(k2, seri, e["saat"])
        tk.Label(k2, text=("Saatlere göre tahmin (model)" if kaynak == "model"
                           else "Bu ülke ve kategorideki videoların saatlere göre tipik beğenisi (veri)"),
                 bg=KART, fg=SILIK, font=(F, 9), anchor="w").pack(fill="x")

        # --- 3. Öneriler kartı
        k3 = self._kart(sayfa, 1, 0)
        tk.Label(k3, text="BEĞENİYİ ARTIRMAK İÇİN", bg=KART, fg=SOLUK, font=(FS, 9), anchor="w").pack(fill="x")
        if r["oneriler"]:
            for i, o in enumerate(r["oneriler"], 1):
                satir = tk.Frame(k3, bg=KART)
                satir.pack(fill="x", pady=(12, 0))
                tk.Label(satir, text=f"{i}", bg=SIYAH, fg="white", font=(FS, 10), width=2).pack(side="left", anchor="n")
                tk.Label(satir, text=f"≈ {sayi(yuvarla(o['begeni']))}", bg=KART, fg=YESIL,
                         font=(FS, 12)).pack(side="right", anchor="n")
                tk.Label(satir, text=o["metin"], bg=KART, fg=YAZI, font=(F, 12), anchor="w", justify="left",
                         wraplength=430).pack(side="left", padx=12, fill="x", expand=True)
            tk.Frame(k3, bg=CIZGI, height=1).pack(fill="x", pady=(16, 10))
            tk.Label(k3, text=f"Önerileri uygular ve en iyi zamanda yüklersen:  ≈ {sayi(yuvarla(r['hepsi']))} beğeni",
                     bg=KART, fg=YAZI, font=(FS, 11), anchor="w").pack(fill="x")
        else:
            tk.Label(k3, text="Başlık, etiket ve açıklama zaten iyi görünüyor.\n"
                              "Modelin önerebileceği belirgin bir iyileştirme yok.",
                     bg=KART, fg=YAZI, font=(F, 12), anchor="w", justify="left").pack(fill="x", pady=(12, 0))

        # --- 4. Özet kartı
        k4 = self._kart(sayfa, 1, 1)
        tk.Label(k4, text="VİDEO ÖZETİ", bg=KART, fg=SOLUK, font=(FS, 9), anchor="w").pack(fill="x")
        oz = r["oz"]
        satirlar = [
            ("Kategori", KATEGORILER_TR.get(s["kategori"], s["kategori"])),
            ("Format", ("Kısa video" if s["format"] == "kisa" else "Uzun video")
             + (f"  ({sure_yazi(s['sure'])})" if s["sure"] else "")),
            ("Ülke", ULKELER.get(s["ulke"], s["ulke"])),
            ("Başlık", f"{oz['title_length']} karakter, {oz['title_word_count']} kelime"),
            ("Etiket", f"{oz['tag_count']}"),
            ("Açıklama", f"{oz['desc_length']} karakter" + ("  ·  link var" if oz["has_link"] else "")),
        ]
        tablo = tk.Frame(k4, bg=KART)
        tablo.pack(fill="x", pady=(10, 0))
        for i, (a, d) in enumerate(satirlar):
            tk.Label(tablo, text=a, bg=KART, fg=SOLUK, font=(F, 10), anchor="w").grid(row=i, column=0, sticky="w", pady=2)
            tk.Label(tablo, text=d, bg=KART, fg=YAZI, font=(F, 10), anchor="w").grid(row=i, column=1, sticky="w",
                                                                                   padx=(18, 0), pady=2)
        tk.Label(k4, text="Not: Video süresi 2017-2018 eğitim verisinde bulunmadığından\n"
                          "kısa/uzun seçimi tahmini etkilemez.",
                 bg=KART, fg=SILIK, font=(F, 8), anchor="w", justify="left").pack(fill="x", pady=(12, 0))

        # --- butonlar
        alt = tk.Frame(sayfa, bg=ARKA)
        alt.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        Buton(alt, "Yeni video analiz et", self.sifirla).pack(side="right")
        Buton(alt, "Cevapları düzenle", lambda: self.adim(0), birincil=False).pack(side="right", padx=10)
        tk.Label(alt, text=f"Model: Karar Ağacı  ·  test R² = {self.motor.bilgi.get('test_R2', 0):.2f}  ·  "
                           f"tahminler ortalamada ±{self.motor.bilgi.get('tipik_sapma_kat', 3.3):.1f} kat sapabilir",
                 bg=ARKA, fg=SILIK, font=(F, 9)).pack(side="left")

    def _kart(self, ebeveyn, satir, sutun):
        dis = tk.Frame(ebeveyn, bg=KART, highlightthickness=1, highlightbackground=CIZGI)
        dis.grid(row=satir, column=sutun, sticky="nsew", padx=8, pady=8)
        ic = tk.Frame(dis, bg=KART)
        ic.pack(fill="both", expand=True, padx=28, pady=22)
        return ic

    def _seviye_cubugu(self, ebeveyn, yuzde, s):
        tk.Label(ebeveyn, text=self.analiz.seviye_adi(yuzde), bg=KART, fg=YAZI, font=(FS, 13),
                 anchor="w").pack(fill="x")
        tk.Label(ebeveyn, text=f"{ULKELER.get(s['ulke'])} · {KATEGORILER_TR.get(s['kategori'], s['kategori'])} "
                               f"trend videolarının yaklaşık %{yuzde}'inden fazla",
                 bg=KART, fg=SOLUK, font=(F, 10), anchor="w").pack(fill="x", pady=(2, 8))
        c = tk.Canvas(ebeveyn, bg=KART, height=44, highlightthickness=0)
        c.pack(fill="x")

        def ciz(_=None):
            c.delete("all")
            w = c.winfo_width()
            if w < 20:
                return
            sinirlar = [0, .3, .7, .9, 1]
            for i, renk in enumerate(["#ece9e3", "#e0ddd6", "#d3cfc7", "#c4bfb5"]):
                c.create_rectangle(w * sinirlar[i], 8, w * sinirlar[i + 1] - 2, 14, fill=renk, outline="")
            x = max(7, min(w - 7, w * yuzde / 100))
            c.create_oval(x - 7, 4, x + 7, 18, fill=SIYAH, outline=KART, width=2)
            c.create_text(0, 34, text="düşük", fill=SILIK, font=(F, 8), anchor="w")
            c.create_text(w, 34, text="çok yüksek", fill=SILIK, font=(F, 8), anchor="e")
        c.bind("<Configure>", ciz)

    def _mini_grafik(self, ebeveyn, seri, vurgulu):
        c = tk.Canvas(ebeveyn, bg=KART, height=170, highlightthickness=0)
        c.pack(fill="x", pady=(16, 6))

        def ciz(_=None):
            c.delete("all")
            w, h = c.winfo_width(), c.winfo_height()
            if w < 50:
                return
            en, taban = max(seri) or 1, min(seri) * 0.6  # eksen sıfırdan başlamaz: farklar görünsün
            g = w / 24
            for i, v in enumerate(seri):
                yuk = 8 + (h - 30) * (v - taban) / max(en - taban, 1)
                c.create_rectangle(i * g + 2, h - 18 - yuk, (i + 1) * g - 2, h - 18,
                                   fill=SIYAH if i == vurgulu else "#dcd8d0", outline="")
                if i % 6 == 0:
                    c.create_text(i * g + 2, h - 7, anchor="w", text=f"{i:02d}:00" if i % 6 == 0 else "", fill=SILIK, font=(F, 8))
        c.bind("<Configure>", ciz)


if __name__ == "__main__":
    Uygulama().mainloop()
