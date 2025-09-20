#!/usr/bin/env python3

"""Convert JMdict XML to small custom SQL database"""

import sys
import sqlite3
import xml.etree.ElementTree as ET

def create_db(path):
    db = sqlite3.connect(path)
    cur = db.cursor()
    cur.execute('CREATE TABLE IF NOT EXISTS entries(token TEXT, reading TEXT, gloss TEXT)')
    db.commit()
    return db

def import_jmdict(xml_path, db_path):
    db = create_db(db_path)
    cur = db.cursor()
    tree = ET.parse(xml_path)
    root = tree.getroot()
    for entry in root.findall('entry'):
        # Find first keb (kanji element) or use reading only.
        keb = entry.find('k_ele/keb')
        reb = entry.find('r_ele/reb')
        gloss_e = entry.find('sense/gloss')
        token = (keb.text if keb is not None else (reb.text if reb is not None else ''))
        reading = reb.text if reb is not None else ''
        gloss = gloss_e.text if gloss_e is not None else ''
        if token:
            cur.execute('INSERT INTO entries(token, reading, gloss) VALUES (?, ?, ?)', (token, reading, gloss))
    db.commit()
    db.close()

if __name__ == '__main__':
    if len(sys.argv) != 3:
        print('Usage: import_jmdict.py JMdict.xml JMdict.db')
        sys.exit(1)
    import_jmdict(sys.argv[1], sys.argv[2])
