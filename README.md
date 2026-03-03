# **Minimum Variance – Portfolio Optimization**

## Problem Statement

This project evaluates the performance of **Minimum Variance (MV) portfolios** constructed using industry-level return data and compares them against a simple **Equal Weight (1/N) benchmark**.

While the minimum variance framework provides a theoretically optimal risk-minimizing solution, practical implementation faces several challenges. Covariance estimation is noisy, unconstrained optimization often leads to extreme portfolio weights, and real-world portfolios require diversification and implementable constraints.

The key questions addressed in this project are:

* Does minimum variance optimization outperform equal weighting?
* Does incorporating time-varying covariance (EWMA) improve performance?
* How do weight constraints affect portfolio stability and returns?
* Which approach provides the best trade-off between risk and return?


## Methodology

Three portfolio strategies were constructed:

* **Sample Minimum Variance (Sample MV)**
* **EWMA Minimum Variance (Time-varying covariance)**
* **Equal Weight (1/N) benchmark**

Portfolio weights were estimated under two settings.

### Unconstrained Optimization

$$
\min_w \quad w' \Sigma w
$$

subject to:

$$
\sum w_i = 1
$$

### Constrained Optimization

$$
\min_w \quad w' \Sigma w
$$

subject to:

$$
\sum w_i = 1, \quad 0 \le w_i \le \text{MaxWeight}
$$

A rolling window backtesting framework was implemented to evaluate out-of-sample performance over time. Portfolios were assessed using Annualized Return, Annualized Volatility, Sharpe Ratio, and CAGR.





Good — your EDA can definitely be strengthened. Right now it explains instability, but we can make it deeper and more analytical without making it too long.

Below is an improved **EDA section** that incorporates insights from your new plots (eigenvalues, variance explained, minimum eigenvalue, condition number).

You can replace your current EDA section with this:



## Exploratory Data Analysis (EDA)

### Return Characteristics

Industry returns exhibit typical financial time-series behavior:
* Small but positive average returns
* Time-varying volatility (volatility clustering)
* Heavy tails relative to normal distribution
* Periods of synchronized drawdowns across industries
These characteristics imply that risk is not constant over time and motivate rolling-window estimation.

### Correlation Structure and Systematic Risk

The cross-industry correlation matrix reveals strong positive correlations across most sectors. This suggests the presence of a dominant systematic factor affecting all industries.

This observation is confirmed through eigenvalue analysis.

<p align="center">
  <img src="plots/MaxEigenValue_VarExplained.png" width="800"/>
</p>

The first eigenvalue explains a large fraction (often 60–80%) of total variance. This indicates:

* Strong market-wide risk component
* Limited diversification benefits during stress periods
* High exposure to common shocks

The dominance of the first eigenvalue increases during crisis periods (e.g., 2008, 2020), highlighting elevated systemic risk.


### Covariance Matrix Stability

The smallest eigenvalue and condition number provide insight into numerical stability.

<p align="center">
  <img src="plots/MinEigenValue_Condition.png" width="800"/>
</p>

Key observations:

* The minimum eigenvalue is close to zero for shorter window lengths.
* The condition number is very large for small sample windows.
* As window size increases, the condition number declines, improving numerical stability.

A high condition number implies the covariance matrix is nearly singular, which leads to:

* Unstable inverse covariance matrices
* Extreme portfolio weights
* Sensitivity to small estimation errors

This directly explains why unconstrained minimum variance portfolios can become highly concentrated.

### **Window Length** Sensitivity : responsiveness-stability rade-off

The lower panels demonstrate that:

* Short estimation windows produce unstable covariance estimates.
* Larger windows improve stability but may ignore recent volatility changes.
* There is a trade-off between responsiveness and stability.

This justifies the use of **EWMA covariance**, which balances:

* Recent information weighting
* Stability of estimation


### Implications for Portfolio Construction

The EDA highlights three critical issues:

1. Strong systematic risk reduces effective diversification.
2. Covariance estimation is highly sensitive to sample size.
3. Ill-conditioned covariance matrices can produce unstable portfolio weights.

These findings motivate:

* Rolling window backtesting
* Time-varying covariance estimation (EWMA)
* Constrained optimization to control instability


## Portfolio Optimization Results

### Unconstrained Case

<p align="center">
  <img src="plots/unconstrained.png" width="800"/>
</p>

| Portfolio | Ann Return | Ann Vol | Sharpe   | CAGR       |
| --------- | ---------- | ------- | -------- | ---------- |
| Sample MV | 6.33%      | 12.88%  | 0.49     | 5.63%      |
| EWMA MV   | 8.39%      | 12.68%  | **0.66** | 7.85%      |
| Equal Wt  | **11.43%** | 17.75%  | 0.64     | **10.29%** |

In the unconstrained setting, the EWMA-based portfolio achieves the highest Sharpe ratio, demonstrating that time-varying covariance improves risk-adjusted performance. However, equal weighting delivers the highest return and CAGR, reflecting the strength of diversification and robustness against estimation error.

Unconstrained optimization significantly reduces volatility but often does so by concentrating weights in a few low-variance industries.


### Constrained Case

<p align="center">
  <img src="plots/constrained.png" width="800"/>
</p>

| Portfolio | Ann Return | Ann Vol | Sharpe   | CAGR       |
| --------- | ---------- | ------- | -------- | ---------- |
| Sample MV | 10.45%     | 16.74%  | 0.62     | 9.41%      |
| EWMA MV   | 9.85%      | 16.66%  | 0.59     | 8.78%      |
| Equal Wt  | **11.43%** | 17.75%  | **0.64** | **10.29%** |

Imposing weight constraints significantly improves the performance of the Sample MV portfolio. Returns increase substantially, while volatility rises moderately due to enforced diversification. The constrained portfolios are more stable and economically realistic.

Equal Weight remains highly competitive, slightly dominating in Sharpe and CAGR.

## Final Discussion

Unconstrained minimum variance portfolios achieve the lowest volatility because they aggressively minimize variance without regard to concentration risk. However, this often results in extreme allocations and sensitivity to estimation noise, leading to suppressed geometric growth (CAGR).

Adding constraints: $ 0 \le w_i \le $ MaxWeight - reduces overfitting, prevents excessive concentration, and improves diversification. This explains the large improvement in the constrained Sample MV portfolio.

From a practical perspective:

| Objective                     | Best Model            |
| ----------------------------- | --------------------- |
| Lowest Risk                   | Unconstrained MV      |
| Highest Return                | Equal Weight          |
| Best Sharpe (Unconstrained)   | EWMA MV               |
| Most Balanced & Implementable | Constrained Sample MV |

Equal weighting remains surprisingly strong due to its robustness and natural diversification. Constrained optimization provides a more realistic and stable alternative to theoretical minimum variance solutions.


## Future Work

Several extensions can further enhance this study:

* Incorporate transaction costs and turnover penalties
* Apply shrinkage covariance estimators (e.g., Ledoit–Wolf)
* Compare with risk-parity portfolios
* Introduce macroeconomic regime-based optimization
* Include drawdown-based risk measures
* Test alternative rebalancing frequencies