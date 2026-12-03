---
title: "Impossible colour"
date: 2026-11-29
cascade: 
    showHero: true
    showDate: True
    showAuthor: false
---

{{< katex >}}

{{< wikipedia "Impossible color" >}}

**Quick note:** I provide a lot of context before I start actually discussing impossible colours. [Click here](#impossible-colours-impossible) to skip the starter and get right to the main dish.

# Some history and motivation

Ever wonder if the colours that you see are the same colours that someone else sees?
People have been puzzling over the relation between the visible portion of the electromagnetic spectrum (more simply put: visible light) and the human perception of colour at least since Aristotle's time and his treatise *On Colours*.

In *On Colours*, Aristotle argues that all colours are a mix of light and dark, thereby laying the foundations of what we now call colour theory.
The field has evolved quite a bit since then, with certified nerds like Newton and Goethe adding their stones to its cairn.
One of the major breakthroughs in this field came in the mid-19th century with **trichromatic theory**, developped most significantly by [Thomas Young](https://en.wikipedia.org/wiki/Thomas_Young_(scientist)) (a British polymath of [double-slit experiment](https://en.wikipedia.org/wiki/Double-slit_experiment) and [Rosetta Stone translation](https://en.wikipedia.org/wiki/Decipherment_of_ancient_Egyptian_scripts) fame), [Hermann Grassmann](https://en.wikipedia.org/wiki/Hermann_Grassmann) (German polymath), [James Clerk Maxwell](https://en.wikipedia.org/wiki/James_Clerk_Maxwell), and [Hermann von Helmholtz](https://en.wikipedia.org/wiki/Hermann_von_Helmholtz) (the latter two badasses need no introduction)[^1]. 
In short, their theory states that the human eye contains three types of photoreceptors (also referred to as *cone cells*), each selectively absorbing different, but overlapping segments of the electromagnetic spectrum (see Fig. 1):

* the S cones which respond best to **short**-wavelength visible light, whose absorbance peaks at \(\lambda_S = 416.9\)nm {{< swatch color="#7200f4" shape="circle" >}};

* the M cones which respond best to **medium**-wavelength visible light, whose absorbance peaks at \(\lambda_M = 529.8\)nm {{< swatch color="#5dff00" shape="circle" >}};

* the L cones which respond best to (slightly) **longer**-wavelength visible light, whose absorbance peaks at \(\lambda_L = 551.9\)nm {{< swatch color="#a9ff00" shape="circle" >}}.

# Some math, and even more history

## Trichromacy: towards a mathematical theory of colour

Our perception of colours is therefore the result of the combined activation of three types of receptors, which implies that any perceivable colour can expressed as vector in a three-dimensional *colour space*.
The coordinates of a vector/colour in this space could then correspond to the response of each cone type.
Take an object which we represent as a spectral distribution \(J(\lambda)\).
We would then represent the colour one would perceive by looking at this object as the vector \((L, M, S)\in\mathcal{C}\subset\mathbb{R}^3\), with \(\mathcal{C}\) denoting the space of all colours and:

$$
\begin{aligned}
L &= \int_0^\infty J(\lambda)\bar{l}(\lambda)\,\text{d}\lambda, \\
M &= \int_0^\infty J(\lambda)\bar{m}(\lambda)\,\text{d}\lambda, \\
S &= \int_0^\infty J(\lambda)\bar{s}(\lambda)\,\text{d}\lambda\,.
\end{aligned}
$$

The functions \(\bar{l}(\lambda), \bar{m}(\lambda), \bar{s}(\lambda)\) are known as *primaries*, and respectively denoting the response functions of L, M, and S cones (plotted on Fig. 1).
This is basically just a set of inner products that project \(J(\lambda)\) onto three axes spanned by basis functions \(\bar{l}, \bar{m}\) and \(\bar{s}\) (see Fig. 2 for an illustration).
Expressing colours as living in a vector space allows us to predict the results of the additive mixing of two coloured light sources, or the subtractive mixing of two pigments.

{{< figure
  src="cone_sensitivities_corneal.png"
  alt="Plot of corneal fundamentals (2 deg vision)"
  caption="**Figure 1:** Spectral sensitivity of the human eye; the primaries \(\bar{l}\), \(\bar{m}\), and \(\bar{s}\) can be interpreted as the respective aggregate response function of all L, M, and S cones in the center[^2] of the cornea. The analytic expressions of the primaries were taken from obtained from a 2023 [paper](https://onlinelibrary.wiley.com/doi/full/10.1002/col.22879) by Stockman and Rider."
  class="ma0 w-1"
>}}

The motivation for the mathematical modeling of colour is the unambiguous characterisation of a perceived colour, independent from the perceiver.
In other words, even if a colour vector \(L,M,S\) might appear differently from person to person, all can agree on its definition, and the changes to this colour upon adding/subtracting other colours will remain consistent across all observers.

{{< figure
  src="spectrum_to_colour.png"
  alt="Schematic "
  caption="**Figure 2:** Mapping a perceived colour \(J(\lambda)\) to a triplet of real numbers \((L,M,S)\). The spectral signature \(J(\lambda)\) corresponds to the amount of light of each wavelength \(\lambda\) entering the observer's eye; the \((L,M,S)\) vector is an objective representation of the colour perceived by the observer that can be then used to communicate this colour to another."
  class="ma0 w-1"
>}}

## Measuring the primaries and the CIE colour-spaces

This all good and nice, but in the mid-19th century the forms of the basis functions were not known, nor could they be measured.
This was a bummer because these functions are what allow for the mapping a perceived colour (complex, subjective, can't be used for math) to a triplet of numbers (simple, objective, can be used for math).

The first major attempt at approximating these primaries came in the 1920s, with colour-matching experiments conducted separately by William David Wright and John Guild.
These experiments consisted in showing (human) participants a monochromatic test light of a given colour next to an adjustable mixture of three primary colours.
The observers would then adjust the mixture of three colours until it matched the test light[^3].
Repeating this experiment for many different colours and observers allowed for an empirical mapping of perceived colours to 3-vectors.

In 1931, the International Commission on Illumination (abridged CIE, after its name in French: *Commission interntionale de l'éclairage*) combined the Wright and Guild's data and  published a series of mathematical models that built upon this theory
The aim was to set an international standard for the description of colours.
These models became widely known as the 1931 CIE colour space,


# Impossible colours {#impossible}




[^1]: To be completely fair, the idea that most colours could be obtained by mixing only three pigments (usually red, blue, and yellow) was already widely understood by painters and craftsmen during Young, Maxwell, and Helmoltz's time. Their work started from this idea and gave it some quantitative heft; they constructed a whole mathematical structure around it, which was both descriptive and predictive.

[^2]: By "center of the cornea", I really a mean the area of the cornea subtended by a 2° angle about the center of the eye.

[^3]: This experiment relies on the fact that two different combinations of wavelengths can be perceived as having the same colour. 