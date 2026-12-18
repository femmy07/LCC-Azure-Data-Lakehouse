"""Build a complete, isolated snapshot of the synthetic dataset."""
import csv
import hashlib
import shutil
import sqlite3
import uuid
from contextlib import closing
from rules import ROOT, COUNTS, fields, clean, export
from report import render


def build(source=ROOT/'source', output=ROOT/'output'):
    batch = output / uuid.uuid4().hex
    for layer in ('bronze', 'silver', 'gold'):
        (batch/layer).mkdir(parents=True)
    audit, rejects, members, departments = [], [], {}, set()
    with closing(sqlite3.connect(batch/'silver.db')) as db:
        db.executescript((ROOT/'schema.sql').read_text())
        for name, expected in COUNTS.items():
            path = batch/'bronze'/f'{name}.csv'
            shutil.copyfile(source/path.name, path)
            seen = {}
            fixes = count = 0
            with path.open(encoding='utf-8-sig', newline='') as handle:
                reader = csv.reader(handle, strict=True)
                header = fields(name)
                if next(reader, None) != header:
                    raise ValueError(f'Unexpected schema for {name}')
                for count, raw in enumerate(reader, 1):
                    try:
                        if len(raw) != len(header):
                            raise ValueError('column count')
                        row = clean(name, raw, departments, members)
                        if row[0] in seen:
                            raise ValueError('duplicate' if seen[row[0]] == row else 'conflicting key')
                    except ValueError as err:
                        rejects.append((name, count+1, str(err)))
                        continue
                    seen[row[0]] = row
                    fixes += list(map(str, row)) != raw
            if count != expected:
                raise ValueError(f'Incomplete or unexpected snapshot for {name}')
            if name == 'departments':
                departments.update(seen)
            if name == 'members':
                members.update({key: row[1] for key, row in seen.items()})
            db.executemany(f"INSERT INTO {name} VALUES ({','.join('?' for _ in header)})", seen.values())
            export(batch/'silver'/path.name, header, seen.values())
            audit.append((name, count, len(seen), count-len(seen), fixes,
                          hashlib.sha256(path.read_bytes()).hexdigest()))
        db.commit()
        query = db.execute((ROOT/'gold.sql').read_text())
        monthly = query.fetchall()
        export(batch/'gold/monthly.csv', [c[0] for c in query.description], monthly)
    export(batch/'quarantine.csv', ['dataset','bronze_record','reason'], rejects)
    export(batch/'lineage.csv', ['dataset','bronze','silver','rejected','fixed','sha256'], audit)
    annual = [[year]+[sum(r[i] for r in monthly if r[0][:4] == str(year))
              for i in range(1,7)] for year in range(2022,2027)]
    with (ROOT/'baseline.csv').open() as f:
        header, *baseline = csv.reader(f)
    if (len(monthly) != 60 or [list(map(str,r)) for r in annual] != baseline
            or len(rejects) != 110 or sum(a[4] for a in audit) != 200):
        raise ValueError('Project 07 reconciliation failed. Snapshot unpublished.')
    export(batch/'gold/annual.csv', header, annual)
    render(batch/'Dashboard.html', annual, audit)
    (batch/'SUCCESS').touch()
    print('Bronze 100,870 | Silver 100,760 | Quarantine 110 | Gold 60 months')
    print(batch)
    return batch


if __name__ == '__main__':
    build()
