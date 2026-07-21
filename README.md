# **Minimum Variance - Portfolio Optimization**

## Problem Statement

This project studies **minimum variance portfolio optimization** on a sparse panel of Nifty 100 stock returns and compares it with a simple **Equal Weight (1/N)** benchmark.

The main challenge in this dataset is **missing and uneven history across stocks**. A full-sample covariance approach is not reliable because many stocks do not have complete observations over the same window. The project therefore focuses on building portfolios in a way that is more robust to sparse data.

The main questions are:

* Does minimum variance optimization outperform equal weighting?
* Does **EWMA covariance** improve results relative to sample covariance?
* Do **weight constraints** improve portfolio stability and performance?
* How should sparse data be handled in a rolling optimization setup?

## 100 Portfolios Formed on Size and Book-to-Market Version

This repository also includes a parallel version of the same project built on the **100 Portfolios Formed on Size and Book-to-Market Version** dataset, located in the folder `100_Portfolios_Formed_on_Size_and_Book-to-Market-VERSION`.

That version follows the same overall portfolio optimization idea, but the dataset is much more suitable for classical covariance analysis because it is more complete and structurally stable than the sparse stock-level panel used in the main workflow here.

As a result, the Fama-French version includes additional analysis such as:

* eigenvalue-based exploration of correlation structure
* covariance matrix stability analysis
* minimum eigenvalue and condition number diagnostics
* interpretation of systematic risk through variance explained

In short:
* the **current README** focuses on the sparse Nifty 100 stock-based implementation
* the **100_Portfolios_Formed_on_Size_and_Book-to-Market-VERSION** folder contains the more classical industry-portfolio version, where eigenvalue and covariance diagnostics are more meaningful and were studied in detail

## Data

The analysis uses:

* Daily stock returns for estimation
* Monthly stock returns for out-of-sample backtesting

Because the return panel is sparse, each rolling optimization window keeps only stocks with sufficiently high data availability before estimating covariance and portfolio weights.

## Data Collection

The dataset was built through a simple end-to-end pipeline:

* The stock universe was defined from the Nifty 100 list stored in `resources/Nifty100Stocks.json`
* Historical price data for each stock was collected and saved as individual raw files in `resources/RawData/` using `Yahoo Finance`.
* The raw price series were cleaned and aligned into a common panel
* Daily returns and monthly returns were then computed from the cleaned price data
* The final processed files used in the optimization were exported to `data/StockReturns.csv` and `data/StockMonthlyReturns.csv`

This pipeline is implemented across the collection and preprocessing notebooks, mainly `01_DataCollection.ipynb`, with supporting processing utilities in `utils/`.

## Methodology

Three portfolio strategies are compared:

* **Sample Minimum Variance (Sample MV)**
* **EWMA Minimum Variance (EWMA MV)**
* **Equal Weight (1/N)**

Two optimization settings are tested.

### Unconstrained Optimization

$$
\min_w \quad w' \Sigma w
$$

subject to:

$$
\sum_i w_i = 1
$$

### Constrained Optimization

$$
\min_w \quad w' \Sigma w
$$

subject to:

$$
\sum_i w_i = 1, \quad 0 \le w_i \le \text{MaxWeight}
$$

## Sparse Data Handling

To make the rolling optimization workable on sparse data, the estimation window was changed from a full-overlap approach to a **window-specific filtered universe**:

* Use a rolling window of about **270 trading days** (roughly 13 months)
* In each window, keep only stocks with at least **97% data availability**
* Fill the small remaining gaps after filtering
* Regularize the covariance matrix before optimization

This avoids dropping entire rows across all stocks and makes the covariance estimates more stable.

## Exploratory Data Analysis

The EDA in the current version is intentionally simple.

It includes:

* Price plots
* Return plots

No eigenvalue-based or covariance-stability analysis is included in the final workflow because the sparse and changing asset universe makes that interpretation less reliable for this version of the project.

### Returns

<p align="center">
  <img src="plots/Returns.png" width="800"/>
</p>

## Portfolio Optimization Results

### Unconstrained Case

<p align="center">
  <img src="plots/unconstrained.png" width="800"/>
</p>

| Portfolio    | Ann. Return | Ann. Volatility | Sharpe Ratio | CAGR   |
| ------------ | ----------- | --------------- | ------------ | ------ |
| Sample MV    | 17.44%      | 20.84%          | 0.84         | 15.73% |
| EWMA MV      | 19.52%      | 19.10%          | 1.02         | 18.91% |
| Equal Weight | **27.05%**  | 22.66%          | **1.19**     | **27.46%** |

Key takeaways:

* Equal Weight gives the highest return, Sharpe ratio, and CAGR
* EWMA MV is the strongest optimized portfolio in the unconstrained setting
* Sample MV underperforms EWMA MV, suggesting more sensitivity to covariance estimation noise

### Constrained Case

<p align="center">
  <img src="plots/constrained.png" width="800"/>
</p>

| Portfolio    | Ann. Return | Ann. Volatility | Sharpe Ratio | CAGR   |
| ------------ | ----------- | --------------- | ------------ | ------ |
| Sample MV    | 25.02%      | 19.43%          | 1.29         | 25.75% |
| EWMA MV      | 26.84%      | 20.71%          | **1.30**     | **27.71%** |
| Equal Weight | **27.14%**  | 22.85%          | 1.19         | 27.51% |

Key takeaways:

* Both optimized portfolios improve substantially after imposing weight constraints
* EWMA MV achieves the highest Sharpe ratio and highest CAGR
* Equal Weight still delivers the highest annualized return
* Constraints make the optimized portfolios more stable and practically implementable

## Overall Conclusion

The main finding is that **constraints matter a lot** in this sparse-data setting.

In the unconstrained case, Equal Weight is the best overall performer and remains hard to beat because it is naturally diversified and does not depend on noisy covariance estimates.

In the constrained case, **EWMA Minimum Variance** becomes the strongest risk-adjusted strategy, delivering the best Sharpe ratio and the best CAGR. This suggests that combining:

* sparse-data filtering
* time-varying covariance estimation
* practical weight bounds

produces more robust portfolio construction than naive unconstrained minimum variance optimization.

## Repository Structure

* `01_DataCollection.ipynb` - data collection and raw data preparation
* `02_EDA.ipynb` - price and return visualizations
* `03_Portfolio_Optimization.ipynb` - rolling minimum variance backtests
* `data/` - processed return data used in optimization
* `resources/` - raw and intermediate stock data
* `plots/` - output figures used in the README

## Future Work

Possible next steps:

* Include transaction costs and turnover analysis
* Test shrinkage covariance estimators such as Ledoit-Wolf
* Compare against risk parity and other portfolio construction methods
* Explore alternative rebalancing frequencies
* Add robustness checks for different sparse-data thresholds and window lengths
