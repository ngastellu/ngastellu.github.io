"""Plot the normalized spectral sensitivities of the three human cone types (S, M, L).

The curves use the Govardovskii et al. (2000) visual-pigment template for A1 pigments,
which gives the absorbance spectrum of a photopigment from its peak wavelength alone.
With --stockman-sharpe, the curves are instead the Stockman & Sharpe (2000) 2-degree cone
fundamentals (linear energy units), downloaded once from the CVRL database and cached next
to this script. These include pre-receptoral filtering by the lens and macular pigment.
With --fourier, the curves are the 8th-order Fourier polynomial fits to the log photopigment
absorbance spectra of Stockman & Rider (2023), section 2.1, with the coefficients of their
Table 1 read from stockman_sharpe_fourier_coefficients.csv.
With --corneal, those fits are turned into 2-degree corneal cone fundamentals (energy units)
following section 2.3, using the macular and lens density fits of Table 2
(stockman_sharpe_density_coefficients.csv).

Each curve is drawn in the colour of monochromatic light at its peak wavelength.

    python cone_sensitivities.py                    # writes cone_sensitivities.png
    python cone_sensitivities.py --stockman-sharpe  # writes cone_sensitivities_stockman_sharpe.png
    python cone_sensitivities.py --fourier          # writes cone_sensitivities_fourier.png
    python cone_sensitivities.py --corneal          # writes cone_sensitivities_corneal.png
"""

import argparse
import urllib.request
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
import numpy as np

# Peak wavelengths (nm), as quoted in the article text.
PEAKS = {"S": 420.0, "M": 530.0, "L": 560.0}

# Default colour of curves
CLRS = ['#0909c6', '#09c609', '#c60909']

# Default colour of peak labels
LBL_CLRS = ['#6b6bdc', '#6bdc6b', '#dc6b6b']

# y-axis limits
YLIM = (-0.07, 1.12)

# Top of the visible-spectrum strip, which spans YLIM[0] to here; the dashed peak markers start here
SPECTRUM_TOP = -0.02

HERE = Path(__file__).parent
SS_URL = "http://www.cvrl.org/database/data/cones/linss2_10e_1.csv"
SS_CACHE = HERE / "linss2_10e_1.csv"
FOURIER_COEFFS = HERE / "stockman_sharpe_fourier_coefficients.csv"
DENSITY_COEFFS = HERE / "stockman_sharpe_density_coefficients.csv"

# CIE 2006 peak photopigment optical densities for a 2-degree field (Stockman & Rider 2023)
PEAK_OPTICAL_DENSITY = {"S": 0.40, "M": 0.50, "L": 0.50}

plt.rcParams.update({
    "text.usetex": True,
    # "font.family": "serif",
    "font.size": 15,
})


def govardovskii(wl, wl_max):
    """Normalized A1 photopigment absorbance (Govardovskii et al., 2000)."""
    # Alpha band
    x = wl_max / wl
    a = 0.8795 + 0.0459 * np.exp(-((wl_max - 300.0) ** 2) / 11940.0)
    alpha = 1.0 / (
        np.exp(69.7 * (a - x))
        + np.exp(28.0 * (0.922 - x))
        + np.exp(-14.9 * (1.104 - x))
        + 0.674
    )
    # Beta band (secondary peak in the UV)
    beta_peak = 189.0 + 0.315 * wl_max
    beta_width = -40.5 + 0.195 * wl_max
    beta = 0.26 * np.exp(-(((wl - beta_peak) / beta_width) ** 2))
    s = alpha + beta
    return s / s.max()


