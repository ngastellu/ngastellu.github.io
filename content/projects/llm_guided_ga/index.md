---
title: "Does GPT-3.5 understand chemical structures?"
date: 2023-07-10
cascade: 
    showDate: True
    showAuthor: false
---


{{< katex >}}


In the month April of the year 2022, my friend and colleague Ben Weiser founded a journal club to read and discuss papers focusing on AI and chemistry: the McGill ChemAI club.
Most of the people in attendance were grad students, postdocs, and sometimes PIs from [Lena Simine's group](https://www.siminegroup.ca/) (which I was a part of), and [Nicolas Moitessier's group](http://moitessier-group.mcgill.ca/) both at McGill's Department of Chemistry.
It was a great initiative and a fun way to learn about recent developments in this rapidly evolving field.
Fast forward to exactly a year later, and McGill ChemAI signed up for a hackathon on LLMs and chemistry.

With our project, we wanted to test the ability of LLMs (in our case, OpenAI's GPT-3.5 "out of the box") of parsing chemical structures (represented as SMILES strings) and of understanding their different structural motifs (e.g., phenyl groups, halogens, etc.).
The rest of this article gives a rough description of what we tried.

# The idea

Chemists are always looking for new moleclules to do cool new stuff that we couldn't do before, or cool old stuff (but better).
Simulation is a useful tool for this endeavour, because it saves chemists --  or bots in self-driving labs, one day perhaps -- the hassle of synthesizing the new candidate molecules, and running experiments to check if they do the cool stuff we're interested in (e.g., catalyze a reaction, cure cancer, etc.).
While simulation removes the difficulty of making the molecules, one still needs to come up with clever guesses for new molecules to test out.

One approach to finding candidate molecules is to use a **genetic algorithm** (GA).
A GA evolves a population (here, of molecules) by repeatedly *fragmenting* them, *recombining* fragments from two parents into children, and *selecting* the children that score best on some target property.
How well this works depends a lot on the choice genetic operations: if you mutate a molecule randomly one atom at a time, it can take many generations before you get a viable new candidate (let alone a valid molecule).

Our hypothesis was that an LLM might do this better.
Having seen a lot of chemistry during training, it might recombine two parent molecules in ways that keep their recognisable motifs and give chemically sensible children, rather than the mangled structures you get from cutting and splicing strings at random.

To test how well GPT-3.5 "understands" chemical structures and the realtions between them, we built a GA code whose objective was to re-discover vitamin C (pictured below); each generation of molecules produced by the LLM would be assigned based on its structural similarity to vitamin C.
If the model can properly parse the molecular structures it generates, and understands which subsets of atoms form chemically meaningful functional groups, the similarity scores should improve from generation to generation.

{{< figure
  src="L-Ascorbic_acid.png"
  alt="Molecular structure of vitamin C (L-isomer)"
  caption="Molecular structure of vitamin C (L-isomer)"
  class="ma0 w-1"
>}}

# The code

## The process

All molecules were passed to the model as SMILES strings, with GPT-3.5-Turbo (no fine-tuning) as the LLM.
We tested three things, roughly one per step of a GA:

1. **Fragmentation.** We asked the model to break a molecule up at its rotatable bonds, "like a medicinal chemist would", and return the fragments as a Python list.
   Each fragment was checked with RDKit, and the query was retried if any of them wasn't a valid SMILES string.
   Without any fine-tuning, GPT-3.5 managed this correctly about 70% of the time, which tells us it has some grasp of how SMILES strings map onto actual structures.
2. **Reproduction.** Given two parent molecules, the model fragments both and mixes the pieces into five 'kids'.
   We compared these against a baseline that recombines the parent SMILES strings at random.
   Two independent organic chemists judged the LLM's offspring chemically reasonable in 32 out of 32 cases, versus only 21 out of 32 for the random operation.
3. **Optimisation.** Finally, we handed the LLM a list of 30 parent molecules together with their scores (Tanimoto similarity to vitamin C) and asked it to propose new molecules it believed would score higher, then fed the new scores back in and repeated.
   The model's suggestions looked like sensible chemical modifications on visual inspection, but we only ran this for a few generations and didn't compare it systematically against a conventional GA.

{{< figure
  src="llm_ga_recombination.svg"
  alt="Two parent molecules are fragmented into benzyl, pentyl and carboxyl groups, which are recombined into three child molecules"
  caption="Schematic of the GA operations: fragmentation and recombination"
>}}

The notebook also contains a conventional GA built on [Group SELFIES](https://github.com/aspuru-guzik-group/group-selfies) (a robust string representation for molecules), which served as the point of comparison.

## Scoring structural similarity

To quantify the similarity of the molecules produced by GPT-3.5 to vitamin C, we start by converting their SMILES strings representations to ECFP5 fingerprints, which are basically 2048-dimensional bit vectors \(\bm{x}\in\{0,1\}^{2048}\).
We do the same for vitamin C, our target molecule.

We then compute the similarity \(s\) between the molecules using their fingerprints \(\bm{x},\bm{y}\) as follows:

$$
s(\bm{x},\bm{y}) = \frac{|\bm{x}\cap\bm{y}|}{|\bm{x}\cup\bm{y}|} = \frac{\sum_j x_j\cdot y_j}{\sum_j x_j + y_j}\,,
$$

where \(x_j\) denotes the \(j\)th element of bit vector \(\bm{x}\).


# Conclusions

## Takeaways (and caveats)

This was a hackathon prototype, so it's a proof of concept rather than a benchmark.
The encouraging part is that an off-the-shelf LLM, prompted well, seems to produce *plausible* molecules rather than just regurgitating known ones.
The main limitations are the ones the paper points out:

- Most LLMs still struggle to reliably output valid SMILES, which is why we needed so many validity checks and retries.
- The context window caps how many parent molecules you can show the model at once.
- We haven't shown that this beats a standard GA. That would need a proper, systematic comparison.

The code is a single Jupyter notebook (`LLM_Guided_GA.ipynb`) and needs an OpenAI API key to run.
Our project made it in the paper: *14 examples of how LLMs can transform materials science and chemistry: a reflection on a large language model hackathon*, Digital Discovery, 2023, 2, 1233–1250, which can be found [here](https://pubs.rsc.org/dd/article/2/5/1233/804912/14-examples-of-how-LLMs-can-transform-materials); in section 1.1.5,  *Genetic algorithm using an LLM*.

You can find our code on GitHub, in the following repo:

{{< github repo="ngastellu/LLM-Guided-GA" showThumbnail=false >}}


## Récoltes et Semailles

Before starting to work on this project, I barely knew what an LLM was; I had vague notions that ChatGPT was powered by a model trained to "predict the next token", which gave it the ability to answer questions and write passable code[^1].
This hackathon was therefore my first experience working with an LLM in a programmatic manner; using OpenAI's API to query GPT-3.5, retrieve and clean its answers, and repeat these operations over many iterations of the GA.
It is in fact mostly these aspects of the project that I worked on: [I contributed the code that prepared the prompts, fed them to the LLM, and parsed/cleaned its answers](https://www.wikidata.org/wiki/Q105682187#/media/File:Farmer_meme_with_apostrophe.jpg).

[^1]: In fact, I'm pretty sure my first answer to Ben's pitch to participate in this hackathon on LLMs in Chemistry was: "What's an LLM?"