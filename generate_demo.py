"""Generate an original controlled simulation with a known measurement-scale change."""
import numpy as np
import pandas as pd
from analysis import FEATURES

if __name__=="__main__":
    rng=np.random.default_rng(42)
    x=rng.normal(size=(2500,5))
    y=x @ np.array([.6,.4,.2,2.4,-1.7])+rng.normal(0,.85,len(x))
    y[2000:]*=4
    frame=pd.DataFrame(x,columns=FEATURES)
    frame.insert(0,"N_sample",np.arange(1,2501))
    frame["Strength"]=y
    frame.iloc[:500].to_csv("reference.csv",index=False)
    frame.iloc[500:].to_csv("production.csv",index=False)
