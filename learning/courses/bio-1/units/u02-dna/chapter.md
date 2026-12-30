<!-- Made from learning/courses/bio-1/course.json by learning/courses/bio-1/tools/build.py. Do not edit. -->
# Unit 2 · From DNA to protein: a hair grows

**After this unit you can:**

- Copy a stretch of DNA into its message and read the message into a protein
- Say what one changed letter can do: nothing, a swap, or a stop
- Say what a gene is, and what it is not

**What this unit uses:** the nucleus and the cytoplasm, from unit 1.

## The problem

"It's in my DNA," people say, about a temper or a love of the sea. DNA is not a list of traits. It is something plainer: a set of recipes for proteins.

By the end of this unit you will read one yourself, letter by letter.

## The example: a hair on the brush

Mina brushes her hair and leaves one on the brush. While she slept, every hair on her head got a little longer. Human hair grows about 0.35 mm a day, so in eight hours:

```
growth = 0.35 mm × 8 ÷ 24 = 0.12 mm
```

About a tenth of a millimeter. That is not much, but something had to build it. Hair is made of a tough protein called keratin, and Mina's cells made it overnight from a written recipe.

## The idea

**DNA** is a very long molecule in the nucleus, shaped like a twisted ladder. Each rung is a pair of letters, and there are only four letters: A, C, G and T. A always sits opposite T, and C opposite G. The human set runs to about 3 billion of them.

A **gene** is a stretch of DNA that holds the recipe for a protein. You have somewhere between 20,000 and 25,000. A **protein** is a long chain of small links called **amino acids**. There are 20 kinds of link. The order of the links decides how the chain folds, and the shape decides what it can do.

Proteins do the work. Some are built to be strong, like keratin. An **enzyme** is a protein that makes one particular reaction go fast. You will meet enzymes at breakfast, in unit 3.

**From recipe to protein takes two steps.**

*Copy.* The DNA stays in the nucleus. The cell makes a short copy of one gene, the message, called **mRNA**. It uses the same pairing with one change: where you expect a T, the message has a U. Opposite A write U. Opposite T write A. Opposite C write G. Opposite G write C.

*Read.* The message goes out to a **ribosome**, a machine in the cytoplasm. Read the message three letters at a time, from the first AUG to a stop. Each three is a **codon**, and each codon names one amino acid. The whole table has 64 codons. Here are the ones this unit needs.

| Codon | Means | Codon | Means |
|---|---|---|---|
| AUG | Met, and start | AAA | Lys |
| UGU, UGC | Cys | GGU | Gly |
| UCU | Ser | GAG | Glu |
| UUU | Phe | GUG | Val |
| UAA, UAG, UGA | stop | | |

![The made-up gene of the worked example: DNA on top, the message copied from it, and the chain that is read from the message.](figures/02-f1.svg)

**One more thing.** Nearly every cell in Mina has the same DNA. A cell at the root of a hair reads the keratin gene over and over. A cell in her eye leaves that page closed. What makes them different is which recipes they use.

## Worked example

Here is a very short stretch of DNA. I made it up. A real keratin gene is thousands of letters long.

```
TAC ACA AGA TTT ATT
```

**Copy it.** Go letter by letter.

```
AUG UGU UCU AAA UAA
```

**Read it.** Look up each three.

```
Met-Cys-Ser-Lys-stop
```

A chain of four links. The Cys is worth noticing. Keratin is rich in it, and where two of them meet they lock together, which is part of why hair is strong.

**Now change one letter of the DNA.** A changed letter can do nothing, swap one amino acid, or stop the chain early.

Change ACA to ACG. The second codon becomes UGC, which also means Cys.

```
AUG UGC UCU AAA UAA
Met-Cys-Ser-Lys-stop
```

Nothing happens. Change AGA to AAA instead:

```
AUG UGU UUU AAA UAA
Met-Cys-Phe-Lys-stop
```

One link is swapped. Change ACA to ACT:

```
AUG UGA UCU AAA UAA
Met-stop
```

The chain stops after one link, and there is no protein to speak of. Three changes, each a single letter, and three different results.

## Your turn

**With some help.** The DNA reads TAC TTT ACA ATC.

- Copy it, three letters at a time. The first three give AUG.
- Look up each codon. You should get Met-Lys-Cys-stop.

**On your own.**

1. The DNA reads TAC CCA CTC ATC. Write the message and the chain.
2. In problem 1, the third group changes from CTC to CAC. Which amino acid is swapped, and for what?
3. A message is 300 letters long from the start codon to the stop codon, both counted. How many amino acids are in the chain?
4. Any two people have more than 99% of their DNA letters the same. Out of 3 billion, at most how many letters differ?

**Put it in order: from gene to protein.**

- **A.** A message is copied from the gene, letter by letter
- **B.** The message leaves the nucleus
- **C.** A stop codon ends the chain, and the protein comes free
- **D.** A ribosome starts reading at AUG
- **E.** The two strands of DNA open at one gene
- **F.** Amino acids are joined in the order of the codons

## Today

The swap in problem 2 is real. In the gene for one part of hemoglobin, the protein that makes blood red, a Glu changed to a Val gives sickle cell disease. One link in a chain, and red cells bend out of shape.

