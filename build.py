from pathlib import Path
import pandas as pd
import json
import workbook
df=pd.read_csv('ridership.csv')
wide=df.pivot(index='Date',columns='Service',values='Trips')[df.Service.unique()]
assert all(n.startswith('Rapid') for n in wide.columns[:2])
records=[list(wide.columns)]+wide.reset_index().values.tolist()
Path('index.html').write_text(Path('view.template').read_text().replace('DATA_HERE',json.dumps(records,separators=(',',':'))))
