import numpy as np, sys, wave
SR = 44100
def nota(n): return 440 * 2 ** ((n - 69) / 12)
def yaz(ad, x):
    x = (x / np.max(np.abs(x)) * 0.8 * 32767).astype(np.int16)
    with wave.open(ad, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
def pad(akorlar, sure_akor, toplam, pluck=True, bpm=84):
    n = int(SR * toplam); out = np.zeros(n)
    t_ak = np.arange(int(SR * sure_akor)) / SR
    for i in range(int(np.ceil(toplam / sure_akor))):
        ak = akorlar[i % len(akorlar)]; bas = int(i * sure_akor * SR)
        seg = np.zeros_like(t_ak)
        for m in ak:
            f = nota(m)
            seg += 0.5 * np.sin(2 * np.pi * f * t_ak) + 0.15 * np.sin(2 * np.pi * 2 * f * t_ak + 0.3)
        env = np.minimum(1, t_ak / 0.8) * np.minimum(1, (sure_akor - t_ak) / 0.8)
        seg *= env * 0.25
        if pluck:
            beat = 60 / bpm
            for k in range(int(sure_akor / beat)):
                s = int(k * beat * SR); L = int(0.6 * SR)
                tt = np.arange(L) / SR; m = ak[(k * 2) % len(ak)] + 12
                p = np.sin(2 * np.pi * nota(m) * tt) * np.exp(-tt * 6) * 0.35
                e = min(len(seg), s + L); seg[s:e] += p[: e - s]
        e = min(n, bas + len(seg)); out[bas:e] += seg[: e - bas]
    f = int(SR * 2.5); out[-f:] *= np.linspace(1, 0, f); out[: int(SR)] *= np.linspace(0, 1, int(SR))
    return out
toplam_v, toplam_e = float(sys.argv[1]), float(sys.argv[2])
yaz("muzik_vlog.wav", pad([[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65]], 2.857, toplam_v, True, 84))
yaz("muzik_egitim.wav", pad([[50, 53, 57, 62], [46, 50, 53, 58], [53, 57, 60, 65], [48, 52, 55, 60]], 4.0, toplam_e, False))
print("ok")
