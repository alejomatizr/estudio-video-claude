import sys, numpy as np
sys.path.insert(0, "scripts")
import sfz_render as R
V = "tools/samples/vsco2ce/"
BPM = 124; B = 60 / BPM; S16 = B / 4                    # semicorchea = 0.121 s
bars = 8                                                # 8 compases ≈ 15.5 s
# ostinato de chelo (re menor), spiccato en semicorcheas: D2 D2 F2 D2 A2 D2 F2 E2
pat = [38, 38, 41, 38, 45, 38, 41, 40]
cello, basses, vln, timp = [], [], [], []
for bar in range(bars):
    for i in range(16):
        t = (bar * 16 + i) * S16
        p = pat[i % 8] + (0 if bar < 6 else 0)
        vel = 70 + 30 * (i % 4 == 0) + int(25 * bar / bars)
        cello.append((p, t, t + S16 * 0.9, min(vel, 127)))
# contrabajo: pedal de re, entra en el compás 3
basses.append((26, 2 * 16 * S16, 8 * 16 * S16, 90))
# violines: trémolo en la octava alta que crece desde el compás 5 (re → fa)
vln.append((62, 4 * 16 * S16, 6 * 16 * S16, 70))
vln.append((65, 6 * 16 * S16, 8 * 16 * S16, 105))
# timbales: golpe en el 1 del compás 7 y en el final
for b in (6, 7):
    timp.append((38, b * 16 * S16, b * 16 * S16 + 1.5, 120))
end = bars * 16 * S16
parts = [(V + "CelloEnsSpic.sfz", cello, 0), (V + "ContrabassSusVB.sfz", basses, -2),
         (V + "SViolinTrem.sfz", vln, -6), (V + "Timpani.sfz", timp, -3)]
mix = np.zeros((int((end + 3) * R.SR), 2), np.float32)
for sfz, notes, g in parts:
    x = R.render(sfz, notes, tail=3.0, gain_db=g)
    n = min(len(x), len(mix)); mix[:n] += x[:n]
    print(sfz.split("/")[-1], len(notes), "notas", f"pico {np.abs(x).max():.2f}")
# sala: reverb por convolución con respuesta sintética (ruido con caída de 1.6 s), 18 % húmeda
rng = np.random.default_rng(1)
L = int(1.6 * R.SR); ir = rng.standard_normal((L, 2)).astype(np.float32) * np.exp(-np.arange(L) / (0.35 * R.SR))[:, None]
ir /= np.sqrt((ir ** 2).sum(0))
from numpy.fft import rfft, irfft
N = 1 << int(np.ceil(np.log2(len(mix) + L)))
wet = np.stack([irfft(rfft(mix[:, c], N) * rfft(ir[:, c], N), N)[:len(mix)] for c in range(2)], 1)
out = mix + 0.18 * wet / (np.abs(wet).max() + 1e-9) * np.abs(mix).max()
R.write_wav("projects/musica/orquesta/demo_cuerdas_124bpm.wav", out)
print("ok", len(out) / R.SR, "s")
