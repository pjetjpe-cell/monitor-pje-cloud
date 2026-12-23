# Trilha original do ep. 1, sintetizada do zero (numpy). Uso: python3 trilha.py saida.wav
import sys, wave, numpy as np
SR, D = 44100, 42.0; N = int(SR * D); t = np.arange(N) / SR; R = np.random.default_rng(3)
L = np.zeros(N); E = np.zeros(N)
def filtra(x, a, b):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    F *= 1 / (1 + (f / b) ** 6) * (1 - 1 / (1 + (f / max(a, 1)) ** 6)); return np.fft.irfft(F, len(x))
def poe(x, em, g=1.0, pan=0.0):
    i = int(em * SR); x = x[:max(0, N - i)]; L[i:i + len(x)] += x * g * (1 - max(0, pan)); E[i:i + len(x)] += x * g * (1 + min(0, pan))
def tt(d): return np.arange(int(SR * d)) / SR
def ruido(d, a, b): x = filtra(R.standard_normal(int(SR * d)), a, b); return x / (np.abs(x).max() + 1e-9)
def boom(f0=62, d=2.2): u = tt(d); return np.sin(2 * np.pi * (f0 * .55 * u + f0 * .45 * .12 * (1 - np.exp(-u / .12)))) * np.exp(-u / .55) + .25 * ruido(d, 40, 400) * np.exp(-u / .05)
def tique(f=2100): u = tt(.06); return (np.sin(2 * np.pi * f * u) + .6 * np.sin(2 * np.pi * f * 1.53 * u)) * np.exp(-u / .009) + .5 * ruido(.06, 1500, 7000) * np.exp(-u / .004)
def coracao(em, g): poe(boom(70, .5) * np.exp(-tt(.5) / .16), em, g); poe(boom(58, .5) * np.exp(-tt(.5) / .14), em + .27, g * .7)
ini = [0, 4.6, 9.6, 14.2, 18, 24, 31.5, 36]
base = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(55, .5, 0), (55.4, .45, 1), (82.6, .2, 2), (110.3, .1, .5)]) * (.75 + .25 * np.sin(2 * np.pi * .07 * t))
ar = filtra(R.standard_normal(N), 90, 520); ar /= np.abs(ar).max(); env = np.clip(t / 1.2, 0, 1) * np.clip((D - t) / 1.3, 0, 1)
L += (base * .16 + ar * .07 * (1 + .4 * np.sin(.5 * t))) * env; E += (base * .16 + np.roll(ar, 900) * .07 * (1 + .4 * np.cos(.43 * t))) * env
for i, s in enumerate(ini): poe(boom(), s, .5 if i else .35)
u = tt(2.6); poe(sum(np.sin(2 * np.pi * f * u) * np.exp(-u / d) for f, d in [(1310, .9), (2077, .6), (3170, .4), (4520, .25)]) * .25, 1.9, .3, .2)   # metal da cloche
poe(boom(50, 3), 2.5, .95)
em = 5.0
while em < 8.25: poe(tique(2100 if int(em * 50) % 2 else 1750), em, .34, .15); em += .5 - .43 * min(1, (em - 5) / 2.6)
poe(boom(46, 2.5), 7.2, .7)
for k in range(9): coracao(9.9 + k * .92, .34 + .03 * k)
u = tt(1.7); poe(ruido(1.7, 1800, 6500) * (.35 + .65 * np.abs(np.sin(2 * np.pi * 5.4 * u))) * np.sin(np.pi * u / 1.7) ** .5, 14.5, .2, -.1)                # caneta
poe(boom(44, 3), 16.2, .9)
em, gap = 18.3, .2
while em < 21.3: d = .22; v = tt(d); poe(ruido(d, 900, 5200) * np.sin(np.pi * v / d) ** 2, em, .17, .25 * (-1) ** int(em * 9)); em += gap; gap *= 1.12
u = tt(1.5); poe(ruido(1.5, 300, 2600) * (u / 1.5) ** 3, 20.6, .3); poe(boom(52, 2), 22.1, .6)
for s in (24.5, 25.0): v = tt(.55); poe(ruido(.55, 1200, 4200) * np.sin(np.pi * v / .55), s, .1)
m = np.clip((t - 24) / 3, 0, 1) * np.clip((36 - t) / .5, 0, 1); pad = sum(np.sin(2 * np.pi * f * t + .6 * np.sin(2 * np.pi * .21 * t + f)) for f in (110, 130.8, 164.8, 220.6)) * .028 * m; L += pad; E += np.roll(pad, 700)
v = tt(.9); lig = np.array([1, 0, 1, 0, .3, 1, 0, 1, 1])[np.minimum((v * 10).astype(int), 8)]; poe(np.sign(np.sin(2 * np.pi * 100 * v)) * lig * .5 + ruido(.9, 2000, 7000) * lig * .3, 36, .11); poe(boom(41, 4), 36.9, 1.0)
x = np.tanh(np.stack([L, E], 1) * 1.25); x[-int(.6 * SR):] *= np.linspace(1, 0, int(.6 * SR))[:, None]; x = x / np.abs(x).max() * .89
with wave.open(sys.argv[1], "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
