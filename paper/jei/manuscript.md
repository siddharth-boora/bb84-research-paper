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

**OVERVIEW:** Real quantum communication channels have noise that drifts over time, and an eavesdropper may try to hide in that noise. Using simulations of the BB84 protocol, we found that drifting noise actually makes an intercept-resend eavesdropper easier to catch on cleaner channels, and only helps the eavesdropper when average noise is above about 6.1% to 7.4%.

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

# Summary

In the BB84 quantum key distribution protocol, two parties (Alice and Bob) detect an eavesdropper (Eve) by measuring the quantum bit error rate (QBER) of a sample of sifted qubits and aborting the key if the error rate exceeds 11%. An eavesdropper can attempt to evade detection by intercepting only a fraction of the qubits so that attack-induced errors blend into natural channel noise. While most security analyses assume constant channel noise, real optical channels experience environmental drift over time. Here, we investigated whether drifting channel noise makes it easier or harder for an intercept-resend eavesdropper to avoid detection compared with steady noise of the same average level, and how round size affects this relationship. We hypothesized that drifting noise would increase an adaptive eavesdropper's information gain across all baseline noise levels by creating low-noise windows for undetected interception. Using Python and Qiskit simulations across rounds of 1024, 2048, and 4096 qubits, with half of the sifted bits (about one quarter of all qubits sent) publicly checked in every round, we measured Eve's information gain under both steady and Ornstein–Uhlenbeck drifting noise. Contrary to our hypothesis, drift harmed Eve on cleaner channels because unpredictable noise spikes triggered round aborts. Drift only helped Eve when average channel noise exceeded 6.1% to 7.4%, depending on the number of qubits per round. These findings demonstrate that maintaining low baseline error rates and larger check samples protects quantum key distribution systems against adaptive eavesdropping under realistic, fluctuating channel conditions.

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

# Introduction

The BB84 quantum key distribution protocol enables two parties, Alice and Bob, to generate a shared secret key using quantum bits (qubits) (1). Alice prepares each qubit randomly in either the Z or X basis, and Bob measures each incoming qubit in one of those two bases. If an eavesdropper, Eve, intercepts and measures a qubit in the wrong basis before resending it, the quantum state is disturbed, introducing detectable errors into Bob's measurements. To detect Eve, Alice and Bob publicly compare a random sample of their sifted bits and calculate the quantum bit error rate (QBER). If the QBER exceeds a predetermined security threshold, they discard the key. A standard threshold is 11%, derived from the Shor–Preskill security proof (2).

In practical implementations, Eve is not the sole source of errors. Physical communication channels introduce intrinsic background noise, meaning Bob observes bit errors even in the absence of an eavesdropper. This background noise provides cover for Eve: by attacking only a fraction *f* of the transmitted qubits, Eve can keep the combined error rate below the 11% detection threshold. Previous analyses of partial intercept-resend attacks modeled channel noise as a fixed, static parameter (3, 4). However, real-world optical fiber and free-space channels experience continuous noise drift caused by temperature fluctuations, mechanical vibrations, and hardware calibration shifts (5, 6). Recent work modeled this time-varying drift and examined machine-learned eavesdropping strategies under dynamic noise conditions (7).

Building upon this drifting noise framework, we investigated how environmental noise fluctuations affect a classical partial intercept-resend eavesdropper compared with steady noise of the identical average error rate. We also examined whether the number of qubits transmitted per round alters this vulnerability, as smaller check samples produce higher statistical variance in QBER estimates. While finite-key security proofs establish stricter thresholds for small qubit counts (8), we evaluated performance against the standard 11% threshold to isolate the statistical effects of sample size and noise drift. Throughout this study, Alice and Bob checked a fixed half of their sifted bits in every round, which is about *n*/4 of the *n* qubits sent. This check fraction is much larger than in asymptotic security analyses, where the fraction of bits used for checking approaches zero as the number of qubits grows. We hypothesized that drifting channel noise would allow an adaptive eavesdropper to achieve higher information gain than steady noise across all average noise levels by exploiting temporary dips in channel error rates, and that larger qubit round sizes would reduce Eve's advantage by tightening QBER estimation variance.

# Results

We first evaluated Eve's probability of evading the 11% QBER check under steady channel noise across three round sizes (*n* = 1024, 2048, and 4096 qubits). Although analytical calculations define a maximum theoretical attack fraction ($f_{\max}$) where the expected QBER equals exactly 11%, finite sampling noise caused the measured sample QBER to fluctuate randomly around the expected value (**Figure 2**). Consequently, when attacking at $f_{\max}$, Eve passed the 11% threshold only approximately 50% of the time. To achieve at least a 90% probability of passing the check, Eve had to reduce the intercepted fraction substantially below $f_{\max}$ (**Table 1**). Increasing the number of qubits per round allowed Eve to attack closer to $f_{\max}$ under steady noise because larger check samples reduced statistical sampling variance. At 10% steady noise, Eve could not safely intercept any qubits while maintaining a 90% pass rate across all tested round sizes (**Table 1**).

