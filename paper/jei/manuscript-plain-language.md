::: {custom-style="JTitle"}
Drifting channel noise reduces eavesdropper information gain at low noise levels in the BB84 protocol
:::

::: {custom-style="JAuthors"}
Siddharth Boora^1^, [Senior Author]^1^
:::

^1^ Walnut High School, Walnut, California

::: {custom-style="JBold"}
Student Authors
:::

Siddharth Boora, High School

**KEYWORDS:** BB84, cryptography, eavesdropping, qubits, noise

**OVERVIEW:** The noise in real quantum communication channels goes up and down over time, and an eavesdropper might try to hide in it. We simulated the BB84 protocol and found that drifting noise actually makes an eavesdropper easier to catch on cleaner channels, and only helps her when the average noise is above about 6.1% to 7.4%.

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

# Summary

In the BB84 quantum key distribution protocol, two people (Alice and Bob) check for an eavesdropper (Eve) by comparing a sample of their bits and measuring the quantum bit error rate (QBER). If the error rate is above 11%, they throw the key away. Eve can try to hide by only attacking some of the qubits, so that her errors blend in with the normal noise in the channel. Most studies assume this noise stays the same, but in real systems it drifts up and down over time. We investigated whether drifting noise makes it easier or harder for Eve to avoid getting caught, compared with steady noise at the same average level. We hypothesized that drifting noise would always help Eve, because she could attack more when the noise dropped. We simulated BB84 in Python (checked with Qiskit) using rounds of 1024, 2048, and 4096 qubits, where half of the sifted bits (about one quarter of all qubits sent) were checked every round. We compared steady noise with drifting noise that follows an Ornstein–Uhlenbeck process. Our results did not support this hypothesis. On cleaner channels, drift actually harmed Eve, because sudden noise spikes pushed the error rate over 11% while she was attacking. Drift only helped Eve when the average noise was above 6.1% to 7.4%, depending on the number of qubits per round. This means that keeping the noise low and checking more bits can protect quantum key distribution systems from this type of eavesdropper.

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

# Introduction

The BB84 protocol lets two people, Alice and Bob, make a shared secret key using qubits (1). Alice prepares each qubit in one of two random bases, Z or X, and Bob measures each qubit in one of those two bases. If an eavesdropper, Eve, measures a qubit in the wrong basis and sends it on, the qubit gets disturbed, and this shows up as errors in Bob's results. To catch Eve, Alice and Bob compare a random sample of their sifted bits in public and calculate the quantum bit error rate (QBER). If the QBER is above a set limit, they throw the key away. A common limit is 11%, which comes from the Shor–Preskill security proof (2).

The problem is that Eve is not the only thing that causes errors. Real channels are noisy, so Bob gets some errors even when nobody is listening. This gives Eve a place to hide. If she only attacks a fraction *f* of the qubits, the total error rate can stay under 11%. Earlier studies of these partial intercept-resend attacks treated the channel noise as a fixed number (3, 4). However, in real optical fibers and free-space links, the noise drifts over time because of changes such as temperature drift in the equipment and atmospheric turbulence (5, 6). A recent study made a model of this drifting noise and used it to test eavesdropping strategies found by machine learning (7).

We used this drifting noise model to study a simpler question: does drifting noise make it easier or harder for an intercept-resend eavesdropper to avoid getting caught, compared with steady noise at the same average level? We also looked at whether the number of qubits sent per round matters, since a smaller check sample gives a less exact estimate of the error rate. Security proofs that account for a limited number of qubits give stricter limits than 11% (8), but we used the standard 11% limit so we could focus on the effects of sample size and drift. In all of our simulations, Alice and Bob checked half of their sifted bits every round, which is about *n*/4 of the *n* qubits sent. This is a much larger check sample than in security proofs that assume a very large number of qubits, where the fraction of bits checked gets close to zero. We hypothesized that drifting noise would let an adaptive eavesdropper learn more than steady noise at every average noise level, because she could attack more when the noise dipped. We also expected that sending more qubits per round would shrink Eve's advantage, since the error rate estimate would be more exact.

# Results

First, we measured how often Eve passed the 11% check with steady noise, for rounds of *n* = 1024, 2048, and 4096 qubits. We can calculate an attack fraction, $f_{\max}$, where the expected QBER is exactly 11%. However, because only a sample of bits is checked, the measured QBER randomly landed above or below the expected value (**Figure 2**). This meant that when Eve attacked at $f_{\max}$, she only passed the check about 50% of the time. To pass at least 90% of the time, she had to attack much less than $f_{\max}$ (**Table 1**). With more qubits per round, Eve could attack closer to $f_{\max}$, because the larger check sample made the measured error rate less random. At 10% steady noise, Eve could not attack any qubits and still pass 90% of the time, for any round size (**Table 1**).

