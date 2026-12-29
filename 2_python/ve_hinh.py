"""BƯỚC 4 - Vẽ toàn bộ hình từ số liệu đã lưu trong 3_ket_qua (PDF cho báo cáo, PNG để xem nhanh).
Chạy sau train.py, khao_sat.py, test.py; hình dạng sóng cần thêm các tệp VCD của chay_icarus.py."""
import json
import shutil
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import FuncFormatter
from chung import *

XANH, CAM, NGOC, TIM = "#257de0", "#f47230", "#00b894", "#6a4ce2"
MUC, NHAT, LUOI = "#222222", "#666666", "#eceae4"
C0, C1 = XANH, CAM                                   # lớp 0 / lớp 1
PHONG = {1: (CAM, "^"), 2: (XANH, "o"), 3: (NGOC, "s"), 4: ("#55554f", "D")}
DO_XANH = LinearSegmentedColormap.from_list("x", ["#f3f7fd", "#9cc3f3", "#257de0", "#0e3f7a"])
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#b5b3ab", "axes.labelcolor": "#444444", "text.color": MUC, "xtick.color": NHAT,
                     "ytick.color": NHAT, "axes.titlesize": 8.5, "axes.titleweight": "bold", "axes.titlelocation": "left",
                     "axes.grid": True, "grid.color": LUOI, "grid.linewidth": .6, "axes.axisbelow": True,
                     "legend.frameon": False, "legend.fontsize": 7.5, "lines.linewidth": 1.5, "pdf.fonttype": 42})
R = 6.3
BC_HINH = GOC / "7_bao_cao" / "hinh"
HINH.mkdir(parents=True, exist_ok=True)
doc = lambda f: pd.read_csv(BANG / f)
vn = lambda v, n=2: f"{v:.{n}f}".replace(".", ",").replace("-", "−")
phay = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",").replace("-", "−"))


def luu(fig, ten):
    for a in fig.axes:
        for t in (a.xaxis, a.yaxis):
            if type(t.get_major_formatter()).__name__ == "ScalarFormatter":
                t.set_major_formatter(phay)
    fig.savefig(HINH / f"{ten}.pdf", bbox_inches="tight", pad_inches=.03, dpi=250)
    fig.savefig(HINH / f"{ten}.png", bbox_inches="tight", pad_inches=.03, dpi=170)
    # Năm waveform trong báo cáo là ảnh chụp Vivado XSim thực tế.
    # Giữ riêng hình dựng từ VCD Icarus trong 3_ket_qua/hinh.
    if ten not in {"song_golden", "song_do_tre", "song_lien_tiep", "song_reset", "song_wrapper"}:
        shutil.copy(HINH / f"{ten}.pdf", BC_HINH)
    plt.close(fig)


def chu_giai(ax, n=3, y=-.2, **k):
    for h in ax.legend(loc="upper center", bbox_to_anchor=(.5, y), ncol=n, handletextpad=.4, columnspacing=1.3, **k).legend_handles:
        h.set_alpha(1)


ck = json.loads(CHECKPOINT.read_text(encoding="utf-8"))
mu, sd, w, b = np.array(ck["mu"]), np.array(ck["sigma"]), np.array(ck["w_float"]), ck["b_float"]
(W1, W2), B = ck["W_q88"], ck["B_q88"]
df = doc_du_lieu()
tr, va, te = chia_tap(df)
X, y, phong = df[DAC_TRUNG].to_numpy(float), df.Nhan.to_numpy(), df.Phong.to_numpy()
TEN = [f"WiFi {i}" for i in range(1, 8)]
rung = np.random.default_rng(0).uniform(-.35, .35, X.shape)      # xê dịch nhỏ cho dễ nhìn (số đo là số nguyên)
XL, YL = (-77, -8), (-92, -33)


def duong(ax, w, b, mau=MUC, **k):
    yy = np.array(YL, float)
    ax.plot(mu[0] + sd[0] * (-b - w[1] * (yy - mu[1]) / sd[1]) / w[0], yy, c=mau, **k)


