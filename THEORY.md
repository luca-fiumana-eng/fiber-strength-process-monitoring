# Regression, calibration and sequential detection

## Predicting an individual measurement

For sample t, the design row contains an intercept and five process measurements. The target is fiber strength in the source dataset's units. Ordinary least squares estimates the coefficient vector that minimizes the sum of squared reference residuals:

$$
\hat\beta=\arg\min_b\sum_{t=1}^{350}(y_t-x_t^\top b)^2.
$$

Temperature, pressure, time, chemical composition and humidity enter simultaneously. A coefficient is a conditional slope. Multiplying it by the reference feature standard deviation gives the change in predicted strength for a typical input movement while holding other inputs fixed. Correlated inputs can destabilize individual slopes. These associations do not identify causal process settings.

## Build a reference before monitoring

Fit the production estimator on samples 1–350. Predict samples 351–500 with frozen coefficients. Reserve this contiguous block to calibrate the monitor under the assumed reference process. A separate 500-sample fit reproduces the exercise regression and is scored only as a comparator. The baseline uses the fit-period target mean for every future observation.

## What changes when the prediction becomes unreliable?

Once the measured target arrives, compute the residual e = observed − predicted. A change in scale can leave the mean signed residual close to zero. Absolute residuals detect growth in error magnitude in either direction. A causal exponentially weighted moving average (EWMA) accumulates evidence:

$$
s_t=(1-\alpha)s_{t-1}+\alpha |e_t|,\qquad \alpha=0.10.
$$

A residual k steps old has coefficient 0.1 × 0.9ᵏ. Its influence halves in about 6.6 observations. Initialize with the fit-period mean absolute error, process the calibration block and carry its final state into production. Set the alarm level to 1.25 times the largest calibration statistic. Signal on the **third** consecutive production exceedance. A three-sample persistence rule suppresses isolated peaks and adds detection latency. The rule is a heuristic; a calibration maximum from 150 serially ordered samples does not determine a guaranteed false-alarm probability.

## Assessing performance

MAE measures typical absolute error in strength units. RMSE gives larger misses more influence. R² compares squared error with variation around the evaluation sample's mean:

$$
R^2=1-\frac{\sum_t(y_t-\hat y_t)^2}{\sum_t(y_t-\bar y)^2}.
$$

Negative R² means a retrospective constant equal to the evaluation-period mean would have lower squared error. The deployable baseline must use a mean available before production. Model performance and alarm performance answer different questions. A fault log is required to label a real alarm as a true or false positive. In the simulation, sample 2001 is the first affected reading, so the first post-change alarm can be timed against it. A strength measurement arriving late delays the corresponding alarm by the same amount.

## Operational interpretation

Inspect the measurement chain and operating conditions after an alarm. Changes in sensor gain, noise, input distribution and the process response can all affect residual magnitude. Recalibration from later observations and retrospective segmentation require separate validation before use in production.
