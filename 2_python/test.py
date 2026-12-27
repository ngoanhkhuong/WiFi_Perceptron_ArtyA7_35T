"""BƯỚC 2 - Đọc checkpoint (không huấn luyện lại), chấm tập Test, xuất vector cho testbench và VIO.
Chạy: python test.py"""
import json
import numpy as np
import pandas as pd
from chung import *

ck = json.loads(CHECKPOINT.read_text(encoding="utf-8"))
if ck["sha256_du_lieu"] != sha256(TEP_DU_LIEU):
    raise SystemExit("Dữ liệu đã đổi sau khi huấn luyện: hãy chạy lại train.py")
df = doc_du_lieu()
tr, va, te = chia_tap(df, ck["seed_chia_tap"])
X, y = df[DAC_TRUNG].to_numpy(float), df.Nhan.to_numpy()
mu, sd, w, b = np.array(ck["mu"]), np.array(ck["sigma"]), np.array(ck["w_float"]), ck["b_float"]
(W1, W2), B = ck["W_q88"], ck["B_q88"]
Z = (X[te] - mu) / sd
Q = sang_q(Z)
sf, sq = score_float(Z, w, b), score_q88(Z, w, b)
pf, pq = (sf > 0).astype(int), (sq > 0).astype(int)
assert np.array_equal(sq, Q[:, 0] * W1 + Q[:, 1] * W2 + 256 * B)

chi_so = pd.DataFrame([dict(tap="Test", kieu=k, so_mau=len(te), **thuoc_do(y[te], p)) for k, p in (("Float", pf), ("Q8.8", pq))])
luu_bang(chi_so, "chi_so_test.csv")
kq = pd.DataFrame(dict(dong_goc=te + 1, WiFi1=X[te, 0].astype(int), WiFi5=X[te, 1].astype(int), phong=df.Phong.to_numpy()[te], nhan=y[te],
                       X1=Q[:, 0], X2=Q[:, 1], score_float=sf, score_q88=sq, score_thuc=sq / 65536, pred_float=pf, pred_q88=pq))
luu_bang(kq, "du_doan_test.csv")

# Mẫu Test có cặp (WiFi1, WiFi5) đã / chưa từng xuất hiện trong Train
cap = set(map(tuple, X[tr].astype(int)))
moi = np.array([tuple(v) not in cap for v in X[te].astype(int)])
trung = pd.DataFrame([dict(nhom=n, so_mau=int(m.sum()), so_loi=int((pq != y[te])[m].sum()), accuracy=np.mean((pq == y[te])[m]))
                      for n, m in (("Cặp giá trị đã có trong Train", ~moi), ("Cặp giá trị chưa có trong Train", moi))])
luu_bang(trung, "test_theo_cap_trung.csv")

# Golden vector: TOÀN BỘ tập Test. Mỗi dòng hex: X1 X2 W1 W2 B score[33:0] pred nhãn
h = lambda v, bit: f"{int(v) & ((1 << bit) - 1):0{(bit + 3) // 4}x}"
with open(GOC / "5_testbench" / "golden_vectors.mem", "w", newline="\n") as f:
    for q, s, p, t in zip(Q, sq, pq, y[te]):
        f.write("".join([h(q[0], 16), h(q[1], 16), h(W1, 16), h(W2, 16), h(B, 16), h(s, 36), str(p), str(t)]) + "\n")

# Năm phép thử VIO: 2 mẫu Test thật (score trung vị của mỗi lớp) + 3 vector sát biên S = -g, 0, +g.
# g = ƯCLN(W1, W2, 256B) là khoảng cách nhỏ nhất mà score có thể rời khỏi 0 với bộ trọng số này.
g = int(np.gcd.reduce([W1, W2, 256 * B]))
thu = []
for lop, ten in ((0, "Phòng khác (Test)"), (1, "Phòng 1 (Test)")):
    d = kq[(kq.nhan == lop) & (kq.pred_q88 == lop)].sort_values(["score_q88", "dong_goc"])
    r = d.iloc[len(d) // 2]
    thu.append(dict(phep_thu=ten, dong_goc=int(r.dong_goc), WiFi1=int(r.WiFi1), WiFi5=int(r.WiFi5), X1=int(r.X1), X2=int(r.X2)))
x1 = np.arange(-1024, 1025)
for s, ten in ((-g, "Sát biên âm"), (0, "Đúng biên"), (g, "Sát biên dương")):
    tu = s - 256 * B - W1 * x1
    ok = tu % W2 == 0
    c1, c2 = x1[ok], tu[ok] // W2
    k = np.argmin(np.abs(c1) + np.abs(c2))
    thu.append(dict(phep_thu=ten, X1=int(c1[k]), X2=int(c2[k])))
thu = pd.DataFrame(thu).astype({c: "Int64" for c in ("dong_goc", "WiFi1", "WiFi5")})
thu["W1"], thu["W2"], thu["B"] = W1, W2, B
thu["score"] = thu.X1 * W1 + thu.X2 * W2 + 256 * B
thu["pred"] = (thu.score > 0).astype(int)
for c, bit in (("X1", 16), ("X2", 16), ("W1", 16), ("W2", 16), ("B", 16), ("score", 34)):
    thu[c + "_hex"] = [h(v, bit).upper() for v in thu[c]]
luu_bang(thu, "nam_phep_thu_vio.csv")
with open(GOC / "5_testbench" / "vio_vectors.mem", "w", newline="\n") as f:
    for r in thu.itertuples():
        f.write("".join([h(r.X1, 16), h(r.X2, 16), h(W1, 16), h(W2, 16), h(B, 16), h(r.score, 36), str(r.pred), "0"]) + "\n")
# Tệp cho kịch bản Tcl chạy toàn bộ Test trên board
kq[["X1", "X2", "score_q88", "pred_q88", "nhan"]].to_csv(GOC / "6_vivado" / "vector_test_vio.csv", index=False, lineterminator="\n")

print(chi_so[["kieu", "accuracy", "balanced_accuracy", "precision", "recall", "f1", "tn", "fp", "fn", "tp"]].to_string(index=False))
print(trung.to_string(index=False)); print(thu.to_string(index=False)); print("Doi nhan Float/Q8.8:", int((pf != pq).sum()))
print(kq[kq.nhan != kq.pred_q88].to_string(index=False))