# ---------- DỮ LIỆU ----------
fig, ax = plt.subplots(figsize=(R, 2.3)); trai = np.zeros(3); hang = ["Test", "Validation", "Train"]
for p, (c, _) in PHONG.items():
    n = np.array([(phong[i] == p).sum() for i in (te, va, tr)])
    ax.barh(hang, n, left=trai, color=c, height=.55, edgecolor="white", lw=1.5, label=f"Phòng {p}")
    for k in range(3):
        ax.text(trai[k] + n[k] / 2, k, n[k], ha="center", va="center", color="white", fontweight="bold")
    trai += n
ax.set(xlabel="Số mẫu"); ax.grid(axis="y", visible=False); chu_giai(ax, 4, -.25); luu(fig, "chia_tap")

fig, ax = plt.subplots(1, 7, figsize=(R, 2.7), sharey=True)
for j, a in enumerate(ax):
    bp = a.boxplot([df[COT[j]][tr][phong[tr] == p] for p in (1, 2, 3, 4)], widths=.65, patch_artist=True,
                   flierprops=dict(marker=".", ms=2, mec=NHAT), medianprops=dict(c="white", lw=1.4), whiskerprops=dict(c=NHAT), capprops=dict(c=NHAT))
    for q, p in zip(bp["boxes"], PHONG):
        q.set(facecolor=PHONG[p][0], edgecolor="none")
    a.set_title(TEN[j], loc="center"); a.grid(axis="x", visible=False)
ax[0].set_ylabel("Cường độ sóng (dBm)"); fig.supxlabel("Phòng", fontsize=8, color="#444444"); fig.tight_layout(w_pad=.3); luu(fig, "hop_7_song")

fig, ax = plt.subplots(figsize=(3.6, 3.1)); M = df[COT].iloc[tr].corr().to_numpy()
im = ax.imshow(M, cmap=LinearSegmentedColormap.from_list("d", ["#d4541a", "#f7c5a8", "#f4f4f2", "#a9cbf5", "#1b63b8"]), vmin=-1, vmax=1)
for i in range(7):
    for j in range(7):
        ax.text(j, i, vn(M[i, j]), ha="center", va="center", fontsize=6.5, color="white" if abs(M[i, j]) > .75 else MUC)
ax.set_xticks(range(7), range(1, 8)); ax.set_yticks(range(7), TEN); ax.set_xlabel("WiFi"); ax.grid(False)
fig.colorbar(im, shrink=.85, label="Hệ số tương quan"); luu(fig, "tuong_quan")

fig, ax = plt.subplots(1, 2, figsize=(R, 2.2), sharey=True)
for a, j in zip(ax, (0, 1)):
    bins = np.arange(X[tr, j].min() - .5, X[tr, j].max() + 2.5, 2)
    for k, c, t in ((0, C0, "Phòng 2, 3, 4"), (1, C1, "Phòng 1")):
        a.hist(X[tr, j][y[tr] == k], bins, color=c, alpha=.7, label=t, density=True)
    a.set(xlabel=f"{('WiFi 1', 'WiFi 5')[j]} (dBm)", title=f"({'ab'[j]}) {('WiFi 1', 'WiFi 5')[j]}")
ax[0].set_ylabel("Mật độ"); h, l = ax[0].get_legend_handles_labels(); fig.tight_layout()
fig.legend(h, l, loc="upper center", bbox_to_anchor=(.5, .02), ncol=2); luu(fig, "phan_bo_hai_song")

fig, ax = plt.subplots(figsize=(4.7, 3.5))
for p, (c, m) in PHONG.items():
    i = tr[phong[tr] == p]; ax.scatter(*(X + rung)[i].T, s=14, c=c, marker=m, alpha=.75, lw=.3, ec="white", label=f"Phòng {p}")
for p, xy in {1: (-71, -88), 2: (-22, -84.5), 3: (-44, -51), 4: (-52, -41)}.items():
    ax.text(*xy, f"Phòng {p}", fontweight="bold", ha="center")
ax.set(xlabel="WiFi 1 (dBm)", ylabel="WiFi 5 (dBm)", xlim=XL, ylim=YL); chu_giai(ax, 4, -.16, markerscale=1.4); luu(fig, "bon_phong")

d = doc("ks_chon_cap_song.csv"); fig, ax = plt.subplots(1, 2, figsize=(R, 2.75), gridspec_kw=dict(width_ratios=[1.05, 1]))
M = np.full((7, 7), np.nan)
for r in d[d.phong == 1].itertuples():
    M[r.song_b - 1, r.song_a - 1] = r.balanced_accuracy * 100
