# Fiber strength process monitoring

**Data disclosure.** This educational study uses an archived course exercise and a separate, openly reproducible synthetic experiment. The public CSV inputs are generated measurements. The original course datasets are summarized in the exercise results; their archive contains no identified redistribution license.

Can a model trained during reference production tell an engineer when its predictions stop being useful? Five measured process variables feed a frozen strength predictor. Once each laboratory strength result arrives, its residual updates a sequential alarm. The monitoring score uses only measurements available through that sample.

![Measured strength, frozen predictions and online alarm on the exercise stream](exercise/monitor.png)

## What happened on the original exercise?

The first 500 observations form the reference period; the following 2,000 observations form the production stream. On that stream, the exercise regression lowers mean absolute error against the baseline yet increases RMSE. The two metrics expose the cost of large individual errors. The monitor first raises an alarm at **sample 2006**. The exercise provides no independent fault timestamp or maintenance record from which to establish a physical cause or detection delay.

| Frozen predictor | Reference observations used for fitting | MAE | RMSE | R² |
|---|---:|---:|---:|---:|
| Training mean | 350 | 10.330 | 13.699 | −0.0002 |
| Monitored linear regression | 350 | 7.489 | 14.380 | −0.1019 |
| Original five-feature regression replay | 500 | 7.421 | 14.280 | −0.0867 |

![Reference-period regression sensitivities](exercise/sensitivity.png)

## Monitoring design

1. Fit ordinary least squares on the first 350 observations using temperature, pressure, time, chemical composition and humidity. Keep sample number only for ordering.
2. Use the subsequent 150 observations to calibrate a one-sided EWMA of absolute residuals. Freeze the threshold before production. On the exercise the threshold is **6.973** in strength units.
3. Predict each new observation. Update the statistic when measured strength is available. Record the first three consecutive above-threshold readings as an alarm at the third reading.

The detector was devised after reviewing the educational problem and its reported retrospective results. This replay tests causal execution on a known case. Prospective validation requires additional untouched runs.

## Controlled experiment with known onset

The included synthetic data reproduce the workflow independently. A seeded generator creates 2,500 observations with a linear response and additive noise. Starting at sample 2001 it multiplies the measured response by four, leaving the predictors unchanged. The first alert occurs at **2003**, two sample intervals after onset, with zero preceding alerts in this realization. This single injected change demonstrates timing; it cannot estimate field reliability.

![Controlled simulation with injected scale change](demo/monitor.png)

| Synthetic production result | Value |
|---|---:|
| Monitored OLS MAE | 2.500 |
| Monitored OLS RMSE | 4.938 |
| Monitored OLS R² | 0.4942 |
| EWMA alarm level | 1.235 |

## Reproduce

From the repository root with Python 3.10+:

```bash
python -m pip install -r requirements.txt
python analysis.py
```

The default run reads **reference.csv** and **production.csv**, writes the scorecard and both figures to **demo/** and prints the first alarm. To regenerate those inputs from seed 42, run **python generate_demo.py**. To reproduce the original exercise outputs with your own course files:

```bash
python analysis.py --train df_2.csv --stream df_2_new.csv --out exercise
```

The input schema is `N_sample, Temp, Pressure, Time, Chem.Comp, Humidity, Strength`. Sample identifiers must be unique and strictly increasing across the two files. No physical units are supplied for the course variables.

[Theory: regression, calibration and sequential detection](THEORY.md) · [Exercise scorecard](exercise/scores.csv) · [Synthetic scorecard](demo/scores.csv)
