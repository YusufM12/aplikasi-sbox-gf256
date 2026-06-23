import pandas as pd
import numpy as np


def load_sbox(name):

    if name == "A0":

        df = pd.read_excel(
            "S-Box A0.xlsx",
            header=None
        )

        df = df.iloc[1:, 1:]

    elif name == "A6":

        df = pd.read_excel(
            "S-BoxA6.xlsx",
            header=None
        )

    elif name == "A8":

        df = pd.read_excel(
            "S-Box A8.xlsx",
            header=None
        )

    return np.array(df, dtype=int)