def wavelength_to_rgb(wl, gamma=0.8):
    """Approximate sRGB colour of monochromatic light (Dan Bruton's algorithm)."""
    if 380 <= wl < 440:
        r, g, b = -(wl - 440) / 60, 0.0, 1.0
    elif 440 <= wl < 490:
        r, g, b = 0.0, (wl - 440) / 50, 1.0
    elif 490 <= wl < 510:
        r, g, b = 0.0, 1.0, -(wl - 510) / 20
    elif 510 <= wl < 580:
        r, g, b = (wl - 510) / 70, 1.0, 0.0
    elif 580 <= wl < 645:
        r, g, b = 1.0, -(wl - 645) / 65, 0.0
    elif 645 <= wl <= 780:
        r, g, b = 1.0, 0.0, 0.0
    else:
        r, g, b = 0.0, 0.0, 0.0
    # Intensity falls off near the limits of vision
    if 380 <= wl < 420:
        f = 0.3 + 0.7 * (wl - 380) / 40
    elif 700 < wl <= 780:
        f = 0.3 + 0.7 * (780 - wl) / 80
    else:
        f = 1.0
    return tuple((c * f) ** gamma if c > 0 else 0.0 for c in (r, g, b))


def template_curves():
    wl = np.linspace(380, 720, 1000)
    return wl, {cone: govardovskii(wl, peak) for cone, peak in PEAKS.items()}


def stockman_sharpe_curves():
    """Stockman & Sharpe (2000) 2-degree cone fundamentals, each already peak-normalized."""
    if not SS_CACHE.exists():
        print(f"Downloading {SS_URL}")
        urllib.request.urlretrieve(SS_URL, SS_CACHE)
    # Columns: wavelength, L, M, S. S is left blank above 615 nm, where it is negligible.
    data = np.genfromtxt(SS_CACHE, delimiter=",", filling_values=0.0)
    data = data[data[:, 0] <= 720]
    wl = data[:, 0]
    return wl, {"S": data[:, 3], "M": data[:, 2], "L": data[:, 1]}


def stockman_sharpe_fourier_polynomials(wl):
    """Linear L, M, S photopigment absorbances from the Fourier polynomial fits of
    Stockman & Rider (2023), Eqs. (1) and (2). Valid from 360 to 850 nm."""
    names = np.loadtxt(FOURIER_COEFFS, delimiter=",", skiprows=1, usecols=0, dtype=str)
    table = np.loadtxt(FOURIER_COEFFS, delimiter=",", skiprows=1, usecols=(1, 2, 3))
    theta = np.pi * np.log10(wl / 360.0) / np.log10(850.0 / 360.0)  # Eq. (2)
    curves = {}
    for col, cone in enumerate(("L", "M", "S")):
        c = dict(zip(names, table[:, col]))
        log_absorbance = c["a0"] + c["s"] + sum(  # Eq. (1)
            c[f"a{k}"] * np.cos(k * theta) + c[f"b{k}"] * np.sin(k * theta)
            for k in range(1, 9)
        )
        curves[cone] = 10.0 ** log_absorbance
    return {cone: curves[cone] for cone in ("S", "M", "L")}


def fourier_curves():
    wl = np.linspace(380, 720, 3401)  # 0.1 nm steps, so the peaks resolve to 0.1 nm
    return wl, stockman_sharpe_fourier_polynomials(wl)


def corneal_cone_fundamentals(wl):
    """Corneal 2-degree L, M, S cone fundamentals in energy units, built from the Fourier
    polynomial fits of Stockman & Rider (2023), section 2.3. Valid from 360 to 850 nm."""
    names = np.loadtxt(DENSITY_COEFFS, delimiter=",", skiprows=1, usecols=0, dtype=str)
    table = np.genfromtxt(DENSITY_COEFFS, delimiter=",", skip_header=1, usecols=(1, 2))

    def density(col, n, lo, hi):
        """Eq. (3) on a linear wavelength scale (Eqs. 4, 5); zero outside [lo, hi]."""
        c = dict(zip(names, table[:, col]))
        theta = np.pi * (wl - lo) / (hi - lo)
        d = c["d"] * (c["a0"] + sum(
            c[f"a{k}"] * np.cos(k * theta) + c[f"b{k}"] * np.sin(k * theta)
            for k in range(1, n + 1)
        ))
        return np.where((wl >= lo) & (wl <= hi), d, 0.0)

    macular = density(0, 11, 375.0, 550.0)
    lens = density(1, 9, 360.0, 660.0)
    absorbance = stockman_sharpe_fourier_polynomials(wl)

    curves = {}
    for cone, a in absorbance.items():
        unfiltered = 1.0 - 10.0 ** (-PEAK_OPTICAL_DENSITY[cone] * a)  # Eq. (6)
        quantal = unfiltered / 10.0 ** (lens + macular)                # Eq. (7), k = 1
        energy = wl * quantal                                          # Eq. (8)
        curves[cone] = energy / energy.max()
    return curves


