# Encaixa a narração nas cenas e mistura com a trilha, sem recodificar a imagem.
# Uso: python3 mixagem.py video.mp4 voz.mp3 trilha.wav saida.mp4
import subprocess, sys
video, voz, trilha, saida = sys.argv[1:5]
# (início na voz, fim na voz, entrada no vídeo), em segundos
FALAS = [(0, 1.48, .25), (2.05, 3.12, 2.62), (3.99, 5.57, 4.75), (6.01, 7.51, 7.2), (8.31, 10.59, 10.2), (11.41, 12.05, 16.25),
         (13.17, 16.47, 18.3), (17.57, 20.26, 24.25), (21.11, 25.22, 27.1), (26.16, 30.39, 31.65), (31.54, 34.59, 37.0)]
F = [f"[1:a]aresample=44100,highpass=f=75,equalizer=f=140:t=q:w=1:g=2.5,equalizer=f=3200:t=q:w=1.2:g=2,asplit={len(FALAS)}" + "".join(f"[v{i}]" for i in range(len(FALAS)))]
for i, (a, b, em) in enumerate(FALAS):
    a0, b0 = max(0, a - .06), b + .12; d = b0 - a0; ms = int((em - (a - a0)) * 1000)
    F.append(f"[v{i}]atrim={a0}:{b0},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={d - .08:.3f}:d=0.08,adelay={ms}[s{i}]")
F.append("".join(f"[s{i}]" for i in range(len(FALAS))) + f"amix=inputs={len(FALAS)}:normalize=0,acompressor=threshold=-20dB:ratio=3:attack=8:release=160:makeup=4dB,apad,atrim=0:42,pan=stereo|c0=c0|c1=c0,asplit[fala][chave]")
F.append("[2:a]volume=-3dB[tr];[tr][chave]sidechaincompress=threshold=0.03:ratio=5:attack=40:release=420[fundo]")
F.append("[fala][fundo]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", voz, "-i", trilha, "-filter_complex", ";".join(F), "-map", "0:v", "-map", "[a]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", "42", "-movflags", "+faststart", saida], check=True)