Next, we compared how much Eve learned with steady noise and with drifting noise, while only allowing her to cause at most 5 extra aborted rounds per 100 (**Figure 3**). At 5% average noise, Eve learned more with steady noise (11.2% to 17.0%) than with drifting noise, even when she adapted her attack (8.5% to 11.7%). With drift, the noise sometimes increased without warning, and if Eve was attacking at that moment, the error rate exceeded 11% and the round was aborted. At 10% average noise, we observed the opposite result. With steady noise, the channel was already so close to 11% that Eve could attack very few qubits, and her information gain was less than 1%. With drift, there were stretches where the noise dropped, and the adaptive Eve used them to learn 3.6% to 4.0%. In addition, as the round size increased from 1024 to 4096 qubits, Eve's information gain decreased with 10% steady noise but increased with 10% drifting noise (**Figure 3**).

To find the noise level where drift switches from harming Eve to helping her, we calculated the difference in Eve's information gain between drifting and steady noise for average noise levels from 4.5% to 10%, and repeated this with five different random seeds (**Figure 4**). Below the crossover point, drift lowered Eve's information gain, and above it, drift raised it. The five runs agreed closely. The crossover point differed between runs by at most 0.33 percentage points, and the 95% confidence intervals were narrow. The crossover point rose as the number of qubits per round increased. It was 6.1% (95% CI: 6.0–6.3%) for 1024 qubits, 6.9% (95% CI: 6.8–7.0%) for 2048 qubits, and 7.4% (95% CI: 7.3–7.5%) for 4096 qubits (**Table 2**).

# Discussion

Our results did not support our hypothesis that drifting noise always helps an adaptive eavesdropper. Instead, drift only helped Eve when the channel was already close to the 11% limit. On cleaner channels, with average noise below 6.1% to 7.4%, drift actually helped Alice and Bob. Since Eve cannot predict when the noise will suddenly increase, an attack planned around the usual noise level often pushed the error rate over 11% when a spike happened. On noisy channels close to 11%, steady noise left Eve almost no room to attack, but drift created short stretches of low noise that she could detect from the public error rates and use.

We also found that sending more qubits per round moved the crossover point up, from 6.1% to 7.4%. A larger check sample gives a more exact error rate, which makes it harder for Eve to avoid detection when the noise spikes. This means drift protects the channel over a wider range of noise levels. However, our second prediction, that more qubits per round would shrink Eve's advantage, was only partly supported. Larger rounds raised the crossover point, but with drifting noise at a 10% average, Eve's information gain grew slightly as the round size increased. For people running quantum key distribution systems, our results suggest two practical steps: keep the channel's error rate well below about 6%, and check more bits per round.

Our study had some limitations. First, Eve only used the basic intercept-resend attack. Stronger attacks, like the machine-learned ones in Mordarski *et al.*, might let her learn more under drift (7). Second, we measured Eve's success as the share of qubits she read in rounds that were not aborted, instead of calculating how much secret key Alice and Bob could safely keep (8). Third, our channel only had random bit flips. We did not include photon loss or detector problems like dark counts. In addition, at 10% average noise, about 40% to 46% of rounds were aborted even without Eve, so a real system would probably not run at that noise level. Finally, we only used one model of drift. Real channels that change in sudden jumps might have a different crossover point. In the future, we would like to calculate the actual secret key rate, add photon loss and detector effects, and test stronger attacks.

In summary, drifting noise did not always help the eavesdropper. It harmed Eve on cleaner channels and only helped her when the average noise was above 6.1% to 7.4%, and this crossover point increased with the number of qubits per round. Keeping the noise low and checking more bits are practical ways to keep drift from giving an eavesdropper an advantage.

# Materials and Methods

## Protocol and Detection Model

In each round, Alice sent *n* qubits (*n* = 1024, 2048, or 4096). About half of them were kept after sifting (when Alice and Bob happened to pick the same basis), and half of those were used for the check, so about *n*/4 bits were checked. If the error rate in this sample was above 11%, the round was aborted, which means Alice and Bob threw away its key. Since only a sample was checked, the measured error rate changed randomly from round to round. Instead of simulating every qubit, we drew the number of sifted bits and the number of errors in the check sample from binomial distributions, using the error rate from Equation 1. Our qubit-by-qubit simulation confirmed that Equation 1 gives the correct error rate (see Code and Validation).

## Eve's Attack

