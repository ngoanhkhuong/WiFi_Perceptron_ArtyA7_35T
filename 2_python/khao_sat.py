"""Các khảo sát phụ: chọn phòng/cặp sóng, số đặc trưng, seed, cách chia, eta0, số bit, nhiễu, mô hình khác."""
import itertools
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Perceptron
from sklearn.model_selection import cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC, LinearSVC
from chung import *

df = doc_du_lieu()
tr, va, te = chia_tap(df)
y = df.Nhan.to_numpy()


def chuan_hoa(cot, tr=tr):
    X = df[cot].to_numpy(float)
    return (X - X[tr].mean(0)) / X[tr].std(0)


# 1) Chọn phòng và cặp sóng: CHỈ dùng Train, kiểm định chéo 5 phần với bộ phân loại tuyến tính
Z7, dong = chuan_hoa(COT), []
for phong in (1, 2, 3, 4):
    t = (df.Phong.to_numpy()[tr] == phong).astype(int)
    cham = lambda c: cross_val_score(LogisticRegression(class_weight="balanced"), Z7[np.ix_(tr, c)], t,
                                     cv=5, scoring="balanced_accuracy").mean()
    for k in (1, 2):
        for c in itertools.combinations(range(7), k):
            dong.append(dict(phong=phong, so_song=k, song_a=c[0] + 1, song_b=c[-1] + 1, balanced_accuracy=cham(list(c))))
luu_bang(pd.DataFrame(dong), "ks_chon_cap_song.csv")

# 2) Số đặc trưng x 100 seed
dong, Z = [], chuan_hoa(DAC_TRUNG)
for ten, cot in (("WiFi 1", [0]), ("WiFi 5", [1]), ("WiFi 1 + WiFi 5", [0, 1])):
    for s in range(100):
        e, w, b = huan_luyen(Z[tr][:, cot], y[tr], Z[va][:, cot], y[va], seed=s)
        for tap, i in (("Validation", va), ("Test", te)):
            q = thuoc_do(y[i], score_q88(Z[i][:, cot], w, b) > 0)
            f = thuoc_do(y[i], score_float(Z[i][:, cot], w, b) > 0)
            dong.append(dict(dac_trung=ten, seed=s, epoch=e, tap=tap, acc_q88=q["accuracy"], bal_q88=q["balanced_accuracy"],
                             acc_float=f["accuracy"], w1=w[0], w2=w[-1] if len(cot) > 1 else np.nan, b=b))
luu_bang(pd.DataFrame(dong), "ks_seed_dac_trung.csv")

# 3) 30 cách chia dữ liệu và so sánh với mô hình khác
dong = []
for k in range(30):
    a, v, t = chia_tap(df, seed=k)
    z2, z7 = chuan_hoa(DAC_TRUNG, a), chuan_hoa(COT, a)
    for ten, z in (("Perceptron, WiFi 1", z2[:, [0]]), ("Perceptron, WiFi 5", z2[:, [1]]),
                   ("Perceptron Q8.8, 2 sóng", z2), ("Perceptron Q8.8, 7 sóng", z7)):
        _, w, b = huan_luyen(z[a], y[a], z[v], y[v])
        r = thuoc_do(y[t], score_q88(z[t], w, b) > 0)
        dong.append(dict(mo_hinh=ten, chia=k, acc=r["accuracy"], bal=r["balanced_accuracy"]))
    for ten, m in (("Hồi quy logistic, 2 sóng", LogisticRegression()), ("SVM tuyến tính, 2 sóng", LinearSVC(dual=False)),
                   ("k-NN (k=5), 2 sóng", KNeighborsClassifier(5)), ("SVM nhân RBF, 2 sóng", SVC())):
        r = thuoc_do(y[t], m.fit(z2[a], y[a]).predict(z2[t]))
        dong.append(dict(mo_hinh=ten, chia=k, acc=r["accuracy"], bal=r["balanced_accuracy"]))
    dong.append(dict(mo_hinh="Luôn đoán lớp 0", chia=k, acc=1 - y[t].mean(), bal=0.5))
luu_bang(pd.DataFrame(dong), "ks_30_cach_chia.csv")

# 4) Tốc độ học (100 seed): chỉ đổi thang trọng số, nên quyết định sai số làm tròn tương đối
dong = []
for eta in (0.001, 0.002, 0.005, 0.01, 0.015, 0.03, 0.1, 0.3, 1.0, 3.0):
    for s in range(100):
        e, w, b = huan_luyen(Z[tr], y[tr], Z[va], y[va], seed=s, eta0=eta)
        t = np.r_[w, b]
        for tap, i in (("Validation", va), ("Test", te)):
            pf, pq = score_float(Z[i], w, b) > 0, score_q88(Z[i], w, b) > 0
            dong.append(dict(eta0=eta, seed=s, epoch=e, tap=tap, acc_float=np.mean(pf == y[i]), acc_q88=np.mean(pq == y[i]),
                             doi_nhan=int((pf != pq).sum()), sai_so_trong_so=np.linalg.norm(sang_q(t) / 256 - t) / np.linalg.norm(t),
                             W_max=int(np.abs(sang_q(t)).max())))
luu_bang(pd.DataFrame(dong), "ks_eta0.csv")

# 5) Số bit phần lẻ (100 seed): lượng tử hóa cả đầu vào, trọng số và bias
dong = []
for s in range(100):
    e, w, b = huan_luyen(Z[tr], y[tr], Z[va], y[va], seed=s)
    for n in range(0, 13):
        for tap, i in (("Validation", va), ("Test", te)):
            p = sang_q(Z[i], n, 32) @ sang_q(w, n, 32) + (int(sang_q(b, n, 32)) << n) > 0
            dong.append(dict(bit_le=n, seed=s, tap=tap, acc=np.mean(p == y[i]),
                             doi_nhan=int((p != (score_float(Z[i], w, b) > 0)).sum())))
luu_bang(pd.DataFrame(dong), "ks_so_bit.csv")

# 6) Độ bền: nhiễu ngẫu nhiên và độ lệch chung của RSSI, mô hình seed 93
e, w, b = huan_luyen(Z[tr], y[tr], Z[va], y[va])
X, mu, sd = df[DAC_TRUNG].to_numpy(float), df[DAC_TRUNG].to_numpy(float)[tr].mean(0), df[DAC_TRUNG].to_numpy(float)[tr].std(0)
rng, dong = np.random.default_rng(SEED), []
for sig in range(0, 11):
    for lan in range(200 if sig else 1):
        r = thuoc_do(y[te], score_q88((X[te] + rng.normal(0, 1, (len(te), 2)) * sig - mu) / sd, w, b) > 0)
        dong.append(dict(kieu="nhieu", muc_dB=sig, lan=lan, acc=r["accuracy"], recall=r["recall"], bal=r["balanced_accuracy"]))
for d in range(-10, 11):
    r = thuoc_do(y[te], score_q88((X[te] + d - mu) / sd, w, b) > 0)
    dong.append(dict(kieu="lech", muc_dB=d, lan=0, acc=r["accuracy"], recall=r["recall"], bal=r["balanced_accuracy"]))
luu_bang(pd.DataFrame(dong), "ks_do_ben.csv")
print("Xong khao_sat.py")
