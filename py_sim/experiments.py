import os
import sys

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

import cs_algo as algo
import cs_channel as ch

plt.rcParams.update({"font.size": 10, "font.family": "STIXGeneral", "mathtext.fontset": "stix"})

FIG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig")
DIST = np.arange(algo.NFFT) * algo.C / (2 * algo.NFFT * algo.DF)


def save(fig, name):
    os.makedirs(FIG_DIR, exist_ok=True)
    path = os.path.join(FIG_DIR, f"{name}.png")
    fig.savefig(path, dpi=150)
    fig.savefig(os.path.join(FIG_DIR, f"{name}.pdf"), bbox_inches="tight")
    plt.close(fig)
    print(f"zapisano {path}")


def decimal_comma(ax):
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:g}".replace(".", ",")))


def panel_label(ax, text):
    ax.text(0.01, 0.97, text, transform=ax.transAxes, va="top",
            bbox=dict(facecolor="white", edgecolor="none", pad=1))


def e1():
    d = 5.0
    iq_init, iq_refl, valid = ch.generate([(d, 1.0)], rng=np.random.default_rng(0))
    H = algo.combine(iq_init, iq_refl, valid)

    f = ch.F / 1e6
    wrapped = np.full(ch.N_CH, np.nan)
    wrapped[valid] = np.angle(H[valid])
    unwrapped = np.full(ch.N_CH, np.nan)
    unwrapped[valid] = np.unwrap(wrapped[valid])

    profile = algo.ifft_profile(H)
    profile /= profile.max()
    d_ifft = algo.ifft_estimate(H)
    print(f"E1: phase slope {algo.phase_slope(H):.3f} m, IFFT {d_ifft:.3f} m (prawda {d} m)")

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.3, 5.0))
    ax1.axhspan(-np.pi, np.pi, color="gold", alpha=0.3, label=r"zakres $[-\pi, \pi)$")
    ax1.plot(f, wrapped, ".", label="faza zawinięta")
    ax1.plot(f, unwrapped, "-", label="faza rozwinięta")
    ax1.set_xlabel("częstotliwość [MHz]")
    ax1.set_ylabel("faza $H_k$ [rad]")
    ax1.legend()
    ax1.grid(True)
    panel_label(ax1, "(a)")
    decimal_comma(ax1)

    ax2.plot(DIST, profile, ".-")
    ax2.axvline(d, color="g", linewidth=4, alpha=0.4, label="rzeczywista odległość")
    ax2.axvline(d_ifft, color="r", linestyle="--", label="wynik IFFT")
    ax2.set_xlim(0, 30)
    ax2.set_xlabel("odległość [m]")
    ax2.set_ylabel("znormalizowany profil IFFT")
    ax2.legend()
    ax2.grid(True)
    panel_label(ax2, "(b)")
    decimal_comma(ax2)

    fig.tight_layout()
    save(fig, "e1")


def e2():
    rng = np.random.default_rng(0)
    d_true = np.arange(0.0, 200.0, 0.1)
    ps, ifft = [], []
    for d in d_true:
        H = algo.combine(*ch.generate([(d, 1.0)], rng=rng))
        ps.append(algo.phase_slope(H))
        ifft.append(algo.ifft_estimate(H))

    d_max = algo.C / (4 * algo.DF)
    print(f"E2: c / (4 * DF) = {d_max:.1f} m")
    print("    prawda [m]   PS [m]   IFFT [m]")
    for d in [70.0, 80.0, 140.0, 155.0]:
        i = int(round(d * 10))
        print(f"    {d:10.1f}   {ps[i]:6.1f}   {ifft[i]:8.1f}")

    fig, ax = plt.subplots(figsize=(6.3, 3.5))
    ax.plot(d_true, d_true, "g:", label="rzeczywista odległość")
    ax.plot(d_true, ps, label="metoda nachylenia fazy")
    ax.plot(d_true, ifft, "--", label="IFFT")
    ax.axvline(d_max, color="gray", linestyle="--", label=rf"$c/(4\Delta f)$ = {d_max:.0f} m")
    ax.set_xlabel("rzeczywista odległość [m]")
    ax.set_ylabel("wyznaczona odległość [m]")
    ax.legend()
    ax.grid(True)
    decimal_comma(ax)
    fig.tight_layout()
    save(fig, "e2")