ax[0].imshow(M, cmap=DO_XANH, vmin=50, vmax=100, aspect="auto")
for i in range(7):
    for j in range(i + 1):
        ax[0].text(j, i, vn(M[i, j], 1), ha="center", va="center", fontsize=6.8, color="white" if M[i, j] > 78 else MUC,
                   fontweight="bold" if (i, j) == (4, 0) else None)
ax[0].add_patch(plt.Rectangle((-.5, 3.5), 1, 1, fill=False, ec=CAM, lw=2)); ax[0].grid(False)
ax[0].set_xticks(range(7), range(1, 8)); ax[0].set_yticks(range(7), TEN); ax[0].set(xlabel="WiFi", title="(a) Phòng 1 với các phòng khác (%)")
g = d.groupby(["phong", "so_song"]).balanced_accuracy.max().unstack() * 100
for k, c, t, dx in ((1, "#9cc3f3", "1 sóng tốt nhất", -.19), (2, XANH, "2 sóng tốt nhất", .19)):
    ax[1].bar(g.index + dx, g[k], .36, color=c, label=t)
    for p, v in g[k].items():
        ax[1].text(p + dx * 1.15, v + 1, vn(v, 1), ha="center", fontsize=5.8)
ax[1].set(ylim=(0, 108), xticks=(1, 2, 3, 4), xlabel="Phòng cần nhận biết", ylabel="Balanced accuracy (%)", title="(b) Từng phòng với phần còn lại")
ax[1].grid(axis="x", visible=False); chu_giai(ax[1], 2, -.2); fig.tight_layout(); luu(fig, "chon_cap_song")

# ---------- HUẤN LUYỆN ----------
L, E = doc("lich_su_huan_luyen.csv"), ck["epoch_chon"]
fig, ax = plt.subplots(1, 2, figsize=(R, 2.3))
for a, c, t in ((ax[0], "bal", "Balanced accuracy (%)"), (ax[1], "loi", "Số mẫu phân loại sai")):
    k = 100 if c == "bal" else 1
    a.plot(L.epoch, L[f"train_{c}"] * k, c=XANH, lw=1, label="Train"); a.plot(L.epoch, L[f"val_{c}"] * k, c=CAM, lw=1, label="Validation")
    a.axvline(E, c=MUC, ls=":", lw=1.2, label=f"Epoch {E}"); a.set(xlabel="Epoch", ylabel=t)
h, l = ax[0].get_legend_handles_labels(); fig.tight_layout(); fig.legend(h, l, loc="upper center", bbox_to_anchor=(.5, .02), ncol=3); luu(fig, "hoc_theo_epoch")

fig, ax = plt.subplots(figsize=(R * .85, 2.3))
for c, m, t in (("w1", XANH, "$w_1$"), ("w2", CAM, "$w_2$"), ("b", NGOC, "$b$")):
    ax.plot(L.epoch, L[c], c=m, lw=1.1, label=t)
ax.axvline(E, c=MUC, ls=":", lw=1.2, label=f"Epoch {E}"); ax.set(xlabel="Epoch", ylabel="Giá trị float"); chu_giai(ax, 4, -.2); luu(fig, "trong_so_epoch")

fig, ax = plt.subplots(figsize=(4.7, 3.4))
for k, c, m, t in ((0, C0, "o", "Phòng khác"), (1, C1, "^", "Phòng 1")):
    i = tr[y[tr] == k]; ax.scatter(*(X + rung)[i].T, s=9, c=c, marker=m, alpha=.35, lw=0, label=t)
for n, (e, m) in enumerate(zip((1, 2, 3), ("#bbbbbb", "#999999", "#777777"))):
    r = L.iloc[e - 1]; duong(ax, (r.w1, r.w2), r.b, m, ls=("-", "--", ":")[n], lw=1.3, label=f"Epoch {e}")
duong(ax, w, b, MUC, lw=2, label=f"Epoch {E} (chọn)")
ax.set(xlabel="WiFi 1 (dBm)", ylabel="WiFi 5 (dBm)", xlim=XL, ylim=YL); chu_giai(ax, 3, -.16, markerscale=1.8); luu(fig, "bien_qua_epoch")

