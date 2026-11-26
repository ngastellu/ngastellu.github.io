---
title: "QCNico: useful stuff for my PhD"
date: 2025-12-06
cascade: 
    showDate: True
    showAuthor: false
---

{{< katex >}}

{{< github repo="ngastellu/qcnico" showThumbnail=false >}}

A year into a grad school, I realised most of my day-to-day coding tasks were very repetitive: parsing the output of quantum chemical calculations, analyzing molecular dynamics trajectories, creating and manipulating graph representations of amorphous structures, etc.

There are few things I dislike doing more than copying and pasting code, so I started grouping these repetitive tasks into modules, and all of these modules into a module which I named `qcnico` ('qc' is short for **q**uantum **c**hemistry, and I named the package after myself so that the millions of fellow scientists who rely on it every day know who to thank).

As I progressed, I kept adding functions and modules whenever I found myself repeating similar tasks.
In its current form, the package contains the following main modules:

- `qchemMAC`: calculates useful quantities from the output of quantum chemical calculations (Green's functions, orbital delocalisation metrics, basis set transformation etc.).

- `graph_tools`: creates graph representations (i.e. adjacency matrix) of amorphous graphene structures, and analyses them (e.g. count \(n\)-cycles, identify connected components, etc.). This is the module I had the **most fun** developing, and the one I'm the most proud of.

- `md_utils`: parses the output of molecular dynamics simulations. Includes some fancy-ish memory-efficient functionality like streaming and subsampling long trajectories (avoids loading an entire long trajectory inti memory).

- `qcffpi_io`: prepares input files for quantum chemistry calculations (using homegrown Fortran code), parses the outputs (i.e. orbital energies, AO \(\leftrightarrow\) MO transformation matrices, etc.).

- `plt_utils`: plethora of general plotting and formating functions to make plots and collections of plots the way I like.

- `qcplots`: more specific plotting functions for quantum chemistry (amorphous graphene structures, energy eigenstates in real space, ring diagrams, etc.).

The package also contains a few other modules (some are purely auxiliary, others are stand-alone).
The code for `qcnico` can be found on [GitHub](https://github.com/ngastellu/qcnico).
If you run a lot of MD and/or QC calculations, feel free to check it out! Odds are, you'll find some useful functions in there.
Don't hesitate to [reach out](mailto:nicolas.gastellu@gmail.com) if you have any questions.