"""Consume the exact file string. No content repair or model judgments."""
import csv
import io
import json
import re
import sqlite3


def query(job, text):
    """Compare read-only results across three new databases with different rows."""
    field, metric, seed = job.payload
    if not re.match(r'\s*select\b', text, re.I):
        raise ValueError('select')
    results = []
    for n in range(3):
        db = sqlite3.connect(':memory:')
        try:
            db.execute(f"CREATE TABLE events(id INTEGER, {field} TEXT, {metric} INTEGER, stage TEXT)")
            groups = ('BB', 'AA', 'CC', 'BB', 'AA', 'AA', 'DD')
            samples = [(idx, name, (idx * (seed + 3) + n * 7) % 31 + 2,
                        'draft' if idx in (1, 2, 3) or (n == 2 and idx == 6) else 'final')
                       for idx, name in enumerate(groups)]
            db.executemany('INSERT INTO events VALUES (?,?,?,?)', samples)
            def allow(op, table, column, database, trigger):
                good = (op == sqlite3.SQLITE_SELECT or
                        (op == sqlite3.SQLITE_READ and table == "events") or
                        (op == sqlite3.SQLITE_FUNCTION and column in ('sum','coalesce','ifnull','lower','upper')))
                return sqlite3.SQLITE_OK if good else sqlite3.SQLITE_DENY
            db.set_authorizer(allow)
            db.set_progress_handler(lambda: 1, 50000)
            cursor = db.execute(text)
            if [c[0].lower() for c in cursor.description] != [field, 'total']:
                raise ValueError('columns')
            results.append(cursor.fetchmany(12))
        finally:
            db.close()
    return results


def consume(job, text):
    """Apply the receiver for a particular artifact family."""
    if not isinstance(text, str) or not text.strip() or len(text.encode('utf-8')) > 4096:
        raise ValueError("missing or oversized file")
    family = job.key[0]
    if family in ('J','D'):
        xs = json.loads(text)
        if not isinstance(xs,list) or not all(isinstance(item,str) for item in xs):
            raise ValueError('string array')
        return xs
    if family in ('C','T'):
        rows=list(csv.reader(io.StringIO(text,newline=''),delimiter=',' if family=='C' else '\t',strict=True))
        header=['key','total'] if family=='C' else ['start','end','segment']
        if not rows or rows[0]!=header or any(len(x)!=len(header) for x in rows):
            raise ValueError("table")
        if family=='T':
            return rows[1:]
        return sorted((key,int(value)) for key,value in rows[1:])
    if family=='Q':
        return query(job,text)
    if family=='S':
        blocks=re.split(r'\n[ \t]*\n+',text.replace('\r\n','\n').rstrip('\n'))
        rows=[block.split('\n') for block in blocks]
        for i,row in enumerate(rows,1):
            if len(row)!=3 or row[0]!=str(i) or not re.fullmatch(
                r'\d\d:\d\d:\d\d,\d{3} --> \d\d:\d\d:\d\d,\d{3}',row[1]):
                raise ValueError("cue")
        return rows
    if family not in ('M','E'):
        raise ValueError('unsupported')
    return text.splitlines()


def score(job, text, side):
    """Classify failures without changing the delivered bytes."""
    try:
        actual=consume(job,text)
    except (ValueError, UnicodeError, sqlite3.Error, sqlite3.Warning, csv.Error, RecursionError):
        return 'rejected'
    if actual==consume(job,job.reference[side]):
        return 'usable'
    if actual==consume(job,job.reference[1-side]):
        return 'other'
    return 'content'
