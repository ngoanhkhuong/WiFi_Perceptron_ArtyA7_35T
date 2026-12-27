"""BƯỚC 1 - Huấn luyện Perceptron nhận biết Phòng 1 từ hai sóng WiFi, lưu checkpoint float và Q8.8.
Không đọc nhãn của tập Test.   Chạy: python train.py [--seed 93] [--eta0 0.1] [--epochs 120]"""
import argparse
import json
import numpy as np
import pandas as pd
import sklearn
from chung import *

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--seed", type=int, default=SEED)
ap.add_argument("--eta0", type=float, default=ETA0)
ap.add_argument("--epochs", type=int, default=SO_EPOCH)
a = ap.parse_args()

df = doc_du_lieu()
tr, va, te = chia_tap(df)
X, y = df[DAC_TRUNG].to_numpy(float), df.Nhan.to_numpy()
mu, sd = X[tr].mean(0), X[tr].std(0)            # scaler chỉ tính từ Train (ddof=0)
Z = (X - mu) / sd

lich_su = []
epoch, w, b = huan_luyen(Z[tr], y[tr], Z[va], y[va], a.seed, a.eta0, a.epochs, lich_su)
W, B = sang_q(w), int(sang_q(b))
luu_bang(pd.DataFrame(lich_su), "lich_su_huan_luyen.csv")

dong = []
for tap, i in (("Train", tr), ("Validation", va)):
    for kieu, p in (("Float", score_float(Z[i], w, b) > 0), ("Q8.8", score_q88(Z[i], w, b) > 0)):
        dong.append(dict(tap=tap, kieu=kieu, so_mau=len(i), **thuoc_do(y[i], p)))
luu_bang(pd.DataFrame(dong), "chi_so_train_val.csv")
luu_bang(pd.DataFrame({"dong_goc": np.r_[tr, va, te] + 1,
                       "tap": ["Train"] * len(tr) + ["Validation"] * len(va) + ["Test"] * len(te)}).sort_values("dong_goc"),
         "chia_tap.csv")

KET_QUA.mkdir(exist_ok=True)
CHECKPOINT.write_text(json.dumps({
    "dac_trung": DAC_TRUNG, "lop_duong": f"Phong {PHONG_DUONG}", "seed": a.seed, "seed_chia_tap": SEED_CHIA,
    "eta0": a.eta0, "so_epoch": a.epochs, "epoch_chon": epoch, "so_mau": {"train": len(tr), "validation": len(va), "test": len(te)},
    "mu": mu.tolist(), "sigma": sd.tolist(), "w_float": w.tolist(), "b_float": b,
    "W_q88": W.tolist(), "B_q88": B, "sha256_du_lieu": sha256(TEP_DU_LIEU), "sklearn": sklearn.__version__,
}, indent=2), encoding="utf-8")
print(f"Epoch chon = {epoch}; w = {w}, b = {b}\nQ8.8: W1 = {W[0]}, W2 = {W[1]}, B = {B}\nmu = {mu}, sigma = {sd}")
print(pd.DataFrame(dong)[["tap", "kieu", "so_mau", "accuracy", "balanced_accuracy", "f1", "so_loi"]].to_string(index=False))