def e3():
    rng = np.random.default_rng(0)
    d_true = np.arange(1.0, 20.0, 0.01)
    ps, ifft_arg, ifft_int = [], [], []
    for d in d_true:
        H = algo.combine(*ch.generate([(d, 1.0)], rng=rng))
        profile = algo.ifft_profile(H)
        ps.append(algo.phase_slope(H))
        ifft_arg.append(DIST[np.argmax(profile)])
        ifft_int.append(algo.ifft_estimate(H))

    err_ps = 100 * (np.array(ps) - d_true)
    err_arg = 100 * (np.array(ifft_arg) - d_true)
    err_int = 100 * (np.array(ifft_int) - d_true)
    print(f"E3: max |błąd| [cm]: PS {np.abs(err_ps).max():.2e},"
          f" IFFT argmax {np.abs(err_arg).max():.2f}, IFFT interpolacja {np.abs(err_int).max():.2f}")

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.3, 5.0), sharex=True)
    ax1.plot(d_true, err_arg, label="IFFT bez interpolacji")
    ax1.plot(d_true, err_int, "--", linewidth=2, label="IFFT z interpolacją")
    ax1.plot(d_true, err_ps, ":", linewidth=2, label="metoda nachylenia fazy")
    ax1.set_ylabel("błąd [cm]")
    ax1.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False)
    ax1.grid(True)
    panel_label(ax1, "(a)")
    decimal_comma(ax1)

    ax2.plot(d_true, err_int, "--", linewidth=2, color="C1", label="IFFT z interpolacją")
    ax2.plot(d_true, err_ps, ":", linewidth=2, color="C2", label="metoda nachylenia fazy")
    ax2.set_xlim(4, 6)
    ax2.set_xlabel("rzeczywista odległość [m]")
    ax2.set_ylabel("błąd [cm]")
    ax2.grid(True)
    panel_label(ax2, "(b)")
    decimal_comma(ax2)

    fig.tight_layout()
    save(fig, "e3")


def rmse(e):
    return np.sqrt(np.nanmean(np.square(e)))


def e4():
    paths = [(4.0, 1.0), (10.0, 0.7)]
    d = paths[0][0]
    P = 3
    Ms = [10, 15, 20, 25, 30, 35, 40]
    rng = np.random.default_rng(0)
    meas = []
    for _ in range(100):
        iq_init, iq_refl, valid = ch.generate(paths, 20, 0.05, rng)
        meas.append((algo.combine(iq_init, iq_refl, valid), valid))

    rmse_music = []
    print("E4: błąd MUSIC w funkcji M")
    print("     M   średni [m]   RMSE [m]   max [m]   NaN")
    for M in Ms:
        e = np.array([algo.music_estimate(H, valid, P, M) for H, valid in meas]) - d
        rmse_music.append(rmse(e))
        print(f"    {M:2d}   {np.nanmean(e):10.3f}   {rmse_music[-1]:8.3f}   {np.nanmax(np.abs(e)):7.3f}   {np.isnan(e).sum():3d}")

    fig, ax = plt.subplots(figsize=(6.3, 3.5))
    ax.plot(Ms, rmse_music, ".-")
    ax.set_xlabel("długość fragmentu $M$")
    ax.set_ylabel("RMSE [m]")
    ax.set_yscale("log")
    ax.grid(True)
    decimal_comma(ax)
    fig.tight_layout()
    save(fig, "e4")


EXPERIMENTS = {1: e1, 2: e2, 3: e3, 4: e4}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        for n in sorted(EXPERIMENTS):
            EXPERIMENTS[n]()
    elif int(sys.argv[1]) in EXPERIMENTS:
        EXPERIMENTS[int(sys.argv[1])]()
    else:
        sys.exit(f"Użycie: python3 experiments.py [nr], dostępne: {sorted(EXPERIMENTS)}")