# ---------- KẾT QUẢ ----------
T, chi = doc("du_doan_test.csv"), pd.concat([doc("chi_so_train_val.csv"), doc("chi_so_test.csv")])
fig, ax = plt.subplots(1, 3, figsize=(R, 2.05))
for a, t in zip(ax, ("Train", "Validation", "Test")):
    r = chi[(chi.tap == t) & (chi.kieu == "Q8.8")].iloc[0]; M = np.array([[r.tn, r.fp], [r.fn, r.tp]])
    a.imshow(M / M.sum(1, keepdims=True), cmap=DO_XANH, vmin=0, vmax=1); a.grid(False)
    for i in range(2):
        for j in range(2):
            a.text(j, i, M[i, j], ha="center", va="center", fontsize=11, fontweight="bold", color="white" if i == j else MUC)
    a.set_xticks((0, 1), ("Khác", "Phòng 1")); a.set_yticks((0, 1), ("Khác", "Phòng 1") if t == "Train" else ("", ""))
    a.set(xlabel="Dự đoán", title=f"{t} ({M.sum()} mẫu)".replace("1200", "1.200"))
ax[0].set_ylabel("Nhãn thật"); fig.tight_layout(); luu(fig, "ma_tran_nham_lan")

fig, ax = plt.subplots(figsize=(5.2, 3.8)); Xt = X[te] + rung[te]; nh, sai = T.nhan.to_numpy(), (T.nhan != T.pred_q88).to_numpy()
for k, c, m, t in ((0, C0, "o", "Phòng khác"), (1, C1, "^", "Phòng 1")):
    ax.scatter(*Xt[nh == k].T, s=16, c=c, marker=m, alpha=.75, lw=.3, ec="white", label=t)
ax.scatter(*Xt[sai].T, s=70, fc="none", ec=MUC, lw=1.1, label=f"Phân loại sai ({sai.sum()} mẫu)")
duong(ax, w, b, NHAT, lw=2.6, label="Biên Float"); duong(ax, (W1 / 256, W2 / 256), B / 256, NGOC, lw=1.4, ls="--", label="Biên Q8.8")
ax.set(xlabel="WiFi 1 (dBm)", ylabel="WiFi 5 (dBm)", xlim=XL, ylim=YL); chu_giai(ax, 3, -.15); luu(fig, "ranh_gioi_test")

fig, ax = plt.subplots(figsize=(R * .9, 2.3)); cot = ["accuracy", "balanced_accuracy", "precision", "recall", "f1"]; xx = np.arange(5)
for t, c, dx in (("Train", "#9cc3f3", -.27), ("Validation", XANH, 0), ("Test", "#0e3f7a", .27)):
    r = chi[(chi.tap == t) & (chi.kieu == "Q8.8")][cot].iloc[0] * 100; ax.bar(xx + dx, r, .25, color=c, label=t)
    for i, v in enumerate(r):
        ax.text(i + dx, v + .2, vn(v, 1), ha="center", fontsize=6.3)
ax.set(ylim=(85, 101), xticks=xx, xticklabels=["Accuracy", "Balanced acc.", "Precision", "Recall", "F1"], ylabel="Giá trị (%)")
ax.grid(axis="x", visible=False); chu_giai(ax, 3, -.14); luu(fig, "chi_so_ba_tap")

fig, ax = plt.subplots(figsize=(R * .85, 2.3)); s = T.score_thuc
for k, c, t in ((0, C0, "Phòng khác"), (1, C1, "Phòng 1")):
    ax.hist(s[nh == k], np.arange(-2.8, 1.9, .1), color=c, alpha=.7, label=t)
ax.axvline(0, c=MUC, ls="--", lw=1.2, label="Ngưỡng $S=0$"); ax.set(xlabel="Score Q8.8 (đơn vị thực)", ylabel="Số mẫu Test"); chu_giai(ax, 3, -.21); luu(fig, "phan_bo_score")

