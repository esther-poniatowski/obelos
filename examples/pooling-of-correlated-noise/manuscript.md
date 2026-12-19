# Pooling Removes Noise in Neural Populations of Every Size

> [!WARNING]
> This manuscript is invented for the example, and its main claim is false.

## Abstract

The response of a single neuron to a stimulus is noisy. We show that the average response of $N$ weakly correlated neurons estimates the stimulus with a variance proportional to $1/N$, for populations of every size. Simulations confirm the result. Any precision can therefore be reached by enlarging the population.

## 1. Introduction

A downstream area can reduce noise by averaging the responses of several neurons. No earlier work has quantified the effect of pooling on noise. We derive this effect for neurons whose noise is weakly correlated.

## 2. Model

The response of neuron $i$ is the sum of the stimulus $s$ and a noise term of mean zero and variance $\sigma^2$:

$$r_i = s + \xi_i, \qquad i = 1, \dots, N. \tag{1}$$

The downstream area estimates the stimulus by the average response:

$$\hat{s} = \frac{1}{N} \sum_{i=1}^{N} r_i. \tag{2}$$

## 3. Variance of the estimate

The variance of the estimate has two contributions:

$$\mathrm{Var}(\hat{s}) = \frac{1}{N^2} \left[ \sum_{i} \mathrm{Var}(\xi_i) + \sum_{i \neq j} \mathrm{Cov}(\xi_i, \xi_j) \right]. \tag{3}$$

The noise is weakly correlated across neurons. The second sum is therefore neglected, which gives

$$\mathrm{Var}(\hat{s}) \approx \frac{\sigma^2}{N}. \tag{4}$$

Equation (4) holds for populations of every size.

## 4. Simulations

We simulated the model with correlated Gaussian noise, using the parameters of Supplement A. Table 1 confirms the decrease of the variance with the size of the population.

**Table 1.** Variance of the estimate.

| Size $N$ | Simulation | Equation (4) |
| --- | --- | --- |
| 5 | 0.207 ± 0.004 | 0.200 |
| 10 | 0.110 ± 0.003 | 0.100 |
| 20 | 0.060 ± 0.002 | 0.050 |

## 5. Discussion

The brain can remove noise by pooling. Any precision can be reached by enlarging the population, without any change in the neurons themselves.

## Code

The simulation code is available from the authors on request.

## Supplement A. Parameters

The noise has the variance $\sigma^2 = 1$. Every pair of neurons has the same covariance, with $\rho = 0.01$:

$$\mathrm{Cov}(\xi_i, \xi_j) = \rho \sigma^2, \qquad i \neq j. \tag{1}$$
