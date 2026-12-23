"""Seslendirmeyi Microsoft'un doğal (nöral) Türkçe sesleriyle üretir.
Vlog: tr-TR-AhmetNeural, Eğitim: tr-TR-EmelNeural. Çıktı: ses_dogal/<id>.mp3
"""
import asyncio, sys, traceback
from pathlib import Path

KLASOR = Path(__file__).resolve().parent
CIKTI = KLASOR / "ses_dogal"
LOG = KLASOR / "ses_dogal_log.txt"

async def main():
    import edge_tts
    CIKTI.mkdir(exist_ok=True)
    satirlar = [s.split("|", 1) for s in (KLASOR / "seslendirme.txt").read_text(encoding="utf-8-sig").splitlines() if "|" in s]
    log = []
    for kimlik, metin in satirlar:
        ses = "tr-TR-AhmetNeural" if kimlik.startswith("v") else "tr-TR-EmelNeural"
        hiz = "+4%" if kimlik.startswith("v") else "+0%"
        for deneme in range(3):
            try:
                await edge_tts.Communicate(metin, ses, rate=hiz).save(str(CIKTI / f"{kimlik}.mp3"))
                log.append(f"TAMAM|{kimlik}|{ses}"); print("tamam", kimlik); break
            except Exception as e:
                if deneme == 2: log.append(f"HATA|{kimlik}|{e!r}")
                await asyncio.sleep(2)
    LOG.write_text("\n".join(log), encoding="utf-8")

try:
    asyncio.run(main())
except Exception:
    LOG.write_text("GENEL_HATA\n" + traceback.format_exc(), encoding="utf-8")