def corneal_curves():
    wl = np.linspace(380, 720, 3401)
    return wl, corneal_cone_fundamentals(wl)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--stockman-sharpe", action="store_true",
                        help="plot the Stockman & Sharpe (2000) cone fundamentals "
                             "instead of the photopigment template")
    source.add_argument("--fourier", action="store_true",
                        help="plot the Stockman & Rider (2023) Fourier polynomial fits "
                             "to the photopigment absorbance spectra")
    source.add_argument("--corneal", action="store_true",
                        help="plot the 2-degree corneal cone fundamentals built from the "
                             "Stockman & Rider (2023) Fourier polynomial fits")
    parser.add_argument("--thick-curves-lambda-max", action="store_true",
                        help="the plotted curves take on the colour of their peak, and are thickened for greater visibility")
    args = parser.parse_args()

    if args.stockman_sharpe:
        wl, curves = stockman_sharpe_curves()
        out = HERE / "cone_sensitivities_stockman_sharpe.png"
    elif args.fourier:
        wl, curves = fourier_curves()
        out = HERE / "cone_sensitivities_fourier.png"
    elif args.corneal:
        wl, curves = corneal_curves()
        out = HERE / "cone_sensitivities_corneal.png"
    else:
        wl, curves = template_curves()
        out = HERE / "cone_sensitivities.png"

    fig, ax = plt.subplots(figsize=(8, 4.8))

    # Thin dark outline so bright yellow-green curves stay legible on a white background
    if args.thick_curves_lambda_max:
        outline = [pe.Stroke(linewidth=4, foreground="0.25"), pe.Normal()]

    for k, (cone, curve) in enumerate(curves.items()):
        print(f'\nCone = {cone}')
        peak = wl[np.argmax(curve)]
        if args.corneal:
            label = rf"$\bar{{{cone.lower()}}}(\lambda)$"
        else:
            label = rf"${cone}$ cones, $\lambda_{{\max}} = {peak:.0f}\,\mathrm{{nm}}$"
        if args.thick_curves_lambda_max:
            colour = wavelength_to_rgb(peak)
            label_colour = 'gray'
            ax.plot(wl, curve, color=colour, lw=2.5,
                    path_effects=outline, label=label)
        else:
            colour = CLRS[k]
            label_colour = LBL_CLRS[k]
            ax.plot(wl, curve, color=colour, lw=2, label=label)
        ax.vlines(peak, SPECTRUM_TOP, np.max(curve), colors=label_colour, linestyles='--', lw=0.8)
        # Direct label just above each peak
        # ax.annotate(rf"${cone}$", xy=(peak, 1.0), xytext=(0, 6),
        #             textcoords="offset points", ha="center", va="bottom")
        ax.annotate(rf"$\lambda_{{{cone}}}$", xy=(peak, 1.0), xytext=(-6, 6),
                    textcoords="offset points", ha="center", va="bottom", color=label_colour)


    # Visible-spectrum strip along the bottom of the axes
    spectrum = np.array([[wavelength_to_rgb(w) for w in wl]])
    ax.imshow(spectrum, extent=(wl[0], wl[-1], YLIM[0], SPECTRUM_TOP), aspect="auto")

    ax.set_xlim(wl[0], wl[-1])
    ax.set_ylim(*YLIM)
    ax.set_xlabel(r"Wavelength $\lambda$ [nm]")
    ax.set_ylabel(r"Normalized sensitivity")
    ax.set_yticks(np.arange(0, 1.01, 0.2))
    # ax.grid(alpha=0.25, lw=0.6)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.legend(frameon=False, loc="upper right", fontsize=15)

    fig.tight_layout()
    fig.savefig(out, dpi=300, facecolor="white")
    plt.show()
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