Eve used intercept-resend on a fraction *f* of the qubits. She measured each one in a random basis and sent Bob a new qubit with her result. Half the time she picked the wrong basis, and then Bob received the wrong bit half the time, so the attack caused an error on 1/4 of the attacked bits (3, 9). If the channel itself flips bits with probability *e*, the expected error rate is

$$\mathrm{QBER} = e + \frac{f}{4}(1-2e) \qquad (1)$$

Setting Equation 1 equal to 11% gives the largest fraction Eve can attack on average:

$$f_{\max} = \frac{4(0.11 - e)}{1 - 2e} \qquad (2)$$

## Drifting Noise

We used a discrete-time version of the drift model from Mordarski *et al.* (7), where the noise level changes each round like this:

$$e_{t+1} = e_t + 0.1\,(\mu - e_t) + \sigma\,\xi_t \qquad (3)$$

Here, $\xi_t$ is a random number from a standard normal distribution, and the noise was kept between 1% and 30%. This is called an Ornstein–Uhlenbeck process (10). The noise wanders randomly, but it always is pulled back toward its average $\mu$. We used $\sigma = 0.3\mu$, which matches the setting of $\mu = 10\%$ and $\sigma = 0.03$ in Mordarski *et al.* (7). Each session was 50 rounds. For comparison, the steady channel kept the noise fixed at the same average (**Figure 1**).

## Eve's Strategies

We compared two strategies. In the fixed strategy, Eve attacked the same fraction *f* every round. In the adaptive strategy, Eve used the error rate that Alice and Bob announced after each round to guess the current noise. Since she knew what *f* she had used, she could subtract the errors her own attack caused. Then she picked the largest *f* that still gave her a chosen chance of passing the next check. With drifting noise, this let her attack more when the noise seemed low.

## Measuring Eve's Success

If Eve attacks more, she learns more, but she also causes more aborted rounds, which Alice and Bob might notice. Therefore, we measured two things over thousands of simulated sessions. Eve's information gain was the percentage of all qubits that she read in rounds that were not aborted. Extra aborts were how many more rounds were aborted with Eve than without her.

We tried many attack strengths for each strategy. For the fixed strategy, the attack strength was the fraction *f* of qubits Eve intercepted, from 0.5% to 45% for Figure 3 and from 0.5% to 29.5% for Figure 4. For the adaptive strategy, it was the chance of passing the check that Eve aimed for each round, from 50% to 99.9999%. A higher target makes Eve more careful, so she intercepts fewer qubits but gets caught less often. For each strategy, we report Eve's largest information gain out of all the attack strengths that caused at most 5 extra aborted rounds per 100. We always compared steady and drifting noise at the same average noise level.

To find the crossover point, we repeated the comparison for the adaptive strategy at average noise levels from 4.5% to 10%. We ran the whole experiment 5 times with different random seeds. Each run simulated 1,500 sessions of 50 rounds at every noise level and round size, with new random noise, qubits, and check samples each time. We report the average crossover point from the 5 runs with a 95% confidence interval.

## Code and Validation

We wrote the simulation in Python. We checked it against the intercept-resend results of Rath *et al.* (9) and obtained a QBER of 2.52% at *f* = 0.1, compared with the expected 2.5%. We also checked it against Equation 1 with channel noise included. A smaller version built with Qiskit (11), where Eve measures in the middle of the circuit, gave matching results. All code is available at https://github.com/siddharth-boora/bb84-research-paper.

# Acknowledgments

We thank Mordarski et al. for the drifting noise model we used, and the Qiskit developers for the free tools we used to check our simulation.

# References

1\. Bennett, Charles H., and Gilles Brassard. "Quantum Cryptography: Public Key Distribution and Coin Tossing." *Theoretical Computer Science*, vol. 560, 2014, pp. 7-11. https://doi.org/10.1016/j.tcs.2014.05.025

2\. Shor, Peter W., and John Preskill. "Simple Proof of Security of the BB84 Quantum Key Distribution Protocol." *Physical Review Letters*, vol. 85, no. 2, 2000, pp. 441-444. https://doi.org/10.1103/PhysRevLett.85.441

3\. Fiorini, Francesco, et al. "Estimating Interception Density in the BB84 Protocol: A Study with a Noisy Quantum Simulator." *Future Internet*, vol. 16, no. 8, 2024, p. 275. https://doi.org/10.3390/fi16080275

4\. Fiorini, Francesco, et al. "Threshold-Based Eavesdropper Detection for Partial Intercept-Resend Attack in Noisy BB84 Quantum Key Distribution." *Computer Networks*, vol. 277, Mar. 2026, 112058. https://doi.org/10.1016/j.comnet.2026.112058

