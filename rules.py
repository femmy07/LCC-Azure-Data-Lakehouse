"""Reproducible fictional fixtures. No imports from any organisation."""
import csv
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COUNTS = dict(departments=20, members=2000, attendance=50000, finance=20000,
              visitors=5000, workers=350, digital=15000, registrations=8000, assets=500)
LABELS = ['Administration','Finance','Multimedia','Digital Communications','Hospitality',
          'Welcome','Facilities','Outreach','Music','Training','Community','IT','Logistics',
          'Transport','Creative Arts','Events','Publishing','Support','Projects','Operations']
TYPES = dict(departments=LABELS, members=['North','South','East','West','Central'],
 attendance=['Sunday service','Midweek','Prayer','Conference'],
 finance=['Offering','Donation','Programme cost','Operating cost'],
 visitors=['Walk-in','Referral','Website','Outreach'], workers=['Regular','Reserve'],
 digital=['YouTube','Facebook','Website'], registrations=['Conference','Workshop','Retreat'],
 assets=['Audio','Video','Network','Computer','Furniture'])
PERSON={'attendance','workers','registrations'}
NUMERIC=dict(finance='amount_pence', digital='views', assets='cost_pence')

def fields(table):
    return ['id','event_date','category'] + ([] if table=='departments' else ['department_id']) + (
        ['member_id'] if table in PERSON else []) + ([NUMERIC[table]] if table in NUMERIC else [])

def number(raw,minimum=1):
    if not raw.isascii() or not raw.isdecimal() or len(raw)>18 or int(raw)<minimum:
        raise ValueError('invalid number')
    return int(raw)

def clean(table,raw,departments,members):
    row=[v.strip() for v in raw]
    row[0]=number(row[0])
    try:
        day=date.fromisoformat(row[1])
        if day.isoformat()!=row[1] or not 2022<=day.year<=2026: raise ValueError
    except ValueError: raise ValueError('invalid date') from None
    canonical=next((s for s in TYPES[table] if s.casefold()==row[2].casefold()),None)
    if not canonical: raise ValueError('invalid category')
    row[2]=canonical
    if table!='departments':
        row[3]=number(row[3])
        if row[3] not in departments: raise ValueError('unknown department')
    if table in PERSON:
        row[4]=number(row[4])
        if row[4] not in members: raise ValueError('unknown member')
        if row[1]<members[row[4]]: raise ValueError('before join date')
    if table in NUMERIC: row[-1]=number(row[-1],0)
    return tuple(row)

def export(path,header,rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)

