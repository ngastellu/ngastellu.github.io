---
title: "Percolation charge transport in amorphous graphene"
date: 2025-11-01
cascade: 
    showDate: true
    showAuthor: false
    showHero: true
---

{{< katex >}}

# Motivation

Graphene is a single-atom-thick sheet of carbon atoms arranged in a crystalline (i.e. periodic) honeycomb lattice.
It is the material with one of the lowest electrical resistances known to us.
This situation changes radically once we introduce disorder into the bonding network of the graphene sheet; the periodicity of the lattice gets destroyed,  crystalline graphene becomes amorphous, and one of the best conductors becomes electrically insulating.

{{< figure
  src="graphene0.svg"
  alt="Crystalline graphene illustration"
  caption="Honeycomb lattice structure of graphene, with its two sublattices coloured in red and blue."
  class="ma0 w-100"
>}}

However, amorphousness lies on a spectrum, and thus, one can design different amorphous graphenes, each with their own degree of disorder ([click here](#dod_img) to jump to an illustration).
It was [recently reported](https://www.nature.com/articles/s41586-022-05617-w) that one could reliably tune this degree of disorder in amorphous graphene by controlling the temperature of the substrate on which it is grown[^1]: hotter substrate temperatures (\(\sim\)600 K) lead to more disordered carbon sheets, while samples grown at lower temperature (\(\sim\)300 K) where more crystalline.

Now, for the really cool part: the same team that unveiled this disorder-tuning protocol found that increasing the growth temperature by 25°C lead to a **billionfold** jump in the electrical resistance of the amorphous graphene sheets.
Such a momentous change in resistance for such a small difference in growth conditions is almost unheard of, and it is exclusively due to a reorganisation of the carbon bonding network.

{{< big_text_nico >}}

How could subtle changes in the atomic configuration of the carbon atoms in the sheet lead to such drastic changes in its ability to transport electric charge?

{{< /big_text_nico >}}

This is the central question I aimed to answer with this project: which formed the third research problem of my PhD.
To tackle it, my colleagues and I had to develop and harmonise the following tools:

1. an amorphous graphene structure generator whose output could be tuned to match the degree of disorder and mesoscopic size physical samples;

2. a method to quantify the disorder in our generated structures to better reason about its impact on their electrical resistance;

3. an electronic structure that could handle the \(\sim\)65,000-atom structures created by the generator above;

4. a method to simulate charge hopping in amorphous graphene, and estimate the resistance of graphenes with different degrees of disorder.

For the rest of this article, I'll give a brief description of each of the methods we developed, and explain what they allowed us to learn about the relation beween structural disorder and charge transport.

# Generating realistic structures of amorphous graphene

Before we can begin to simulate charge transport in amorphous graphene, we have to simulate amorphous graphene itself.
This is very tricky to do reliably because, unlike crystalline graphene which only has a single structure (the honeycomb lattice showed in the image above), there are plenty of completely different, yet (almost) equally possible structures of amorphous graphene.
Furthermore, not any random 2D arrangement of carbon atoms will correspond to a physical sample; the chemistry of carbon dictates that it wants to 3 or 4 bonds with its neighbours, and the shape of its atomic orbitals will impose a specific geometry to the way the atoms are postioned relative to their neighbours.

Methods to sample the configuration space of amorphous materials have existed for decades.
However they tend to be quite expensive even for modestly sized samples containing a few hundred atoms.
Such methods can't be used to tackle our problem, since we are interested in studying charge transport in mesoscale samples spanning several tens of nanometers.
We therefore had to develop our own method of generating large, physically realistic amorphous graphene structures.

This work was first started by Dr. Michael Kilgour, he developed [PixelCNN](https://pubs.acs.org/doi/pdf/10.1021/acs.jpclett.0c02535), the first version of the methods we used to tackle the problem discussed here.
The idea is simple: to be amorphous is to be devoid of long-range order.
Therefore, the position of an atom in an amorphous graphene sample will mostly inform those of its immediate neighbours (and perhaps their immediate neighbours).
This fact can be exploited to generate very large structures of amoprhous graphene 'atom-by-atom'[^2], where the position of each atom depends only on a small context window of atoms that have just already been generated.
In practice, this is done by a convolutional neural network (CNN), whose architecture is designed to pick up on short-range structural correlations.
Designing this CNN's training set was my first project during my PhD (read more about it [here](/projects/kMC_MAC/index.md)).

PixelCNN is a great way to efficiently sample a distribution of structures of an amorphous material.
However amorphous graphenes with different degrees of disorder display different bond length and angle statistics, and therefore embody different structural distributions.
We therefore need a way to control which of these distributions we sample with PixelCNN, thus effectively tuning the degree of disorder of the structures it generates.
One way to do this could be to train multiple PixelCNNs, one for each degree of disorder we are interested in studying.
This would require creating a new dataset to train each model for each degree of disorder.
This is possible, but tedious.

Instead, my colleague Ata Madanchi experimented with training a single model on a wide array of structures exhibiting many different degrees of disorder, and varying the model's hyperparameters during generation to sample from different distributions.
More specifically, he found that changing the model's softmax temperature parameter \(\tilde{T}\) (after training) leads the model to generate structures with different degrees of disorder; lower values of \(\tilde{T}\) yield more crystalline structures, and higher values of \(\tilde{T}\) yield more disordered structures (see image below).
<!-- Looking at the structural characteristics (ring statistics, bond angle/length distributions, etc.) of ensembles of structures generated by our model with different values of \(\tilde{T}\), we found that lower values of \(\tilde{T}\) yields more ordered structures, and vice-versa. -->

{{< figure
  src="tuning_disorder.png"
  alt="Amorphous graphene structures generated with different softmax temperatures."
  caption="Amorphous graphene structures generated with different softmax temperatures, with colour-labeled carbon rings to highlight their different degrees of disorder. More ordered structures will contain broader bright green crystalline regions, corresponding to clusters of undistorted hexagons."
  class="ma0 w-100"
>}}

# Quantifying the disorder in amorphous graphene

One of the easiest ways to quantify the of disorder in an amorphous graphene structure is to examine its bond length and bond angle distributions; the broader the distributions, the greater the disorder.
Ring statistics also give immediate insight on the amorphousness of a carbon sheet: the more non-hexagonal rings it contains, the greater its degree of disorder.

Moving to slightly more sophisticated ways of measuring disorder, one can look at the [pair correlation function](https://en.wikipedia.org/wiki/Radial_distribution_function) of a structure -- usually denoted \(g(r)\) -- which basically corresponds to the probability of finding a pair of carbon atoms at a distance \(r\) away from each other.
In all materials, \(g(r)\rightarrow 1\) as \(r\rightarrow\infty\), and \(g(r)\) almost always converges by oscillating about 1; sometimes above, sometimes under.
The more structure (i.e. "large wiggles around \(y=1\)") can be seen in the graph of \(g(r)\), the more the material it describes is ordered[^3], whereas disordered systems will exhibit more uniform \(g(r)\) curves, signifying a much more diverse set of local atomic environments.
To distill the information carried by the "wiggliness" of \(g(r)\) into a single number that can then be used to unambiguously compare different amorphous graphenes, we compute the following order parameter:

$$
A(r_1, r_2) = \int_{r_1}^{r_2} \left|g(r) - 1\right|\,\text{d}r,
$$

which simply measures the area between the curve of \(g(r)\) and the \(y=1\) line around which it oscillates, over the range \([r_1;\,r_2]\).
In practice, we set \(r_1 = 4\,\text{\AA}\) and \(r_2 = 12\,\text{\AA}\) to focus on **medium-range order**, and we normalise \(A\) by its corresponding value for crystalline graphene, \(A_{\text{graphene}}\).
The resulting order parameter \(\eta_{\text{MRO}} = A/A_{\text{graphene}}\) can then be used to directly compare two structures (or ensembles of structures).

{{< github repo="ngastellu/percolate_mac" showThumbnail=false >}}

[^1]: The amorphous graphene sheets are usually grown using a process known as [chemical vapour deposition](https://en.wikipedia.org/wiki/Chemical_vapor_deposition).

[^2]: In reality, PixelCNN is not generating structures *per se*, but images of structures. The generation process is therefore not exactly atom-by-atom, but rather 'pixel-by-pixel', where each pixel can take either encode a carbon atom, or empty space.

[^3]: In the crystalline limit of total order \(g(r)\) is simply a sum of weighted \(\delta\)-functions.