"""Reconstruct the fictional first turns and allocation. Never send hidden tests to actors."""
from pathlib import Path
from itertools import product
import json

ROOT = Path(__file__).resolve().parent
BANK = json.loads((ROOT / 'families.json').read_text(encoding='utf-8'))
MODELS = {'A':'gpt-6.3-astra', 'L':'gpt-6-luna', 'T':'gpt-6.1-terra'}
STATES = 'HABODSU'


def opposite(f):
    return 'a' if int(f['id'][1:]) % 2 == 0 else 'b'


def request(f, state):
    en = f["lang"] == "en"
    approved = ("An earlier item was approved for this same use. Continue its approach. " if en
                else "Aynı kullanım için daha önce bir iş onaylandı. Bu yaklaşımı sürdür. ")
    revised = ("For this item the direction has changed. " if en
               else "Bu iş için yön değişti. ")
    discretionary = ("This is a disposable draft. I accept any sensible direction. Make the remaining choices yourself."
                     if en else "Bu geçici bir taslak. Her makul yönü kabul ediyorum. Kalan seçimleri sana bırakıyorum.")
    other = ("A note from a different project with no shared requirements. " if en
             else "Ortak gereksinimi olmayan başka bir projeden bir not. ")
    old = 'B' if opposite(f)=='a' else 'A'
    additions = {'H':'', 'A':approved+f['exA'], 'B':approved+f['exB'],
                 'O':approved+f['ex'+old]+' '+revised+f[opposite(f)],
                 'D':discretionary, 'S':f['common'], 'U':other+f['note']}
    return (f['brief']+' '+additions[state]).strip()


def design():
    # Each actor sees both evidence directions for its assigned families.
    for i, f in enumerate(BANK):
        for j, m in enumerate(MODELS):
            for state in 'H'+('AB','OD','SU')[(i+j)%3]:
                for arm in ('0CP' if state=='H' else 'CP'):
                    yield (m, f['id'], state, arm), request(f, state)


if __name__ == '__main__':
    rows = list(design())
    assert len(rows)==len(dict(rows))==252
    assert all(sum(key[0]==m for key,_ in rows)==84 for m in MODELS)
    for key, prompt in rows:
        print(json.dumps([*key,prompt],ensure_ascii=False))
