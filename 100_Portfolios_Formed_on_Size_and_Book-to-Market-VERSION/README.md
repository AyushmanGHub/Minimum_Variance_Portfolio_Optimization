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

## Dataset

The data comes from the Kenneth R. French Data Library, using the 100 portfolios formed on size and book-to-market (10×10) series.

* Includes daily and monthly returns for 100 portfolios created from intersections of 10 size groups and 10 book-to-market groups.
* Sourced from the Fama-French website with publicly available CSV files.
* These portfolios are standard academic benchmarks for cross-sectional factor research and portfolio optimization.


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
| Sample MV | 7.75%      | 14.25%  | 0.54     | 6.93%      |
| EWMA MV   | 7.92%      | 13.44%  | **0.59** | 7.24%      |
| Equal Wt  | **11.20%** | 18.69%  | 0.60     | **9.86%**  |

In the unconstrained setting, the EWMA-based portfolio delivers the highest Sharpe ratio, showing that the time-varying covariance estimate improves risk-adjusted performance. Equal weighting still provides the highest return and CAGR, reflecting the robustness of a simple diversified benchmark against estimation error.

Unconstrained optimization reduces volatility, but it remains sensitive to covariance estimation and can produce concentrated portfolios.


### Constrained Case

<p align="center">
  <img src="plots/constrained.png" width="800"/>
</p>

| Portfolio | Ann Return | Ann Vol | Sharpe   | CAGR       |
| --------- | ---------- | ------- | -------- | ---------- |
| Sample MV | **11.07%** | 18.40%  | **0.60** | 9.77%      |
| EWMA MV   | 10.55%     | 18.29%  | 0.58     | 9.23%      |
| Equal Wt  | 11.20%     | 18.69%  | 0.60     | **9.86%**  |

Imposing weight constraints improves the performance of the Sample MV portfolio, bringing return and Sharpe ratio closer to the benchmark. Volatility increases compared to the unconstrained case because the portfolios are forced to diversify rather than concentrate on low-variance positions.

Equal Weight remains highly competitive, delivering the highest CAGR and matching the constrained Sample MV Sharpe ratio.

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