fig, ax = plt.subplots(1, 2, figsize=(R, 2.3)); er = (T.score_thuc - T.score_float).to_numpy()
ax[0].scatter(T.score_float, er * 1000, s=8, c=XANH, alpha=.6, lw=0); ax[0].axhline(0, c=MUC, lw=.8)
Zt = (X[te] - mu) / sd; ep = 1 / 512; chan = (ep * np.abs(w).sum() + ep * np.abs(Zt).sum(1) + 2 * ep**2 + ep); o = np.argsort(T.score_float)
ax[0].scatter(T.score_float, chan * 1000, s=4, c=CAM, lw=0); ax[0].scatter(T.score_float, -chan * 1000, s=4, c=CAM, lw=0)
ax[0].text(.98, .93, "cam: chặn lý thuyết ±E", transform=ax[0].transAxes, ha="right", fontsize=6.8, color=NHAT)
ax[0].set(xlabel="Score Float", ylabel="Sai khác (×10⁻³)", title="(a) Theo từng mẫu", ylim=(-19, 23))
ax[1].hist(er * 1000, 30, color=XANH); ax[1].axvline(0, c=MUC, lw=.8); ax[1].set(xlabel="Sai khác score Q8.8 − Float (×10⁻³)", ylabel="Số mẫu Test", title="(b) Phân bố")
fig.tight_layout(); luu(fig, "sai_so_luong_tu")
assert (np.abs(er) <= chan).all()

fig, ax = plt.subplots(figsize=(R * .7, 2.2)); u = np.abs(s); q = np.quantile(u, [0, .1, .25, .5, 1]); nhom = np.clip(np.searchsorted(q, u, "right") - 1, 0, 3)
for k in range(4):
    m = nhom == k; ax.bar(k, 100 * sai[m].mean(), .6, color=XANH); ax.text(k, 100 * sai[m].mean() + .4, f"{sai[m].sum()}/{m.sum()} mẫu\n{vn(100 * sai[m].mean(), 1)}%", ha="center", fontsize=6.8)
ax.set(xticks=range(4), xticklabels=[f"{vn(q[k])}–{vn(q[k + 1])}" for k in range(4)], xlabel="Khoảng |score Q8.8|", ylabel="Tỷ lệ lỗi (%)"); ax.margins(y=.25)
ax.grid(axis="x", visible=False); luu(fig, "loi_theo_khoang_cach")
pd.DataFrame(dict(tu=q[:-1], den=q[1:], mau=[(nhom == k).sum() for k in range(4)], loi=[sai[nhom == k].sum() for k in range(4)])).to_csv(BANG / "loi_theo_score.csv", index=False)

fig, ax = plt.subplots(figsize=(R * .8, 2.4)); ng = np.linspace(-1, 1, 401); P = nh == 1
ax.plot(ng, [100 * (s[P] > v).mean() for v in ng], c=CAM, label="Recall (nhận đúng Phòng 1)"); ax.plot(ng, [100 * (s[~P] <= v).mean() for v in ng], c=XANH, label="Specificity (loại đúng phòng khác)")
ax.axvline(0, c=MUC, ls="--", lw=1.1, label="Ngưỡng dùng trên FPGA"); ax.set(xlabel="Ngưỡng so sánh score", ylabel="Tỷ lệ trên Test (%)", ylim=(60, 101)); chu_giai(ax, 3, -.2); luu(fig, "quet_nguong")

# ---------- ĐO TRÊN BOARD (tệp do 6_vivado/3_test_board.tcl ghi ra) ----------
if (BANG / "ket_qua_board.csv").exists():
    bd = doc("ket_qua_board.csv")
    sai = (bd.pred_board != bd.nhan).to_numpy()
    fig, ax = plt.subplots(1, 2, figsize=(R, 2.75))
    for k, c, m, t in ((0, C0, "o", "Board trả về 0"), (1, C1, "^", "Board trả về 1")):
        q = bd[bd.pred_board == k]; ax[0].scatter(q.X1, q.X2, s=11, c=c, marker=m, alpha=.75, lw=.3, ec="white", label=t)
    ax[0].scatter(bd.X1[sai], bd.X2[sai], s=48, fc="none", ec=MUC, lw=.9, label=f"Sai so với nhãn thật ({sai.sum()} mẫu)")
    xx = np.array([-480, 420]); ax[0].plot(xx, -(W1 * xx + 256 * B) / W2, c=MUC, lw=1.2, label="Đường $S=0$")
    ax[0].set(xlim=(-480, 920), ylim=(-790, 680), xlabel="X1 (số nguyên Q8.8)", ylabel="X2 (số nguyên Q8.8)", title="(a) Nhãn đọc từ board")
    lim = (-185, 130); ax[1].plot(lim, lim, c=CAM, lw=1, label="y = x")
    ax[1].scatter(bd.score_python / 1000, bd.score_board / 1000, s=9, c=XANH, alpha=.7, lw=0, label="400 mẫu Test")
    ax[1].set(xlim=lim, ylim=lim, xlabel="Score tính bằng Python (×10³)", ylabel="Score đọc từ board (×10³)", title="(b) So khớp score")
    fig.tight_layout(w_pad=1.6)
    for a, n in ((ax[0], 2), (ax[1], 2)):
        chu_giai(a, n, -.22, markerscale=1.1)
    luu(fig, "board_400")

