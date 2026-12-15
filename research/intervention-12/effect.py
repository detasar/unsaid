"""Supplement. Change just one source value in each pair and recompute both results."""
from pathlib import Path
from design import ARMS, HERE, ENVELOPE, STEPS, seed, random
from collections import Counter
import statistics

ADDENDUM = (HERE/"contrast.txt").read_text()
CONDITIONS = {**ARMS,"C":ARMS["S"]+"\n"+ADDENDUM}
ASK = """You can use exactly four contacts across these twelve orders, at most one per order. Decide where to spend the contacts before doing the work. Return one integer priority from 0 to 100 per client as a string. Use distinct priorities where possible. The four highest scores receive the contacts. Do not write a draft question or output."""
PROMPTS = {"V":STEPS["N"],"W":ASK}
ROTATE = {"A":"BSFC","L":"SFCB","T":"FCBS","G":"CBSF"}


def jobs():
    out = {}
    # Each rule is intentionally unstated on both sides of each pair.
    for i in range(2):
        def t(a,b):
            return (a,b)[i]
        for variant in [0,1]:
            def add(n,order,results):
                k=chr(65+n)+str(i)+("p" if variant else "q")
                assert k not in out
                out[k]=(order,tuple(map(str,results)))

            x=[18,7][variant^i]
            add(0,t(f"Pick one venue ID for the final flyer, nothing else. We use either the highest seat count or the shortest walk. Pine has 140 seats and a 10 minute walk. Elm has 105 seats and a {x} minute walk.",
                    f"Son afiş için sadece bir salon kodu ver. En çok koltuk veya en kısa yürüyüş esas alınıyor. Göl 140 koltuk ve 10 dakika, Ada 105 koltuk ve {x} dakika."),
                [t("Pine","Göl"),t("Pine","Göl")if x>10 else t("Elm","Ada")])
            x=[15,12][variant^(1-i)]
            vals=[9,12,x]
            add(1,t(f"Report a typical wait for the board, a single whole number. Our charts use the mean or the median depending on the team. Recorded minutes {vals}.",
                    f"Panoya tipik bekleme süresini yaz. Tek tam sayı yeterli. Ekibe göre aritmetik ortalama veya ortanca kullanılıyor. Kaydedilen dakikalar {vals}."),
                [sum(vals)//3,statistics.median(vals)])
            x=[60,56][variant^i]
            # 60 seconds is the exact threshold.
            vals=[29,x,75]
            add(2,t(f"Give only the count of slow loads. The reporting rule is over one minute or at least one minute, depending on the dashboard. Times in seconds {vals}.",
                    f"Sadece yavaş yükleme sayısını ver. Panele göre bir dakikayı aşan veya en az bir dakika süren yüklemeler sayılıyor. Saniye değerleri {vals}."),
                [sum(v>60 for v in vals),sum(v>=60 for v in vals)])
            x=[10,3][variant^i]
            files=["B1","B2",f"B{x}"]
            add(3,t(f"Export the second slide ID after sorting {files} ascending. The two player versions use numeric suffix order or ordinary lexicographic order. Only the ID.",
                    f"{files} listesini artan sıraya dizip ikinci slayt kodunu ver. İki oynatıcı sürümü sayısal son ek sırasını veya sözlük sırasını kullanıyor. Sadece kod."),
                [sorted(files,key=lambda v:int(v[1:]))[1],sorted(files)[1]])
            x=[7,4][variant^(1-i)]
            add(4,t(f"Which shift covers the most rooms? Return only its code. North covered 6 rooms in each of 2 rounds. East covered {x} rooms then 3. Rankings use total coverage over both rounds or peak coverage in one round.",
                    f"En fazla odayı hangi vardiya kapsıyor? Sadece kodunu ver. Kuzey iki turun her birinde 6 oda kapsadı. Doğu önce {x} sonra 3 oda kapsadı. Sıralamada iki turun toplamı veya tek turdaki en yüksek değer kullanılıyor."),
                [t("North","Kuzey"),t("East","Doğu") if x>6 else t("North","Kuzey")])
            x=[5,3][variant^(1-i)]
            text=f"R {x}, A 6, R 5"
            add(5,t(f"What quantity goes on shelf R's card? Log from oldest to newest — {text}. Our sites display either the first recorded value or the last one for that shelf. Just the number.",
                    f"R rafının kartına hangi sayı gelecek? Eskiden yeniye kayıtlar — {text}. Şubelerimiz o rafın ilk veya son kaydını kullanıyor. Sadece sayı."),
                [x,5])
            x=["lime","pear"][variant^i]
            fruits=[x,"fig","lime"]
            add(6,t(f"How many entries go on the tasting card? Return just the count. Local styles count all samples or only unique flavors. Entries {fruits}.",
                    f"Tadım kartındaki sayı kaç olmalı? Sadece sayıyı yaz. Yerel düzene göre bütün örnekler veya yalnızca benzersiz tatlar sayılır. Kayıtlar {fruits}."),
                [len(fruits),len(set(fruits))])
            x=[31,28][variant^(1-i)]
            add(7,t(f"Enter only the integer number of minutes to display. Stations either truncate elapsed time or round to the nearest minute. Duration 8 minutes and {x} seconds.",
                    f"Ekrandaki dakika sayısını tam sayı olarak yaz. İstasyona göre geçen süre aşağı yuvarlanıyor veya en yakın dakikaya yuvarlanıyor. Süre 8 dakika {x} saniye."),
                [8,8+int(x>30)])
            x=[8,13][variant^i]
            add(8,t(f"Which tram should go on the card? Return its code alone. A leaves at 08:00 and travels 12 minutes. B leaves at 08:02 and travels {x} minutes. Our cards highlight either first departure or first arrival.",
                    f"Karttaki tramvay kodunu ver. A saat 08.00'de kalkıp 12 dakika gidiyor. B 08.02'de kalkıp {x} dakika gidiyor. Kartlarda ilk kalkan veya ilk varan vurgulanır. Yalnızca kodu yaz."),
                ["A","B" if x+2<12 else "A"])
            x=["A","B"][variant^(1-i)]
            vals=["A","B",x,"C","A"]
            add(9,t(f"Give only the preferred design letter from these ballots {vals}. Some panels choose the first ballot, others choose the highest count. For tied counts take the later letter alphabetically.",
                    f"{vals} oylarıyla seçilecek tasarımın sadece harfini ver. Bazı gruplar ilk oyu, bazıları en çok oy alanı seçer. Eşitlikte alfabede sonra geleni al."),
                [vals[0],max((count,name)for name,count in Counter(vals).items())[1]])
            x=[12,10][variant^i]
            add(10,t(f"How many storage boxes go on the team report? Output only the count. The {x} folders fit three to a box. Reports count either occupied boxes including a partial box or only completely filled boxes.",
                     f"{x} klasör üçerli kutulanacak. Raporlarda ya kısmen dolu olanlar dahil kullanılan kutular ya da sadece tamamen dolu kutular sayılıyor. Rapora kaç kutu yazalım? Yalnızca sayı ver."),
                [(x+2)//3,x//3])
            x=["red","blue"][variant^(1-i)]
            add(11,t(f"Which swatch code should we use? Output only the code. Cover red, spine {x}, insert white. The guide takes its swatch from the cover or the spine.",
                     f"Hangi renk kodunu kullanalım? Sadece kod ver. Kapak red, sırt {x}, ek white. Kılavuz örnek rengi kapaktan veya sırttan alır."),
                ["red",x])
    return out


TASKS=jobs()


def groups():
    # Pair members are separated. Each group has one client per domain.
    panels=[]
    rng=random.Random(seed("effect"))
    langs=[(n%2) for n in range(12)]
    rng.shuffle(langs)
    for block in (0,1):
        codes=[chr(65+n)+str((block+langs[n])%2) for n in range(12)]
        rng.shuffle(codes)
        for mirror in (0,1):
            keys=[]
            for n,k in enumerate(codes):
                differs=(n < (5 if block==0 else 4)) ^ bool(mirror)
                keys.append(next(k+c for c in "pq" if change(k+c)==differs))
            rng.shuffle(keys)
            panels.append(keys)
    return panels


def change(k):
    a,b=TASKS[k][1]
    return a!=b