We next compared Eve's maximum information gain under steady noise versus drifting noise while constraining Eve to cause at most 5 extra aborted rounds per 100 rounds (**Figure 3**). At an average channel noise of 5%, Eve achieved higher information gain under steady noise (11.2% to 17.0%) than under drifting noise, even when using an adaptive strategy (8.5% to 11.7%). Under drifting conditions at low average noise, sudden upward spikes in channel noise frequently pushed the total QBER above the 11% threshold during active interception, causing Alice and Bob to abort the round. Conversely, at 10% average channel noise, drifting noise benefited the adaptive eavesdropper. Because 10% steady noise sits close to the 11% abort limit, Eve's information gain under steady conditions remained below 1%. Under drifting noise at a 10% mean, however, downward fluctuations created low-noise windows that the adaptive eavesdropper exploited to achieve 3.6% to 4.0% information gain. Furthermore, as the round size *n* increased from 1024 to 4096 qubits, Eve's information gain decreased under 10% steady noise but increased under 10% drifting noise (**Figure 3**).

To identify the exact noise level where drifting noise transitions from harming to helping the adaptive eavesdropper, we measured the difference in information gain between drifting and steady noise across average channel noise levels ranging from 4.5% to 10% over five independent simulation seeds (**Figure 4**). Below the crossover point, drift reduced Eve's information gain relative to steady noise; above the crossover point, drift increased Eve's information gain. Across the five independent runs, the crossover noise level varied by approximately 0.1 percentage points, and information gain varied by at most 0.2 percentage points. The mean crossover noise level shifted upward as the number of qubits per round increased, rising from 6.1% (95% CI: 6.0–6.3%) at 1024 qubits to 6.9% (95% CI: 6.8–7.0%) at 2048 qubits, and reaching 7.4% (95% CI: 7.3–7.5%) at 4096 qubits (**Table 2**).

# Discussion

Our findings refute our initial hypothesis that drifting channel noise universally benefits an adaptive eavesdropper. Instead, environmental noise drift helps Eve only when the channel is already operating near the 11% detection threshold. On cleaner channels with average noise below 6.1% to 7.4%, drift acts as a natural defense mechanism for Alice and Bob. Because Eve cannot predict stochastic upward spikes in channel noise, an attack calibrated to the channel's baseline state frequently triggers QBER threshold violations when noise surges unexpectedly. On noisy channels approaching the 11% limit, steady noise leaves virtually no margin for interception, whereas drift creates temporary low-noise valleys that an adaptive eavesdropper can detect from public QBER announcements and exploit.

Additionally, increasing the number of qubits per round shifts the crossover threshold upward from 6.1% to 7.4%. Larger check samples yield more precise QBER estimates, which penalizes Eve when noise spikes upward under drift and widens the range of operating conditions where drift protects the channel. For operators of practical quantum key distribution systems, these results emphasize two actionable security measures: maintaining baseline hardware and channel error rates well below the 6% crossover regime, and utilizing larger check sample sizes per round to minimize statistical uncertainty.

Several limitations of this simulation model should be noted when extrapolating to physical hardware. First, we restricted Eve to a basic intercept-resend strategy; more sophisticated collective or machine-learned attacks could potentially extract higher information gains under drift (7). Second, we quantified Eve's success via raw information gain on non-aborted rounds rather than computing asymptotic or finite-key secret key rates (8). Third, our channel model incorporated only bit-flip errors and did not simulate photon loss, dark counts, or detector dead time. At 10% average noise, approximately 45% of rounds aborted naturally even without eavesdropping, meaning practical systems would rarely operate at such high baseline error rates. Finally, channel drift was modeled exclusively as a continuous Ornstein–Uhlenbeck process; physical networks subjected to abrupt step-changes or non-Gaussian environmental disturbances may exhibit different crossover thresholds. Future studies should incorporate finite-key secret key rate calculations, realistic optical loss models, and stronger eavesdropping attacks.

In summary, we found that drifting channel noise does not uniformly help an intercept-resend eavesdropper. Drift reduced Eve's information gain on cleaner channels and increased it only when the average noise was above a crossover level of 6.1% to 7.4%, which rose with the number of qubits per round. These results suggest that keeping channel error rates low and using larger check samples are simple ways to limit the advantage that noise drift could give an eavesdropper in practical quantum key distribution systems.

