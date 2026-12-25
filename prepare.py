"""Run with Python 3 and pandas. Pass a local copy of the official CSV to reproduce a snapshot."""
import sys
import pandas as pd

source = 'https://storage.data.gov.my/transportation/ridership_headline.csv'
names = dict(bus_rkl='Rapid Bus KL', bus_rpn='Rapid Bus Penang',
             rail_lrt_ampang='LRT Ampang', rail_mrt_kajang='MRT Kajang',
             rail_lrt_kj='LRT Kelana Jaya', rail_monorail='KL Monorail',
             rail_mrt_pjy='MRT Putrajaya', rail_ets='KTMB ETS',
             rail_intercity='KTM Intercity', rail_komuter_utara='Komuter Utara',
             rail_tebrau='Shuttle Tebrau', rail_komuter='KTM Komuter')
data = pd.read_csv(sys.argv[1] if len(sys.argv)>1 else source,parse_dates=['date']).set_index('date')
dates = pd.date_range('2024-01-01','2026-11-30')
assert data.index.is_unique
wide = data.loc[dates[dates.month<=11], list(names)]
assert (wide>0).all().all() and (wide%1==0).all().all()
wide = wide.astype(int).rename(columns=names).rename_axis('Date')
long = wide.reset_index().melt('Date',var_name='Service',value_name='Trips')
long['Mode'] = long.Service.str.startswith('Rapid').map({True:'Bus', False:'Rail'})
long['Period'] = long.Date.dt.strftime('%Y')
long['Month'] = long.Date.dt.strftime('%m %b')
long['Day'] = long.Date.dt.strftime('%u %a')
long['Schedule'] = (long.Date.dt.weekday>=5).map({True:'Weekend',False:'Weekday'})
assert long.Trips.sum()==wide.sum().sum()
long.to_csv('ridership.csv',index=False)
for y,group in wide.groupby(wide.index.year):
    daily = group.sum(axis=1)
    print(y,daily.sum(),daily.mean(),daily.groupby(group.index.weekday>=5).mean(),daily.idxmax(),daily.max())
    print(group.mean().sort_values(ascending=False).head())
    print((group[group.index.weekday>=5].mean()/group[group.index.weekday<5].mean()).sort_values().tail())
