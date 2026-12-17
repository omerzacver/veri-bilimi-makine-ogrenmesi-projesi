"""
YouTube Beğeni Tahmini — FastAPI Tahmin Servisi
Ömer Yasin Ekici (363425022)

Çalıştırma (proje klasöründen):
    pip install -r api/requirements.txt
    uvicorn api.main:app --reload

Tarayıcıda test sayfası:  http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from api.servis import BILGI, tahmin_yap

app = FastAPI(
    title="YouTube Beğeni Tahmini API",
    description="Bir videonun yüklenmeden önce bilinen bilgilerinden alacağı beğeni sayısını tahmin eder. "
                f"Model: {BILGI['model_adi']} — test R² = {BILGI['test_metrikleri']['Test R2']:.3f}",
    version="1.0",
)

ULKELER = BILGI["kategoriler"]["country"]
KATEGORILER = BILGI["kategoriler"]["category_name"]


class VideoGirdisi(BaseModel):
    ulke: str = Field(..., examples=["US"], description=f"Ülke kodu: {', '.join(ULKELER)}")
    kategori: str = Field(..., examples=["Music"], description="Kategori adı (İngilizce, veri setindeki gibi)")
    saat: int = Field(..., ge=0, le=23, examples=[18], description="Yükleme saati (ülkenin yerel saati)")
    gun: int = Field(..., ge=0, le=6, examples=[4], description="Yükleme günü (0=Pazartesi … 6=Pazar)")
    baslik: str = Field(..., examples=["NEW Song - Official Music Video"])
    etiketler: str = Field("", examples=["music|pop|new song|official video"], description="| veya virgül ile ayrılmış")
    aciklama: str = Field("", examples=["Listen now: https://example.com"])
    yorumlar_kapali: bool = False


class TahminCiktisi(BaseModel):
    tahmini_begeni: int
    en_iyi_saat: int
    en_iyi_saatte_tahmin: int
    saat_etkisi_var: bool
    saatlik_tahmin: list[int]
    hesaplanan_ozellikler: dict


@app.get("/")
def ana_sayfa():
    return {"servis": "YouTube Beğeni Tahmini API", "test_sayfasi": "/docs", "model": BILGI["model_adi"]}


@app.get("/model-bilgisi")
def model_bilgisi():
    return BILGI


@app.post("/tahmin", response_model=TahminCiktisi)
def tahmin(girdi: VideoGirdisi):
    if girdi.ulke not in ULKELER:
        raise HTTPException(422, f"Geçersiz ülke. Seçenekler: {ULKELER}")
    if girdi.kategori not in KATEGORILER:
        raise HTTPException(422, f"Geçersiz kategori. Seçenekler: {KATEGORILER}")
    return tahmin_yap(girdi.ulke, girdi.kategori, girdi.saat, girdi.gun, girdi.baslik,
                      girdi.etiketler, girdi.aciklama, girdi.yorumlar_kapali)
