import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
import tempfile

def run_code(df, code):

    local_vars = {
        "df": df,
        "pd": pd,
        "np": np,
        "plt": plt,
        "sns": sns
    }

    try:
        plt.clf()  # clear previous plots

        exec(code, {}, local_vars)

        fig = plt.gcf()

        if fig.get_axes():  # if plot exists
            with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as f:
                plt.savefig(f.name, bbox_inches="tight")
                plt.close()
                return {"type": "image", "data": f.name}

        if "result" in local_vars:
            res = local_vars["result"]

            if isinstance(res, pd.DataFrame):
                return {"type": "dataframe", "data": res}

            return {"type": "text", "data": str(res)}

        return {"type": "text", "data": "Execution complete"}

    except Exception as e:
        return {"type": "text", "data": f"Execution Error: {str(e)}"}