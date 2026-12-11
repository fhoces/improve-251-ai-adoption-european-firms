"""Step 2: the four columns of Table 2 (paper equation (1), lines 618 to 632,
and the Table 2 note). Columns 1 and 2: actual adoption, standard errors
clustered by country-sector-wave. Columns 3 and 4: the US-matched value from
step 1 (by default in place of actual adoption in the same OLS; with --iv as an
instrument for it). Standard errors of columns 3 and 4 come from step 3.

Writes OUT/table2_point.csv.
"""
import os
import pandas as pd
from common import parser, load, table2_columns, columns_to_frame

p = parser(__doc__)
p.add_argument("--out", required=True, help="output folder (must hold matched.csv from step 1)")
a = p.parse_args()
df = load(a.data)
m = pd.read_csv(os.path.join(a.out, "matched.csv")).set_index("row")["matched"]
cols = table2_columns(df, m, a)
columns_to_frame(cols, a).to_csv(os.path.join(a.out, "table2_point.csv"), index=False)
print("wrote", os.path.join(a.out, "table2_point.csv"))
