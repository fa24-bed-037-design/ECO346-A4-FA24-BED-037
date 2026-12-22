# ECO346 Assignment 4: Food insecurity across Pakistan's districts

**Registration number:** FA24-BED-037
**Focus district:** k = ((37 - 1) mod 126) + 1 = 37, **Chakwal (code 205, Punjab)**
**Language:** Python. Run `python code/assignment4.py` from this folder. All data is read from the course repository.

A household is food insecure if `fies_raw` is 4 or more. The 617 households with a missing `fies_raw` are left out of every share. Shares are weighted by `hhweight`.

## Question 1. District shares and the join

**1.1** The share and number of households for all 126 districts are in [district_results.csv](district_results.csv).

**1.2** Map units that receive a value: **126** of 133. Districts with fewer than 50 households: **7** (Awaran 46, Duki 37, Gwadar 49, Kohlu 44, Lasbela 43, Shaheed Sikandar Abad 37, Sherani 26).

## Question 2. Two classifications, two stories

**2.1** Break values (%). The lowest district is 0.7.

| Scheme | Top of class 1 | Class 2 | Class 3 | Class 4 | Class 5 |
|---|---|---|---|---|---|
| Quantile | 6.4 | 9.7 | 14.3 | 21.1 | 58.8 |
| Fisher-Jenks | 7.5 | 14.8 | 23.0 | 32.0 | 58.8 |

![Quantile and Fisher-Jenks](figures/q2_quantile_vs_fisher_jenks.svg)

**2.2**

TODO: WRITE YOUR ANSWER HERE (max 80 words)

## Question 3. Province against district

**3.1**

| Province | Food-insecure households (%) |
|---|---|
| Khyber Pakhtunkhwa | 9.0 |
| Punjab (with Islamabad) | 12.7 |
| Sindh | 13.8 |
| Balochistan | 20.9 |

**3.2**

![Province and district](figures/q3_province_vs_district.svg)

**3.3**

TODO: WRITE YOUR ANSWER HERE (max 80 words)

## Question 4. Focus district: Chakwal

**4.1**

| Item | Result |
|---|---|
| Share | 8.6% |
| Households in the file | 177 (173 with a FIES score) |
| Class, quantile | 2 |
| Class, Fisher-Jenks | 2 |

**4.2**

TODO: WRITE YOUR ANSWER HERE (max 80 words)

## Question 5. Critique and redesign

TODO: NAME THREE WEAKNESSES HERE

![Redesign](figures/q5_redesign_dot_interval.svg)

TODO: WRITE YOUR ANSWER HERE (max 150 words)
