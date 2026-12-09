import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from minsearch import METHODS, dichotomy, golden, fibonacci, fib_numbers, TAU

os.makedirs("figs", exist_ok=True)

A_, B_ = -2.0, 2.0
C, R = 0.37, 0.4
methods = ["grid", "dichotomy", "golden", "fibonacci"]
mk = dict(grid="o", dichotomy="s", golden="^", fibonacci="v")


def f3(x):
    return (x - C) ** 2


def f6(x):
    return max(abs(x - C) - R, 0) ** 2


def dist_center(x):
    return abs(x - C)


def dist_f6(x):
    return max(abs(x - C) - R, 0)


def g(x):
    return min((x - 1.2) ** 2, (x + 0.8) ** 2 + 0.15)


def run(method, f, a=A_, b=B_, eps=None, budget=None):
    return METHODS[method](f, a, b, eps=eps, budget=budget)


def plot_task3():
    eps3 = 1e-6
    cases = []
    for dl in (1e-3, 1e-6):
        r = dichotomy(f3, A_, B_, budget=3 + 2 * 25, delta=dl)
        cases.append((f"дихотомия δ={dl:g}", r, "o"))
    cases.append(("золотое сечение", golden(f3, A_, B_, budget=4 + 25), "s"))
    cases.append((f"Фибоначчи (eps={eps3:g})", fibonacci(f3, A_, B_, eps=eps3), "^"))

    fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
    for lab, r, m in cases:
        L = np.array([b - a for a, b in r["history"]])
        ax[0].semilogy(range(len(L)), L, marker=m, ms=4, label=lab)
        ax[1].plot(range(len(L) - 1), L[1:] / L[:-1], marker=m, ms=4, label=lab)
    ax[0].set_title("Длина интервала неопределенности")
    ax[1].set_title("Коэффициент сокращения")
    ax[0].set_ylabel("L_k")
    ax[1].set_ylabel("r_k = L_{k+1}/L_k")
    for a in ax:
        a.set_xlabel("k")
        a.grid(alpha=.3)
        a.legend(fontsize=7)
    plt.tight_layout()
    plt.savefig("figs/task3_Lk_rk.png", dpi=150)
    plt.close()


def plot_task4_eps():
    epss = np.logspace(-1, -6, 26)
    nfs = {m: [] for m in methods}
    for e in epss:
        for m in methods:
            r = run(m, f3, eps=e)
            nfs[m].append(r["nf"] if r["x"] is not None else math.ceil(4 / e) + 1)

    plt.figure(figsize=(7, 4.5))
    for m in methods:
        plt.loglog(epss, nfs[m], marker=mk[m], ms=3, label=m)
    plt.axhline(1e5, color="r", ls=":")
    plt.xlabel("eps_x")
    plt.ylabel("N_f")
    plt.title("Число обращений от требуемой точности (f3)")
    plt.legend(fontsize=7)
    plt.grid(alpha=.3, which="both")
    plt.tight_layout()
    plt.savefig("figs/task4_Nf_vs_eps.png", dpi=150)
    plt.close()


def plot_task4_budget():
    budgets = list(range(6, 61))
    cfg = {"f3": (f3, dist_center), "f6": (f6, dist_f6)}
    fig, ax = plt.subplots(2, 3, figsize=(15, 8))
    for row, nm in enumerate(("f3", "f6")):
        f, dist = cfg[nm]
        for m in methods:
            L, Ex, Ef = [], [], []
            for N in budgets:
                r = run(m, f, budget=N)
                L.append(r["length"])
                Ex.append(max(dist(r["x"]), 1e-17))
                Ef.append(max(f(r["x"]), 1e-34))
            ax[row, 0].semilogy(budgets, L, marker=mk[m], ms=3, label=m)
            ax[row, 1].semilogy(budgets, Ex, marker=mk[m], ms=3, label=m)
            ax[row, 2].semilogy(budgets, Ef, marker=mk[m], ms=3, label=m)
        titles = ("итоговая длина", "Ex", "Ef")
        for j, t in enumerate(titles):
            ax[row, j].set_title(f"{nm}: {t}")
            ax[row, j].set_xlabel("N")
            ax[row, j].grid(alpha=.3, which="both")
        ax[row, 0].legend(fontsize=7)
    plt.tight_layout()
    plt.savefig("figs/task4_budget.png", dpi=150)
    plt.close()


def plot_task5():
    fig, ax = plt.subplots(1, 2, figsize=(12, 4))
    for j, (lo, hi) in enumerate(((-2.0, 2.0), (0.5, 2.0))):
        t = np.linspace(lo, hi, 1500)
        ax[j].plot(t, [g(p) for p in t], "k", lw=1)
        ax[j].set_title(f"g на [{lo}, {hi}]")
        ax[j].set_xlabel("x")
        ax[j].set_ylabel("g(x)")
        ax[j].grid(alpha=.3)
    plt.tight_layout()
    plt.savefig("figs/task5_g.png", dpi=150)
    plt.close()


if __name__ == "__main__":
    plot_task3()
    plot_task4_eps()
    plot_task4_budget()
    plot_task5()
