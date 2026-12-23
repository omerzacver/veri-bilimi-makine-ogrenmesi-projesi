import subprocess, wave, json, os, sys
import numpy as np
from pathlib import Path
M = Path("/home/claude/medya"); K = M / "kareler"; R = M / "render"; R.mkdir(exist_ok=True)
ON, SON = 0.35, 0.55  # sahne başı / sonu boşluk
def wav_oku(p):
    with wave.open(str(p)) as w: return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16), w.getframerate()
def sahne_suresi(i):
    x, sr = wav_oku(M / "ses" / f"{i}.wav"); return ON + len(x) / sr + SON
def ses_hatti(ids, cikti):
    parcalar = []
    for i in ids:
        x, sr = wav_oku(M / "ses" / f"{i}.wav")
        toplam = int(round(sahne_suresi(i) * 30)) / 30
        p = np.zeros(int(round(toplam * sr)), dtype=np.int16); b = int(ON * sr); p[b:b + len(x)] = x[: len(p) - b]
        parcalar.append(p)
    y = np.concatenate(parcalar)
    with wave.open(str(cikti), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.tobytes())
    return len(y) / sr
def sahne(i, yon):
    dur = int(round(sahne_suresi(i) * 30)) / 30; n = int(round(dur * 30))
    zoom = f"1+0.045*on/{n}" if yon else f"1.045-0.045*on/{n}"
    vf = (f"[0:v]scale=2880:1620,zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1280x720:fps=30[bg];"
          f"[1:v]format=rgba,fade=t=in:st=0.15:d=0.35:alpha=1[alt];[bg][alt]overlay=0:0,"
          f"fade=t=in:st=0:d=0.3,fade=t=out:st={dur-0.3:.3f}:d=0.3,format=yuv420p[v]")
    tmp = R / f"tmp_{i}.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-framerate", "30", "-i", str(K / f"bg_{i}.png"),
                    "-loop", "1", "-framerate", "30", "-i", str(K / f"alt_{i}.png"), "-filter_complex", vf, "-map", "[v]",
                    "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", "30", str(tmp)], check=True)
    tmp.rename(R / f"s_{i}.mp4")
def video(ids, ad, muzik, muzik_db):
    for k, i in enumerate(ids):
        if not (R / f"s_{i}.mp4").exists(): sahne(i, k % 2 == 0)
    (R / f"liste_{ad}.txt").write_text("".join(f"file 's_{i}.mp4'\n" for i in ids))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(R / f"liste_{ad}.txt"), "-c", "copy", str(R / f"{ad}_video.mp4")], check=True)
    sure = ses_hatti(ids, R / f"{ad}_ses.wav")
    tmp = R / f"tmp_{ad}.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(R / f"{ad}_video.mp4"), "-i", str(R / f"{ad}_ses.wav"), "-i", str(M / muzik),
                    "-filter_complex", f"[1:a]aresample=44100,volume=1.0,asplit[sk][ses];[2:a]volume={muzik_db}dB[mz];[mz][sk]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];[md][ses]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", str(tmp)], check=True)
    return tmp, sure
if __name__ == "__main__":
    V = [f"v{i:02d}" for i in range(1, 11)]; E = [f"e{i:02d}" for i in range(1, 12)]
    if sys.argv[1] == "sureler":
        print(sum(int(round(sahne_suresi(i) * 30)) / 30 for i in V), sum(int(round(sahne_suresi(i) * 30)) / 30 for i in E))
    else:
        t, s = video(V, "vlog", "muzik_vlog.wav", -23); t.rename(M / "Vlog - Bir Veri Bilimi Ogrencisinin Gunu.mp4"); print("vlog", s)
        t, s = video(E, "egitim", "muzik_egitim.wav", -24); t.rename(M / "Egitim - Karar Agaci ile Begeni Tahmini.mp4"); print("egitim", s)