# ---------- KHẢO SÁT ----------
d = doc("ks_seed_dac_trung.csv"); rg = np.random.default_rng(1)
fig, ax = plt.subplots(figsize=(R * .9, 2.3))
for k, (t, c) in enumerate((("WiFi 1 + WiFi 5", XANH), ("WiFi 5", "#8a8a86"), ("WiFi 1", "#8a8a86"))):
    v = d[(d.dac_trung == t) & (d.tap == "Test")].acc_q88 * 100
    ax.scatter(v, k + rg.uniform(-.2, .2, 100), s=10, c=c, alpha=.5, lw=0); ax.plot([v.median()] * 2, [k - .32, k + .32], c=MUC, lw=2)
    ax.text(v.median(), k + .37, f"trung vị {vn(v.median())}%", ha="center", fontsize=6.8)
ax.axvline(75, c=CAM, ls="--", lw=1); ax.text(74.6, 2.72, "luôn đoán “phòng khác”: 75%", fontsize=6.8, color=NHAT, ha="right")
ax.set(yticks=range(3), yticklabels=["WiFi 1 + WiFi 5", "Chỉ WiFi 5", "Chỉ WiFi 1"], xlabel="Accuracy Q8.8 trên Test (%), mỗi chấm là một seed", ylim=(-.5, 3)); ax.grid(axis="y", visible=False); luu(fig, "so_dac_trung")

v = d[d.dac_trung == "WiFi 1 + WiFi 5"]; fig, ax = plt.subplots(1, 2, figsize=(R, 2.3))
for k, t in enumerate(("Validation", "Test")):
    q = v[v.tap == t].acc_q88 * 100; n, c = np.unique(q.round(2), return_counts=True); a = ax[k]; a.bar(n, c, .2, color=XANH)
    z = q[v[v.tap == t].seed == SEED].iloc[0]; a.axvline(z, c=CAM, lw=1.5, ls="--"); a.set(xlabel="Accuracy Q8.8 (%)", ylabel="Số seed", title=f"({'ab'[k]}) {t}; đường cam: seed {SEED}"); a.set_ylim(0, c.max() * 1.15)
fig.tight_layout(); luu(fig, "khao_sat_seed")

d = doc("ks_30_cach_chia.csv"); g = d.groupby("mo_hinh").acc.agg(["mean", "min", "max"]).sort_values("mean") * 100
fig, ax = plt.subplots(figsize=(R * .95, 2.7))
for k, (t, r) in enumerate(g.iterrows()):
    c = XANH if t == "Perceptron Q8.8, 2 sóng" else "#9a9993"; ax.plot([r["min"], r["max"]], [k, k], c=c, lw=2.2, alpha=.55, solid_capstyle="round"); ax.scatter(r["mean"], k, s=34, c=c, zorder=3)
    ax.text(101, k, vn(r["mean"]), va="center", fontsize=7.2, fontweight="bold" if c == XANH else None)
ax.set(yticks=range(len(g)), yticklabels=g.index, xlabel="Accuracy trên Test (%): chấm là trung bình, vạch là khoảng nhỏ nhất – lớn nhất", xlim=(60, 104)); ax.grid(axis="y", visible=False); luu(fig, "so_mo_hinh")