The same knowledge makes medicines. The insulin that many people with diabetes inject is made by microbes that were handed the human recipe. They read it without trouble, because nearly all living things use the same table. Hold on to that fact. It comes back in unit 13.

## Where this comes from

- **[What is DNA?](https://medlineplus.gov/genetics/understanding/basics/dna/)** (MedlinePlus, National Library of Medicine, read December 2026). The length of the text. “Human DNA consists of about 3 billion bases, and more than 99 percent of those bases are the same in all people.”
- **[What is a gene?](https://medlineplus.gov/genetics/understanding/basics/gene/)** (MedlinePlus, National Library of Medicine, read December 2026). The number of genes. “The project estimated that humans have between 20,000 and 25,000 genes that provide instructions for making proteins.”
- **[Codon](https://www.genome.gov/genetics-glossary/Codon)** (National Human Genome Research Institute, read December 2026). The table of codons. “There are 64 different codons: 61 specify amino acids and 3 are used as stop signals.”
- **[What are proteins and what do they do?](https://medlineplus.gov/genetics/understanding/howgeneswork/protein/)** (MedlinePlus, National Library of Medicine, read December 2026). What enzymes do. “Enzymes carry out almost all of the thousands of chemical reactions that take place in cells.”
- **[Anatomy, Hair](https://www.ncbi.nlm.nih.gov/books/NBK513312/)** (StatPearls, National Library of Medicine, read December 2026). How fast hair grows. “Human hair grows at a rate of 0.35 mm/day”
- **[HBB gene](https://medlineplus.gov/genetics/gene/hbb/)** (MedlinePlus, National Library of Medicine, read December 2026). The real swap. “the amino acid glutamic acid is replaced with the amino acid valine at position 6 in beta-globin”

## Check yourself

Answer these with the chapter closed. The answers are at the end.

1. What does a gene hold?
   - **A.** A store of energy for the cell
   - **B.** The recipe for a protein
   - **C.** A finished trait, such as a temper
   - **D.** A small living creature inside the cell
2. A stretch of DNA reads TAC AGA. What does the message copied from it read?
   - **A.** AUG AGA
   - **B.** AUG UCU
   - **C.** ATG TCT
   - **D.** UAC AGA
3. A message has 60 letters from the start codon to the stop codon, both counted. How many amino acids are in the chain?
   - **A.** 19
   - **B.** 20
   - **C.** 60
   - **D.** 180
4. One letter of a gene changes. What must happen to the protein?
   - **A.** It depends: it may stay the same, lose one amino acid for another, or stop early
   - **B.** It always changes by one amino acid
   - **C.** Nothing, because one letter is too small to matter
   - **D.** It is always ruined
5. What is an enzyme?
   - **A.** A vitamin the body cannot make
   - **B.** A protein that makes one particular reaction go fast
   - **C.** A kind of cell that digests food
   - **D.** A copy of a gene
6. A hair cell and an eye cell in one person look nothing alike. Why?
   - **A.** They have the same DNA but use different genes
   - **B.** Each kind of cell has different DNA
   - **C.** The eye cell has no DNA
   - **D.** Hair cells have more letters in their DNA

## Your week

Five to ten minutes a day. A day you miss just waits for you.

**Day 1.** *New:* DNA has four letters, and they pair. *Review:* Unit 1: which part of the cell holds the instructions? *Do:* Write the four letters and their partners.

**Day 2.** *New:* A gene is a recipe for a protein. *Review:* A pairs with? C pairs with? *Do:* Say in one line what is wrong with "it's in my DNA".

**Day 3.** *New:* Copy: DNA into message. *Review:* How many kinds of amino acid are there? *Do:* Copy TAC TTT ACA ATC.

**Day 4.** *New:* Read: three letters at a time. *Review:* What replaces T in the message? *Do:* Read the message you made yesterday.

**Day 5.** *New:* One changed letter, three results. *Review:* What does a stop codon do? *Do:* Change one letter of your message and see what happens.

**Day 6.** *New:* Nothing new: practice. *Review:* Problems 1 to 4 of "Your turn". *Do:* Put the six steps in order without looking.

**Day 7.** *New:* Read the source line on the 64 codons. *Review:* Check yourself, with the chapter closed. *Do:* Explain to someone how a hair cell and an eye cell differ.

## Next

Mina's cells need amino acids to build with, all day long. Those come from food. Unit 3 follows her breakfast down.

## Answers

**Your turn.**

1. The message is AUG GGU GAG UAG. The chain is Met-Gly-Glu-stop.
2. CAC copies to GUG, so the chain is Met-Gly-Val-stop. Glu is swapped for Val.
3. 300 ÷ 3 = 100 codons. The last is a stop and adds no link, so 99 amino acids.
4. 1% of 3 billion is 30 million. Fewer than that differ. It is a small share and a big number, and both are true.

**In order.** E, A, B, D, F, C.

**Check yourself.**

1. **B.** A gene is read into a protein. Traits come from many proteins, and from the life you lead.
2. **B.** T gives A, A gives U, C gives G, G gives C.
3. **A.** 60 ÷ 3 = 20 codons, and the stop adds no amino acid.
4. **A.** Several codons can mean the same amino acid, so some changes do nothing at all.
5. **B.** An enzyme is a molecule, a folded protein, and each kind has its own reaction.
6. **A.** Nearly every cell holds the whole set. What differs is which recipes are read.
