"""Find the colour of a light spectrum made of a sum of Gaussians.

The spectrum J(lambda) is weighted by each of the 2-degree corneal cone fundamentals
l(lambda), m(lambda), s(lambda) of cone_sensitivities.py (Stockman & Rider 2023), giving the
cone excitations
    L = int J l dlambda,   M = int J m dlambda,   S = int J s dlambda.
The figure shows the spectrum on the left and, on the right, a stack of three panels with
the overlap of the spectrum with each fundamental. The hatched area is the integrand
J(lambda) x fundamental(lambda), so its area is the cone excitation.

LMS is converted to CIE 2006 2-degree XYZ (CIE 170-2:2015 matrix), then to sRGB. The
result is scaled so its brightest channel is 1, so only the hue and saturation of the
light are kept, not its intensity. Spectra outside the sRGB gamut (e.g. monochromatic
light) are clipped to the gamut boundary, and a warning is printed.

Each Gaussian is given as  --gaussian CENTER_NM SIGMA_NM AMPLITUDE  (repeat the flag):

    python spectrum_to_colour.py
    python spectrum_to_colour.py -g 450 20 1 -g 600 15 0.6
"""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.offsetbox import AnnotationBbox, HPacker, TextArea, VPacker
from matplotlib.patches import ConnectionPatch, Rectangle

from cone_sensitivities import CLRS, LBL_CLRS, SPECTRUM_TOP, YLIM, corneal_cone_fundamentals, \
    wavelength_to_rgb

HERE = Path(__file__).parent

# Spectrum drawn if no --gaussian is given, loosely following the sketch
DEFAULT_GAUSSIANS = [(450, 25, 1.0), (545, 8, 0.45), (580, 8, 0.75), (630, 10, 0.3)]

# LMS (Stockman & Sharpe 2-degree, energy units, peak 1) -> CIE 2006 2-degree XYZ
LMS_TO_XYZ = np.array([
    [1.94735469, -1.41445123, 0.36476327],
    [0.68990272, 0.34832189, 0.0],
    [0.0, 0.0, 1.93485343],
])

# XYZ -> linear sRGB (D65). Strictly defined for CIE 1931 XYZ; close enough for CIE 2006.
XYZ_TO_SRGB = np.array([
    [3.2404542, -1.5371385, -0.4985314],
    [-0.9692660, 1.8760108, 0.0415560],
    [0.0556434, -0.2040259, 1.0572252],
])

GREY = "0.35"


def sum_of_gaussians(wl, gaussians):
    return sum(a * np.exp(-0.5 * ((wl - mu) / sigma) ** 2) for mu, sigma, a in gaussians)


def srgb_gamma(c):
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)


def lms_to_hex(lms):
    """Hex code of the LMS excitations at full brightness, and whether it was in gamut."""
    rgb = XYZ_TO_SRGB @ LMS_TO_XYZ @ lms
    in_gamut = np.all(rgb >= 0)
    rgb = np.clip(rgb, 0, None)
    rgb = srgb_gamma(rgb / rgb.max())
    return "#" + "".join(f"{round(255 * c):02x}" for c in rgb), in_gamut


def draw_spectrum_strip(ax, wl):
    strip = np.array([[wavelength_to_rgb(w) for w in wl]])
    ax.imshow(strip, extent=(wl[0], wl[-1], YLIM[0], SPECTRUM_TOP), aspect="auto")


def style(ax, wl, ylabel=None, ymin=None):
    ax.set_xlim(wl[0], wl[-1])
    if ymin is None:
        ax.set_ylim(*YLIM)
    else:
        ax.set_ylim(ymin, YLIM[1])
    ax.set_yticks([0, 0.5, 1])
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    if ylabel:
        ax.set_ylabel(ylabel)


def make_room_for_legend(ax, legend, data_top, gap=0.04):
    """Raise the top of the y-axis so the legend, anchored to the upper right corner of
    the axes, sits entirely above data_top (the highest point of the plotted curves)."""
    renderer = ax.figure.canvas.get_renderer()
    legend_bottom = ax.transAxes.inverted().transform(
        legend.get_window_extent(renderer).p0)[1]  # in axes fraction, independent of ylim
    ymin = ax.get_ylim()[0]
    ymax = ymin + (data_top + gap - ymin) / legend_bottom
    ax.set_ylim(ymin, max(ymax, ax.get_ylim()[1]))


