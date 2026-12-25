"""Build the Tableau package from the tidy daily CSV."""
import csv, zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from tableauhyperapi import HyperProcess, Telemetry, Connection, CreateMode, TableDefinition, TableName, SqlType, escape_string_literal
from xml.etree import ElementTree as ET
fields=next(csv.reader(open('ridership.csv')))
types=['date','string','integer']+['string']*5
columns=''.join(f'<column datatype="{t}" name="[{n}]" role="{"measure" if n=="Trips" else "dimension"}" type="{"quantitative" if n=="Trips" else "nominal"}"/>' for n,t in zip(fields,types))
columns+='<column caption="Trips per day" datatype="real" name="[Daily]" role="measure" type="quantitative"><calculation class="tableau" formula="SUM([Trips]) / COUNTD([Date])"/></column>'
schema=''.join(f'<column datatype="{t}" name="{n}" ordinal="{i}"/>' for i,(n,t) in enumerate(zip(fields,types)))
xml=f'''<workbook source-build="10.5.0 (10500.18.0109.1050)" version="10.5" source-platform="mac" xmlns:user="http://www.tableausoftware.com/xml/user">
<datasources><datasource caption="Malaysia ridership" inline="true" name="textscan.move" version="10.5">
<connection class="textscan" directory="Data" filename="ridership.csv" header="yes" separator="," charset="UTF-8">
<relation name="ridership" table="[ridership#csv]" type="table"><columns header="yes" separator=",">{schema}</columns></relation></connection>{columns}
<extract enabled="true">
<connection class="hyper" dbname="Data/Extracts/ridership.hyper" schema="Extract" tablename="Extract" access_mode="readonly" authentication="auth-none">
<relation name="Extract" table="[Extract].[Extract]" type="table"/>
</connection></extract></datasource></datasources><worksheets>'''
def key(n):
    return 'usr:Daily:qk' if n=='Daily' else f'none:{n}:nk'
def ref(n):
    return f'[textscan.move].[{key(n)}]'
zones=''
for i,(name,dim,color,mark,x,y,w,h) in enumerate([
('Daily trips by month','Month','Period','Line',0,10000,58000,45000),
('Daily trips by day of week','Day','Period','Line',0,55000,58000,45000),
('Daily trips by service','Service','Mode','Bar',58000,10000,42000,90000)],1):
    instances=''.join(f'<column-instance column="[{n}]" derivation="{"User" if n=="Daily" else "None"}" name="[{key(n)}]" pivot="key" type="{"quantitative" if n=="Daily" else "nominal"}"/>' for n in dict.fromkeys([dim,color,'Daily','Service','Period','Schedule']))
    filters=''.join(f'<filter class="categorical" column="{ref(n)}"><groupfilter function="level-members" level="[{key(n)}]"/></filter>' for n in ['Service','Period','Schedule'])
    rows,cols=ref('Daily'),ref(dim)
    sort=''
    if i==3:
        rows,cols=cols,rows
        sort=f'<sort class="computed" column="{rows}" direction="DESC" using="{cols}"/>'
    xml+=f'''<worksheet name="{name}"><table><view><datasources><datasource caption="Malaysia ridership" name="textscan.move"/></datasources>
    <datasource-dependencies datasource="textscan.move">{columns}{instances}</datasource-dependencies>{filters}{sort}<aggregation value="true"/></view>
    <style/><panes><pane><view><breakdown value="auto"/></view><mark class="{mark}"/><encodings><color column="{ref(color)}"/></encodings></pane></panes>
    <rows>{rows}</rows><cols>{cols}</cols></table></worksheet>'''
    zones+=f'<zone h="{h}" id="{i}" name="{name}" w="{w}" x="{x}" y="{y}"/>'
for i,n in enumerate(['Service','Period','Schedule']):
    zones+=f'<zone h="9400" id="{4+i}" name="Daily trips by month" param="{ref(n)}" type="filter" mode="checkdropdown" w="32000" x="{i*33000}" y="0"/>'
xml+=f'''</worksheets><dashboards><dashboard name="Malaysia on the Move"><style/><size sizing-mode="fixed" maxheight="760" minheight="760" maxwidth="1200" minwidth="1200"/><zones>{zones}</zones></dashboard></dashboards></workbook>'''
root=ET.fromstring(xml)
assert len(root.findall('.//worksheet'))==3
assert root.get('source-build')
for sheet in root.findall('./worksheets/worksheet'):
    filters = sheet.findall('./table/view/filter/groupfilter')
    assert len(filters) == 3
    assert all(f.get('function') == 'level-members' for f in filters)
    assert {f.get('level') for f in filters} == {'['+key(n)+']' for n in ('Service','Period','Schedule')}
# Package a materialised copy for Tableau Public. The CSV remains the refresh source.
sql_types = {'date': SqlType.date(), 'string': SqlType.text(), 'integer': SqlType.big_int()}
table = TableDefinition(TableName('Extract','Extract'), [
    TableDefinition.Column(n,sql_types[t]) for n,t in zip(fields,types)])
with TemporaryDirectory() as folder, HyperProcess(Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU, parameters={"use_tcp_port":"auto"}) as hyper:
    db = Path(folder) / 'ridership.hyper'
    source = escape_string_literal(str(Path('ridership.csv').resolve()))
    with Connection(hyper.endpoint, str(db), CreateMode.CREATE_AND_REPLACE) as conn:
        conn.catalog.create_schema('Extract')
        conn.catalog.create_table(table)
        conn.execute_command(f"COPY {table.table_name} FROM {source} WITH (FORMAT CSV, HEADER)")
        with open('ridership.csv') as data:
            records = list(csv.DictReader(data))
        count, trips = conn.execute_list_query('SELECT COUNT(*), SUM("Trips") FROM "Extract"."Extract"')[0]
        assert count == len(records) and trips == sum(int(r['Trips']) for r in records)
    with zipfile.ZipFile('Malaysia-on-the-Move.twbx','w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('Malaysia on the Move.twb',xml)
        z.write('ridership.csv','Data/ridership.csv')
        z.write(db,root.find('./datasources/datasource/extract/connection').get('dbname'))