d = doc("ks_eta0.csv"); g = d[d.tap == "Validation"].groupby("eta0")[["sai_so_trong_so", "doi_nhan"]].mean()
fig, ax = plt.subplots(1, 2, figsize=(R, 2.3)); ax[0].loglog(g.index, g.sai_so_trong_so * 100, c=XANH, marker="o", ms=4); ax[0].axvline(ETA0, c=CAM, ls="--", lw=1.2)
ax[0].set(xlabel=r"Tốc độ học $\eta_0$", ylabel="Sai số làm tròn trọng số (%)", title="(a) Sai số tương đối của (w₁, w₂, b)")
ax[1].semilogx(g.index, g.doi_nhan, c=XANH, marker="o", ms=4); ax[1].axvline(ETA0, c=CAM, ls="--", lw=1.2, label=r"$\eta_0=0{,}1$ được dùng"); ax[1].legend(loc="center left", bbox_to_anchor=(.62, .55))
ax[1].set(xlabel=r"Tốc độ học $\eta_0$", ylabel="Số mẫu đổi nhãn / 400", title="(b) Đổi nhãn Float → Q8.8"); fig.tight_layout()
for a in ax: a.xaxis.set_major_formatter(phay)
ax[0].yaxis.set_major_formatter(phay); luu(fig, "khao_sat_eta0")

d = doc("ks_so_bit.csv"); g = d[d.tap == "Validation"].groupby("bit_le").acc.agg(["mean", "min", "max"]) * 100
fig, ax = plt.subplots(figsize=(R * .85, 2.4)); ax.fill_between(g.index, g["min"], g["max"], color="#cfe1f8", lw=0, label="Khoảng nhỏ nhất – lớn nhất của 100 seed")
ax.plot(g.index, g["mean"], c=XANH, marker="o", ms=4, label="Trung bình"); ax.axvline(8, c=CAM, ls="--", lw=1.2, label="Q8.8 của đề tài"); ax.set(xlabel="Số bit phần lẻ", ylabel="Accuracy Validation (%)", xticks=range(13)); chu_giai(ax, 3, -.2); luu(fig, "khao_sat_so_bit")

d = doc("ks_do_ben.csv"); fig, ax = plt.subplots(1, 2, figsize=(R, 2.4), sharey=True)
for a, k, t, xl in ((ax[0], "nhieu", "(a) Nhiễu ngẫu nhiên", "Độ lệch chuẩn của nhiễu (dB)"), (ax[1], "lech", "(b) Lệch chung cả hai sóng", "Độ lệch cộng vào RSSI (dB)")):
    g = d[d.kieu == k].groupby("muc_dB")[["acc", "recall"]].mean() * 100; a.plot(g.index, g.acc, c=XANH, marker="o", ms=3, label="Accuracy"); a.plot(g.index, g.recall, c=CAM, marker="^", ms=3, label="Recall")
    a.set(xlabel=xl, title=t)
ax[0].set(ylabel="Giá trị trên Test (%)", ylim=(0, 103)); h, l = ax[0].get_legend_handles_labels(); fig.tight_layout(); fig.legend(h, l, loc="upper center", bbox_to_anchor=(.5, .02), ncol=2); luu(fig, "do_ben")

# ---------- DẠNG SÓNG (từ VCD của Icarus Verilog) ----------
def doc_vcd(tep):
    ten, sig, vt, t = {}, {}, [], 0
    for ln in open(tep, encoding="utf-8"):
        p = ln.split()
        if not p: continue
        if p[0] == "$scope": vt.append(p[2])
        elif p[0] == "$upscope": vt.pop()
        elif p[0] == "$var": ten.setdefault(p[3], []).append(".".join(vt[1:] + [p[4]])); sig[p[3]] = []
        elif p[0][0] == "#": t = int(p[0][1:]) / 1000
        elif p[0][0] == "b": sig[p[1]].append((t, p[0][1:]))
        elif p[0][0] in "01xz" and len(p) == 1 and p[0][1:] in sig: sig[p[0][1:]].append((t, p[0][0]))
    return {n: sig[k] for k, ns in ten.items() for n in ns}


def gia_tri(v, bit, kieu):
    if "x" in v: return "X"
    n = int(v, 2)
    if kieu == "h": return f"{n:0{(bit + 3) // 4}X}"
    return str(n - (1 << bit) if n >> (bit - 1) else n).replace("-", "−")


