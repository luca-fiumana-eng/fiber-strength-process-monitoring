"""Frozen regression and sequential monitoring of fiber strength."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

FEATURES = ["Temp", "Pressure", "Time", "Chem.Comp", "Humidity"]


def monitor(errors, start, alpha):
    state = start
    values = []
    for error in errors:
        state = (1-alpha)*state + alpha*abs(error)
        values.append(state)
    return np.array(values)


def run(train, stream, out):
    out.mkdir(exist_ok=True, parents=True)
    for frame in [train, stream]:
        if not np.isfinite(frame[FEATURES+["Strength","N_sample"]]).all().all():
            raise ValueError("Non-finite process measurement")
    order = pd.concat([train.N_sample, stream.N_sample])
    if not order.is_monotonic_increasing or not order.is_unique or len(train)!=500:
        raise ValueError("Expected 500 reference samples followed by ordered, unique observations")
    fit, calibration = train.iloc[:350], train.iloc[350:]
    model = LinearRegression().fit(fit[FEATURES], fit.Strength)
    calibration_error = calibration.Strength - model.predict(calibration[FEATURES])
    start = np.mean(abs(fit.Strength-model.predict(fit[FEATURES])))
    history = monitor(calibration_error, start, .10)
    threshold = 1.25 * history.max()
    pred = model.predict(stream[FEATURES])
    errors = stream.Strength-pred
    trace = monitor(errors, history[-1], .10)
    above = trace > threshold
    triggered = pd.Series(above).rolling(3).sum().eq(3).to_numpy()
    idx = np.flatnonzero(triggered)
    alarm = int(stream.N_sample.iloc[idx[0]]) if len(idx) else None
    full = LinearRegression().fit(train[FEATURES],train.Strength)
    predictions = {"Training mean": np.repeat(fit.Strength.mean(),len(stream)),
                   "OLS 350 (monitored)":pred, "OLS 500 (exercise replay)":full.predict(stream[FEATURES])}
    rows=[]
    for name,p in predictions.items():
        rows.append([name,mean_absolute_error(stream.Strength,p),np.sqrt(mean_squared_error(stream.Strength,p)),r2_score(stream.Strength,p)])
    table=pd.DataFrame(rows,columns=["model","MAE","RMSE","R2"])
    table.to_csv(out/"scores.csv",index=False)
    print(table.to_string(index=False), "\nThreshold:",threshold,"First alarm:",alarm)
    fig,axes=plt.subplots(2,1,figsize=(11,6),sharex=True,layout="constrained")
    x=stream.N_sample
    axes[0].plot(x,stream.Strength,color="#334c69",lw=.6,label="Measured")
    axes[0].plot(x,pred,color="#e6953c",lw=.6,label="Frozen OLS")
    axes[1].plot(x,trace,color="#007e79",label="EWMA of absolute residual")
    axes[1].axhline(threshold,color="#ae4634",ls="--",label="Calibration threshold")
    for ax in axes:
        if alarm is not None: ax.axvline(alarm,color="#202832",ls=":",label=f"First alert: {alarm}")
        ax.legend(loc="upper left",ncol=3,fontsize=8)
    axes[0].set_ylabel("Strength (dataset units)")
    axes[1].set(xlabel="Production sample",ylabel="Smoothed absolute error")
    fig.suptitle("Frozen predictions and sequential residual monitoring")
    fig.savefig(out/"monitor.png",dpi=150)
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,4),layout="constrained")
    ax.barh(FEATURES,model.coef_*fit[FEATURES].std(),color="#007e79")
    ax.axvline(0,color="black",lw=.7)
    ax.set(title="OLS sensitivity over the reference period",xlabel="Predicted change per one training standard deviation")
    fig.savefig(out/"sensitivity.png",dpi=150)
    plt.close(fig)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--train",default="reference.csv")
    p.add_argument("--stream",default="production.csv")
    p.add_argument("--out",type=Path,default=Path("demo"))
    args=p.parse_args()
    run(pd.read_csv(args.train),pd.read_csv(args.stream),args.out)
