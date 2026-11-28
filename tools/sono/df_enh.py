"""DeepFilterNet3: WAV (любой sr, моно, 16 бит) → WAV той же частоты. argv: вход выход [предел_подавления_дБ]"""
import sys, time, wave
import numpy as np, torch, torchaudio.functional as AF
from df.enhance import init_df, enhance
inp, out = sys.argv[1], sys.argv[2]
lim = float(sys.argv[3]) if len(sys.argv) > 3 else None
w = wave.open(inp); sr = w.getframerate()
x = torch.from_numpy(np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768)[None]
torch.set_num_threads(8)
t0 = time.time(); model, st, _ = init_df(log_level="WARNING"); print(f"modelo {time.time() - t0:.1f} s, sr {st.sr()}")
x48 = AF.resample(x, sr, st.sr())
t0 = time.time(); y48 = enhance(model, st, x48, atten_lim_db=lim); dt = time.time() - t0
y = AF.resample(y48, st.sr(), sr)[0].numpy()
print(f"{x.shape[1] / sr:.0f} s da sono en {dt:.0f} s; limo {lim}")
with wave.open(out, "wb") as o:
    o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