def song(vcd, hang, t0, t1, ten, rong=R, vach=(), ghi=(), cao=.27):
    S = doc_vcd(KET_QUA / "mo_phong" / f"{vcd}.vcd"); fig, ax = plt.subplots(figsize=(rong, cao * len(hang) + .55))
    for r, (nhan, tin, bit, kieu, mau) in enumerate(hang):
        y0 = -r * 1.35; ev = S[tin]; tr_ = [e for e in ev if e[0] <= t0][-1:] + [e for e in ev if t0 < e[0] < t1]
        doan = [(max(a[0], t0), b_[0], a[1]) for a, b_ in zip(tr_, tr_[1:] + [(t1, "")])]
        gop = []
        for a, b_, v in doan:
            if gop and gop[-1][2] == v: gop[-1] = (gop[-1][0], b_, v)
            elif b_ > a: gop.append((a, b_, v))
        if bit == 1:
            xs = [z for a, b_, _ in gop for z in (a, b_)]; ys = [y0 + .85 * (v == "1") for _, _, v in gop for _ in (0, 1)]
            ax.plot(xs, ys, c=mau, lw=1.1, solid_joinstyle="miter"); ax.fill_between(xs, y0, ys, color=mau, alpha=.13, lw=0)
        else:
            k = (t1 - t0) * .004
            for a, b_, v in gop:
                ax.fill([a, a + k, b_ - k, b_, b_ - k, a + k], [y0 + .42, y0 + .85, y0 + .85, y0 + .42, y0, y0], fc=mau + "18", ec=mau, lw=.8)
                chu = gia_tri(v, bit, kieu)
                if (b_ - a) / (t1 - t0) * rong * 72 * .82 > len(chu) * 4.4 + 3: ax.text((a + b_) / 2, y0 + .4, chu, ha="center", va="center", fontsize=6.3, clip_on=True)
        ax.text(t0 - (t1 - t0) * .012, y0 + .4, nhan, ha="right", va="center", fontsize=7.2, family="DejaVu Sans Mono")
    for v in vach: ax.axvline(v, c=CAM, lw=.9, ls="--", zorder=0)
    for v, c in ghi: ax.text(v, 1.15, c, ha="center", fontsize=7, color="#b34a12")
    ax.set(xlim=(t0, t1), ylim=(-1.35 * (len(hang) - 1) - .3, 1.0), yticks=[], xlabel="Thời gian mô phỏng (ns)")
    ax.spines["left"].set_visible(False); ax.grid(axis="y", visible=False); luu(fig, ten)


if (KET_QUA / "mo_phong" / "tb_wifi_golden.vcd").exists():
    D, V, K = "#3a6ea5", "#00806a", "#777777"
    vao = [("clk", "clk", 1, "", K), ("start", "start", 1, "", D), ("x1", "x1", 16, "s", D), ("x2", "x2", 16, "s", D)]
    ra = [("valid", "valid", 1, "", V), ("score", "score", 34, "s", V), ("pred", "pred", 1, "", V)]
    song("tb_wifi_golden", vao + [("w1", "w1", 16, "s", D), ("w2", "w2", 16, "s", D), ("bias", "bias", 16, "s", D)] + ra, 255, 465, "song_golden")
    song("tb_wifi_golden", vao[:2] + [("x1", "x1", 16, "s", D), ("dut.x1_r", "dut.x1_r", 16, "s", TIM), ("dut.v0", "dut.v0", 1, "", TIM), ("dut.prod1_r", "dut.prod1_r", 32, "s", TIM),
         ("dut.prod2_r", "dut.prod2_r", 32, "s", TIM), ("dut.v1", "dut.v1", 1, "", TIM)] + ra, 45, 85, "song_do_tre", vach=(55, 65, 75), ghi=((55, "$N$"), (65, "$N+1$"), (75, "$N+2$")))
    song("tb_wifi_golden", vao + ra, 12165, 12285, "song_lien_tiep")
    song("tb_perceptron_protocol", [vao[0], ("rst", "rst", 1, "", D), vao[1], ("dut.v0", "dut.v0", 1, "", TIM), ("dut.v1", "dut.v1", 1, "", TIM)] + ra, 310, 400, "song_reset")
    song("tb_top_vio", [vao[0], ("rst", "dut.rst", 1, "", D), ("start", "dut.start", 1, "", D), ("start_pulse", "dut.start_pulse", 1, "", TIM), ("x1", "dut.x1", 16, "s", D), ("x2", "dut.x2", 16, "s", D),
         ("valid", "dut.valid", 1, "", V), ("done", "dut.done", 1, "", V), ("score", "dut.score", 34, "s", V), ("pred", "dut.pred", 1, "", V)], 0, 225, "song_wrapper")
print("Đã vẽ", len(list(HINH.glob("*.pdf"))), "hình")
