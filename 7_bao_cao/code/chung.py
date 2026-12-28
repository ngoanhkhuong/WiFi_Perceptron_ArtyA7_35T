"""Hằng số, đọc dữ liệu, số học Q8.8 và thước đo dùng chung cho mọi chương trình."""
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
from sklearn.linear_model import Perceptron
from sklearn.model_selection import train_test_split

GOC = Path(__file__).resolve().parent.parent
TEP_DU_LIEU = GOC / "1_du_lieu" / "wifi_localization.txt"
KET_QUA = GOC / "3_ket_qua"
BANG, HINH = KET_QUA / "bang", KET_QUA / "hinh"
CHECKPOINT = KET_QUA / "checkpoint.json"

COT = [f"WiFi{i}" for i in range(1, 8)]      # 7 cường độ sóng, dBm
DAC_TRUNG = ["WiFi1", "WiFi5"]               # x1, x2 của Perceptron
PHONG_DUONG = 1                              # lớp 1 = Phòng 1, lớp 0 = phòng 2, 3, 4
SEED, SEED_CHIA = 93, 0                      # seed trộn mẫu / seed chia tập
ETA0, SO_EPOCH = 0.1, 120


def doc_du_lieu():
    df = pd.read_csv(TEP_DU_LIEU, sep=r"\s+", header=None, names=COT + ["Phong"])
    if df.shape != (2000, 8) or df.isna().any().any():
        raise ValueError("Tệp dữ liệu phải có 2000 dòng x 8 cột và không có ô trống")
    df["Nhan"] = (df.Phong == PHONG_DUONG).astype(int)
    return df


def chia_tap(df, seed=SEED_CHIA):
    """Train/Validation/Test = 60/20/20, giữ đều tỷ lệ bốn phòng."""
    i = np.arange(len(df))
    tv, te = train_test_split(i, test_size=0.2, stratify=df.Phong, random_state=seed)
    tr, va = train_test_split(tv, test_size=0.25, stratify=df.Phong.to_numpy()[tv], random_state=seed)
    return tr, va, te


def sang_q(x, bit_le=8, tong_bit=16):
    """Làm tròn về số nguyên signed; báo lỗi nếu tràn (không bão hòa)."""
    q = np.rint(np.asarray(x, float) * 2**bit_le).astype(np.int64)
    if (np.abs(q + 0.5) > 2**(tong_bit - 1)).any():
        raise OverflowError(f"Tràn số signed {tong_bit} bit")
    return q


def score_float(z, w, b):
    return np.asarray(z, float) @ np.asarray(w, float) + float(b)


def score_q88(z, w, b):
    """S = X1*W1 + X2*W2 + 256*B, đúng phép tính của RTL (Q18.16, 34 bit)."""
    s = sang_q(z) @ sang_q(w) + (int(sang_q(b)) << 8)
    if (np.abs(s) >= 2**33).any():
        raise OverflowError("Score vượt 34 bit")
    return s


def thuoc_do(y, p):
    y, p = np.asarray(y), np.asarray(p)
    tp, tn = int(((y == 1) & (p == 1)).sum()), int(((y == 0) & (p == 0)).sum())
    fp, fn = int(((y == 0) & (p == 1)).sum()), int(((y == 1) & (p == 0)).sum())
    pre, rec, spe = tp / max(1, tp + fp), tp / max(1, tp + fn), tn / max(1, tn + fp)
    return dict(accuracy=(tp + tn) / len(y), balanced_accuracy=(rec + spe) / 2, precision=pre,
                recall=rec, f1=2 * tp / max(1, 2 * tp + fp + fn), tn=tn, fp=fp, fn=fn, tp=tp, so_loi=fp + fn)


def huan_luyen(ztr, ytr, zva, yva, seed=SEED, eta0=ETA0, so_epoch=SO_EPOCH, lich_su=None):
    """Perceptron; chọn epoch theo Balanced Accuracy -> F1 -> epoch sớm hơn trên Validation."""
    m, tot = Perceptron(eta0=eta0, shuffle=True, random_state=seed, penalty=None), None
    for e in range(1, so_epoch + 1):
        m.partial_fit(ztr, ytr, classes=[0, 1])
        w, b = m.coef_[0].copy(), float(m.intercept_[0])
        va = thuoc_do(yva, score_float(zva, w, b) > 0)
        khoa = (round(va["balanced_accuracy"], 12), round(va["f1"], 12), -e)
        if tot is None or khoa > tot[0]:
            tot = (khoa, e, w, b)
        if lich_su is not None:
            tr = thuoc_do(ytr, score_float(ztr, w, b) > 0)
            lich_su.append(dict(epoch=e, train_acc=tr["accuracy"], val_acc=va["accuracy"],
                                train_bal=tr["balanced_accuracy"], val_bal=va["balanced_accuracy"],
                                train_loi=tr["so_loi"], val_loi=va["so_loi"],
                                **{f"w{k+1}": v for k, v in enumerate(w)}, b=b))
    return tot[1], tot[2], tot[3]


def sha256(tep):
    return hashlib.sha256(Path(tep).read_bytes()).hexdigest()


def luu_bang(df, ten):
    BANG.mkdir(parents=True, exist_ok=True)
    df.to_csv(BANG / ten, index=False, encoding="utf-8-sig")