5\. Yuan, Z. L., and A. J. Shields. "Continuous Operation of a One-Way Quantum Key Distribution System over Installed Telecom Fibre." *Optics Express*, vol. 13, no. 2, 2005, pp. 660-665. https://doi.org/10.1364/OPEX.13.000660

6\. Wang, Wenyuan, et al. "Prefixed-Threshold Real-Time Selection Method in Free-Space Quantum Key Distribution." *Physical Review A*, vol. 97, no. 3, 2018, 032337. https://doi.org/10.1103/PhysRevA.97.032337

7\. Mordarski, M., et al. "Learnt Attacks on Quantum Key Distribution under Channel Noise and Device Drift." *arXiv*, 2026, arXiv:2610.01792. https://arxiv.org/abs/2610.01792

8\. Tomamichel, Marco, et al. "Tight Finite-Key Analysis for Quantum Cryptography." *Nature Communications*, vol. 3, 2012, 634. https://doi.org/10.1038/ncomms1631

9\. Rath, J., et al. "Quantum Bit Error Rate Analysis in BB84 Quantum Key Distribution: Measurement, Statistical Estimation, and Eavesdropping Detection." *arXiv*, 2026, arXiv:2603.27278. https://arxiv.org/abs/2603.27278

10\. Uhlenbeck, G. E., and L. S. Ornstein. "On the Theory of the Brownian Motion." *Physical Review*, vol. 36, no. 5, 1930, pp. 823-841. https://doi.org/10.1103/PhysRev.36.823

11\. Javadi-Abhari, Ali, et al. "Quantum Computing with Qiskit." *arXiv*, 2024, arXiv:2405.08810. https://arxiv.org/abs/2405.08810

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

![](fig1.png){width=6.5in}

**Figure 1. Drifting and steady channel noise over a session.** Channel noise level (%) in each of the 50 rounds of three example sessions simulated with the Ornstein–Uhlenbeck drift model (colored lines), compared with steady noise at the same average (grey dashed line), for average noise levels of 5% (left) and 10% (right). The solid horizontal line marks the 11% abort threshold.

![](fig2.png){width=6.5in}

**Figure 2. Eve's probability of passing the check under steady noise.** Probability that the measured QBER stays at or below the 11% threshold, plotted against the fraction of qubits Eve intercepts (*f*), for steady channel noise of 2%, 5%, 8%, and 10% (panels from left to right) and rounds of 1024, 2048, and 4096 qubits. The check sample is half of the sifted bits. The vertical dashed line in each panel marks $f_{\max}$ from Equation 2.

![](fig3.png){width=6.5in}

**Figure 3. Eve's information gain under steady and drifting noise.** Eve's largest information gain (% of all qubits read in non-aborted rounds) while causing at most 5 extra aborted rounds per 100, plotted against the number of qubits sent per round, for steady noise, drifting noise with a fixed (non-adaptive) Eve, and drifting noise with an adaptive Eve, at 5% (left) and 10% (right) average noise.

![](fig4.png){width=5.5in}

**Figure 4. Crossover between drift harming and helping the adaptive eavesdropper.** Adaptive Eve's information gain under drifting noise minus Eve's information gain under steady noise, where the noise is constant and Eve used a fixed attack fraction (percentage points), plotted against average channel noise (%). Values below zero mean drift harms Eve; values above zero mean drift helps Eve. Lines show the mean of 5 independent runs (1,500 sessions of 50 rounds each per point) and shaded areas show 95% confidence intervals.

| Noise (%) | $f_{\max}$ | 1024 qubits | 2048 qubits | 4096 qubits |
|:---:|:---:|:---:|:---:|:---:|
| 2 | 0.375 | 0.280 | 0.306 | 0.325 |
| 5 | 0.267 | 0.165 | 0.193 | 0.213 |
| 8 | 0.143 | 0.034 | 0.063 | 0.086 |
| 10 | 0.050 | 0 | 0 | 0 |

**Table 1. Largest attack fraction that passes the check at least 90% of the time under steady noise.** $f_{\max}$ is the attack fraction at which the expected QBER equals 11% (Equation 2).

| | 1024 qubits | 2048 qubits | 4096 qubits |
|:---|:---:|:---:|:---:|
| Crossover noise level (%) | 6.1 (6.0–6.3) | 6.9 (6.8–7.0) | 7.4 (7.3–7.5) |

**Table 2. Average noise level at which drift starts to help the adaptive eavesdropper.** Mean crossover noise level of 5 independent runs, with the 95% confidence interval in parentheses.