def lms_box(excitations, fontsize=15, label_fontsize=13):
    """'(L, M, S)' as an offset box: black brackets and commas, each number in the colour of
    its fundamental, with the cone letter centred underneath in its label colour."""
    # \vphantom gives every top-row token the height and depth of the brackets, and every
    # bottom-row token the height of the letters, so the rows line up across columns
    top = r"$\vphantom{{(),}}{}$"
    bottom = r"$\vphantom{{LMS}}{}$"
    colours = {"S": (CLRS[0], LBL_CLRS[0]), "M": (CLRS[1], LBL_CLRS[1]),
               "L": (CLRS[2], LBL_CLRS[2])}

    def column(token, label="", colour="black", label_colour="black"):
        return VPacker(children=[
            TextArea(top.format(token), textprops=dict(color=colour, fontsize=fontsize)),
            TextArea(bottom.format(label),
                     textprops=dict(color=label_colour, fontsize=label_fontsize)),
        ], align="center", pad=0, sep=1)

    def tight(children):
        return HPacker(children=children, align="top", pad=0, sep=0)

    # Each comma hugs the number before it; the space comes after it, from the outer sep
    numbers = [column(f"{excitations[c]:.2f}", c, *colours[c]) for c in ("L", "M", "S")]
    groups = [tight([n, column(",")]) for n in numbers[:2]] + [numbers[2]]
    return tight([column("("), HPacker(children=groups, align="top", pad=0, sep=5),
                  column(")")])


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("-g", "--gaussian", nargs=3, type=float, action="append",
                        metavar=("CENTER", "SIGMA", "AMPLITUDE"),
                        help="add a Gaussian with this centre and width (nm) and amplitude")
    parser.add_argument("-o", "--output", default=HERE / "spectrum_to_colour.png", type=Path,
                        help="where to save the figure")
    args = parser.parse_args()
    gaussians = args.gaussian or DEFAULT_GAUSSIANS

    wl = np.linspace(380, 720, 3401)
    fundamentals = corneal_cone_fundamentals(wl)  # S, M, L, each peak-normalized
    spectrum = sum_of_gaussians(wl, gaussians)
    spectrum = spectrum / spectrum.max()

    excitations = {cone: np.trapz(spectrum * f, wl) for cone, f in fundamentals.items()}
    lms = np.array([excitations[c] for c in ("L", "M", "S")])
    hex_code, in_gamut = lms_to_hex(lms)

    fig = plt.figure(figsize=(11, 8))
    grid = fig.add_gridspec(3, 2, width_ratios=(1, 1), wspace=0.45, hspace=0.35)
    ax_in = fig.add_subplot(grid[1, 0])
    ax_out = [fig.add_subplot(grid[i, 1]) for i in range(3)]

    # Input spectrum
    ax_in.plot(wl, spectrum, color=hex_code, lw=2)
    draw_spectrum_strip(ax_in, wl)
    style(ax_in, wl, ylabel=r"$J(\lambda)$")
    ax_in.set_xlabel(r"Wavelength $\lambda$ [nm]")

    # Swatch of the resulting colour, under the input spectrum
    ax_sw = fig.add_subplot(grid[2, 0])
    ax_sw.add_patch(Rectangle((0.0, 0.15), 0.4, 0.6, color=hex_code, ec="0.25", lw=0.8))
    ax_sw.text(0.2, 0.02, rf"\texttt{{\{hex_code}}}", ha="center", va="bottom")
    ax_sw.set_axis_off()

    # Arrow from the swatch to a box with the (L, M, S) excitations
    # (the box is anchored by its left edge, so the arrow knows where to end)
    box_left = 0.58
    ax_sw.add_artist(AnnotationBbox(
        lms_box(excitations), xy=(box_left, 0.45), xycoords="axes fraction",
        box_alignment=(0, 0.5), pad=0.4,
        bboxprops=dict(boxstyle="round,pad=0.4", fc="white", ec="none", lw=0.8)))
    ax_sw.add_artist(ConnectionPatch(
        xyA=(0.42, 0.45), xyB=(box_left - 0.02, 0.45), coordsA=ax_sw.transAxes,
        arrowstyle="-|>", mutation_scale=14, color="0.3", lw=1))

    # One panel per cone, S on top as in the sketch
    for k, (ax, (cone, fund)) in enumerate(zip(ax_out, fundamentals.items())):
        overlap = spectrum * fund
        ax.plot(wl, spectrum, color=hex_code, lw=1.5, label=rf"$J(\lambda)$", alpha=0.5)
        ax.plot(wl, fund, color=CLRS[k], lw=2, label=rf"$\bar{{{cone.lower()}}}(\lambda)$")
        ax.fill_between(wl, 0, overlap, facecolor=LBL_CLRS[k], edgecolor="none", lw=0, label=rf"${cone} = {excitations[cone]:.2f}$", alpha=0.6)
        ax.plot(wl, overlap, color=LBL_CLRS[k], lw=1.5)
        # draw_spectrum_strip(ax, wl)
        style(ax, wl, ymin=0)
        # ax.text(0.98, 0.95, rf"$\bar{{{cone.lower()}}}(\lambda)$", transform=ax.transAxes,
        #         ha="right", va="top", color=CLRS[k])
        # ax.text(0.98, 0.70, rf"${cone} = {excitations[cone]:.1f}$", transform=ax.transAxes,
        #         ha="right", va="top", fontsize=12, color=GREY)
        if k == 2:
            ax.set_xlabel(r"Wavelength $\lambda$ [nm]")
        else:
            ax.set_xticklabels([])

        # One-row legend in the upper right corner, with the y-axis raised so it clears the curves
        legend = ax.legend(loc="upper right", ncol=3, fontsize=13, frameon=False,
                           handlelength=1.2, columnspacing=1.0, borderaxespad=0.2)
        make_room_for_legend(ax, legend, max(spectrum.max(), fund.max()))
        # Arrow from the input spectrum to this panel
        fig.add_artist(ConnectionPatch(
            xyA=(1.04, 0.5), coordsA=ax_in.transAxes,
            xyB=(-0.17, 0.5), coordsB=ax.transAxes,  # stop short of the tick labels
            arrowstyle="-|>", mutation_scale=14, color="0.3", lw=1))

    fig.savefig(args.output, dpi=300, facecolor="white", bbox_inches="tight")

    print("Cone excitations: " + ", ".join(f"{c} = {excitations[c]:.2f}" for c in "LMS"))
    if not in_gamut:
        print("Warning: this colour is outside the sRGB gamut and was clipped to its boundary.")
    print(f"Colour: {hex_code}")
    print(f"Saved {args.output}")
    plt.show()


if __name__ == "__main__":
    main()