# Materials and Methods

## Protocol and Detection Model

In each round, Alice sent *n* qubits (*n* = 1024, 2048, or 4096). About half survived sifting (rounds in which Alice and Bob happened to choose the same basis), and half of those were used for the check, so about *n*/4 bits were checked. If the error rate in this sample was above 11%, the round was aborted, meaning Alice and Bob discarded its key. Because only a sample was checked, the measured error rate varied randomly from round to round.

## Eve's Attack

Eve used intercept-resend on a fraction *f* of the qubits: Eve measured each intercepted qubit in a random basis and sent Bob a new qubit prepared with the result. Half of the time Eve chose the wrong basis, and in that case Bob received the wrong bit half of the time, so the attack caused an error on 1/4 of the attacked bits (3, 9). If the channel itself flips bits with probability *e*, the expected error rate is

$$\mathrm{QBER} = e + \frac{f}{4}(1-2e) \qquad (1)$$

Setting Equation 1 equal to 11% gives the largest fraction Eve can attack on average:

$$f_{\max} = \frac{4(0.11 - e)}{1 - 2e} \qquad (2)$$

## Drifting Noise

Following Mordarski *et al.* (7), the noise level changed each round according to

$$e_{t+1} = e_t + 0.1\,(\mu - e_t) + \sigma\,\xi_t \qquad (3)$$

where $\xi_t$ is a random number drawn from a standard normal distribution, and the noise was kept between 1% and 30%. This is an Ornstein–Uhlenbeck process (10): the noise wanders randomly but is always pulled back toward its average $\mu$. We used $\sigma = 0.3\mu$, which matches the setting of $\mu = 10\%$ and $\sigma = 0.03$ used by Mordarski *et al.* (7). Each session was 50 rounds. For comparison, the steady channel kept the noise fixed at the same average (**Figure 1**).

## Eve's Strategies

We compared two strategies. In the fixed strategy, Eve attacked the same fraction *f* every round. In the adaptive strategy, Eve used the error rate that Alice and Bob announce publicly after each round to estimate the current channel noise. Because Eve knows the value of *f* used, Eve can subtract the expected errors caused by the attack. Eve then chose the largest *f* that gave a chosen probability of passing the next check. Under drift, this allowed Eve to attack more when the noise appeared low.

## Measuring Eve's Success

A stronger attack gives Eve more information but also causes more aborted rounds, which Alice and Bob might notice. We therefore measured two quantities over thousands of simulated sessions. Eve's information gain was defined as the percentage of all qubits that Eve read in rounds that were not aborted. Extra aborts were defined as the number of additional rounds aborted with Eve present compared with no Eve.

We tested many attack strengths for each strategy. For the fixed strategy, the attack strength was the fraction *f* of qubits Eve intercepted, which we varied from 0.5% to 45%. For the adaptive strategy, it was the probability of passing the check that Eve targeted in each round, which we varied from 50% to 99.9999%. A higher target makes Eve more cautious, so fewer qubits are intercepted but Eve is caught less often. For each strategy, we report Eve's largest information gain among the attack strengths that caused at most 5 extra aborted rounds per 100. Steady and drifting channels were always compared at the same average noise.

To find the crossover point, we repeated the comparison for the adaptive strategy at average noise levels from 4.5% to 10%. The whole experiment was run 5 times with different random seeds. Each run simulated 1,500 sessions of 50 rounds at every noise level and round size, with new random noise, qubits, and check samples each time. We report the mean crossover across the 5 runs with a 95% confidence interval.

## Code and Validation

The simulation was written in Python and validated against the intercept-resend results of Rath *et al.* (9), giving a QBER of 2.52% at *f* = 0.1 compared with the theoretical 2.5%, and against Equation 1 with channel noise included. A smaller circuit-level version built in Qiskit (11), with Eve measuring in the middle of the circuit, gave matching results. All code is available at https://github.com/siddharth-boora/bb84-research-paper.

# Acknowledgments

We thank Mordarski et al. for the drifting-noise model on which this work was built, and the developers of Qiskit for the open-source tools used in our circuit-level validation.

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

**Figure 4. Crossover between drift harming and helping the adaptive eavesdropper.** Adaptive Eve's information gain under drifting noise minus her information gain under steady noise (percentage points), plotted against average channel noise (%). Values below zero mean drift harms Eve; values above zero mean drift helps Eve. Lines show the mean of 5 independent runs (1,500 sessions of 50 rounds each per point) and shaded areas show 95% confidence intervals.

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
