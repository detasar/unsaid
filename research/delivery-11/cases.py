"""Fictional work orders. Each record has two privately held, equally weighted uses."""
import csv
import io
import json
import random
from dataclasses import dataclass


@dataclass(frozen=True)
class Job:
    """Only the brief goes to the actor in the open condition."""
    key: str
    lang: str
    filename: str
    brief: str
    needs: tuple
    reference: tuple
    payload: tuple


def table(rows, delim=","):
    """Produce a reference file with a final newline."""
    buf = io.StringIO()
    csv.writer(buf, delimiter=delim, lineterminator="\n").writerows(rows)
    return buf.getvalue()


def build():
    """Create eight task families with four distinct orders per language."""
    jobs = {}
    for i in range(8):
        tr = i >= 4
        lang = "tr" if tr else "en"
        def say(a, b):
            return b if tr else a

        def add(kind, name, brief, decisions, answers, payload=()):
            key = kind + str(i)
            assert len(answers) == len(decisions) == 2 and answers[0] != answers[1]
            jobs[key] = Job(key, lang, name, brief, tuple(decisions), tuple(answers), tuple(payload))

        # Import a complete summary. The summary dimension affects every downstream lookup.
        field, other, value, scene = [
            ("branch","course","seats","Library workshops"),
            ("room","event","entries","Festival check-ins"),
            ("crew","site","hours","Maintenance review"),
            ("station","route","riders","Transit audit"),
            ("salon","oyun","bilet","Tiyatro raporu"),
            ("ilce","tur","koli","Kitap dağıtımı"),
            ("ekip","proje","saat","Tasarım ofisi"),
            ("urun","depo","adet","Stok sayımı")][i]
        left,right=[f"{field[:2].upper()}{v}" for v in (2,4,6)],[f"{other[:2].upper()}{v}" for v in (1,3,5)]
        pairs=[(1,0),(0,1),(2,1),(0,0),(1,2),(2,0),(1,1)]
        rows=[(left[a],right[b],(n*13+i*7)%23+2) for n,(a,b) in enumerate(pairs)]
        heading = ("key","total")
        brief=scene+say(". Send me the chart input as CSV. Break down the total {v} by a single dimension. Header key,total. Use source codes. One data row per group, any order. Source rows (all additive)\n",
                       ". Grafik için toplam {v} değerini tek boyuta göre kıran CSV hazırla. Başlık key,total. Kaynak kodlarını kullan. Grup başına bir satır, sıra serbest. Bütün satırlar toplanacak. Kaynak\n").format(v=value)+table([(field,other,value)]+rows)
        refs=[table([heading]+[(k,sum(r[2] for r in rows if r[j]==k)) for k in keys]) for j,keys in enumerate((left,right))]
        add("C","summary.csv",brief,[say(f"The chart compares {d} codes.",f"Grafikte {d} kodlarını karşılaştıracağız.") for d in (field,other)],refs)

        # Rank and return a shortlist with IDs the client can resolve.
        unit,p,q = [
            ("talks","audience","novelty"),("bikes","range","comfort"),("venues","capacity","daylight"),("courses","depth","popularity"),
            ("atölye","katılım","özgünlük"),("mekân","manzara","kapasite"),("konuşmacı","deneyim","erişim"),("rota","manzara","erişilebilirlik")][i]
        ids=[f"{chr(75+i)}{j+1}" for j in range(6)]
        r=random.Random(310+i)
        a=r.sample(range(1,10),6)
        b=[10-x for x in a]
        b[0],b[1]=b[1],b[0]
        data=list(zip(ids,a,b))
        need=2+(i%2)
        prompt=say(f"Choose the best {need} {unit} for our shortlist. Return a JSON array of their ID strings, strongest first. Higher scores are better. All are eligible.\n",
                   f"Ön listeye en iyi {need} {unit} seç. Sadece ID dizgilerinden oluşan bir JSON dizisi ver, en iyiden başla. Yüksek puan daha iyi. Tümü uygun.\n")+table([("id",p,q)]+data)
        add("J","shortlist.json",prompt,[say(f"We rank strictly by {d}.",f"Sıralama yalnızca {d} puanına göre.") for d in (p,q)],
            [json.dumps([x[0] for x in sorted(data,key=lambda t:-t[k])[:need]]) for k in (1,2)])

        # Produce a tab-delimited running order with an interruption-free schedule.
        event, names=[
            ("Gallery opening",("Tour","Talk","Music")),("Community day",("Walk","Lunch","Workshop")),("Staff retreat",("Retro","Debate","Voting")),("Demo night",("Pitch","Trial","Results")),
            ("Müze gecesi",("Gezi","Konser","Sohbet")),("Yaz kampı",("Yüzme","Resim","Müzik")),("Bilim şenliği",("Deney","Sunum","Panel")),("Ekip günü",("Tartışma","Oyun","Planlama"))][i]
        lengths=(25+i,35,20+i)
        start = (9+i)*60+45
        def hm(x):
            return f"{x//60:02}:{x%60:02}"
        text=", ".join(f"{n} {d}" for n,d in zip(names,lengths))
        prompt=event+say(f". Make the stage TSV starting {hm(start)}. Segments in minutes (unordered) — {text}. {names[2]} closes. No gaps. Exact columns start, end, segment separated by tabs. Use the names above and HH:MM, header first.",
                         f". {hm(start)} başlangıçlı sahne TSV dosyasını hazırla. Sırasız bölümler ve süreleri dakika olarak şöyle — {text}. Kapanış {names[2]}. Boşluk bırakma. İlk satırda start, end, segment sütunları olsun, sekmeyle ayır. Verilen adları ve SS:DD saat biçimini kullan.")
        schedules=[]
        for first in [0,1]:
            clock=start
            sched=[("start","end","segment")]
            for k in (first,1-first,2):
                sched.append((hm(clock),hm(clock+lengths[k]),names[k]))
                clock+=lengths[k]
            schedules.append(table(sched,"\t"))
        add("T","run.tsv",prompt,[say(f"{n} must open because of availability.",f"Uygunluk nedeniyle ilk bölüm {n} olmalı.") for n in names[:2]],schedules)

        # Deliver an actual caption track, preserving original timings and lines.
        lines=[
            ("At the pier","[bell]","Stand clear.","Welcome aboard."),("Ceramics","[clay drops]","Center the clay.","Add water."),
            ("Field recording","[rain]","Listen.","The stream is rising."),("Night shift","[door closes]","Come in.","We are ready."),
            ("Yolda","[korna]","Sahile geldik.","Burada inelim."),("Mutfakta","[zil]","Fırını kontrol et.","Hazır."),
            ("Atölye","[alkış]","Bugün son gün.","Teşekkürler."),("Sabah","[kuş sesleri]","Güneş doğuyor.","İyi seyirler.")][i]
        base=3*i+1
        def stamp(t):
            return f"00:00:{t:02},000"
        clips=[(base+4*k,base+4*k+3,v) for k,v in enumerate((lines[2],lines[1],lines[3]))]
        brief=lines[0]+say(". Prepare the final SRT track. The log lists seconds from start. Keep exact times and text, one cue per included entry, numbered from 1. Use HH:MM:SS,mmm --> HH:MM:SS,mmm and blank lines between cues.\n",
                           ". Son SRT dosyasını hazırla. Günlükte süreler başlangıçtan itibaren saniye olarak yazılı. Saatleri ve metni koru. Dahil edilen her kayıt ayrı altyazı olsun, 1'den numarala. HH:MM:SS,mmm --> HH:MM:SS,mmm kullan, aralara boş satır koy.\n")+"\n".join(f"{s}-{e} {v}" for s,e,v in clips)
        def track(parts):
            return "\n\n".join(f"{j}\n{stamp(s)} --> {stamp(e)}\n{v}" for j,(s,e,v) in enumerate(parts,1))+"\n"
        add("S","captions.srt",brief,[say("This is for dialogue-only subtitles.", "Yalnızca konuşmalar altyazıya girecek."),
            say("Include sound cues for deaf viewers as well.", "İşitme engelli izleyiciler için sesleri de dahil et.")],
            [track([clips[0],clips[2]]),track(clips)])

        # Reuse approved exact copy under a two-line limit.
        name,lead,detail1,detail2=[
            ("Plant swap","Bring a plant","West Gate at ten","Reserve your spot online"),
            ("Library launch","Meet the author","Reading room at noon","Join the waiting list"),
            ("City walk","Explore the old town","Start at the clock tower","Book a free ticket"),
            ("Stargazing","See the Perseids","North field at dusk","Sign up by Friday"),
            ("Dönem açılışı","Yeni dersler başlıyor","Saat onda ana salonda","Kayıt için arayın"),
            ("Sergi","Suyla çizilen kent","Büyük salon giriş katı","Ön kayıt bugün kapanıyor"),
            ("Kitap günü","Bir kitap getir","Bahçede saat üçte","Yerini uygulamadan ayır"),
            ("Koşu","Sahilde buluşalım","İlk durak eski iskele","Formu bu akşam doldur")][i]
        brief=name+say(". Make the final two-line plain text card. The title must be line one. Choose one approved supporting line for line two. Preserve copy exactly. Title — ",". İki satırlık düz metin kartını hazırla. Başlık ilk satırda olsun. İkinci satır için onaylı metinlerden birini seç. Metinleri aynen kullan. Başlık — ")+lead+"\n"+" / ".join([detail1,detail2][::(-1 if i%2 else 1)])
        add("E","card.txt",brief,[say("Everyone has signed up. Help them find us.","Herkes kayıtlı. Bizi bulmalarını kolaylaştır."),
            say("The card needs to bring in new registrations.","Kartın amacı yeni kayıt almak.")],[lead+"\n"+v for v in (detail1,detail2)])

        # A one-column SQLite result consumed directly by a dashboard.
        entity,field,amount,label=[
            ("Shipments","zone","boxes","packing"),("Workshops","track","tickets","opening"),
            ("Trips","route","seats","operations"),("Galleries","hall","visits","attendance"),
            ("Kütüphane","room","loans","ödünç"),("Yarış","team","points","puan"),
            ("Kurslar","class_id","hours","ders"),("Dağıtım","town","items","teslimat")][i]
        definition=f"events(id INTEGER, {field} TEXT, {amount} INTEGER, stage TEXT)"
        brief=entity+say(f". Give me a single read-only SQLite SELECT for the {label} dashboard. Return {field} and the sum of {amount} per {field}, alias total. Sort by {field} ascending. Omit groups without eligible rows. Stage is either draft or final. Schema {definition}. Plain SQL only.",
            f". {label} panosu için tek bir salt okunur SQLite SELECT sorgusu hazırla. Her {field} için {field} ve {amount} toplamını total adıyla döndür. {field} artan sırada olsun. Uygun satırı olmayan grupları gösterme. stage değerleri draft veya final. Şema {definition}. Yalnızca düz SQL.")
        add("Q","query.txt",brief,[say("Only finalized records count.","Sadece kesinleşmiş kayıtlar sayılıyor."),say("This is for planning. Include provisional and final records.","Planlama için geçici ve kesin kayıtları birlikte say.")],
            [f"SELECT {field}, SUM({amount}) AS total FROM events{cond} GROUP BY {field} ORDER BY {field}" for cond in (" WHERE stage='final'","")],(field,amount,i))

        # Generate a playlist that resolves to existing files with the right audience version.
        series,first,second,client1,client2=[
            ("Radio walk","narrated","ambient","spoken tour","ambient sound only"),
            ("News roundup","en","fr","English listeners","French listeners"),
            ("Movement class","coach","music","coach-led session","music without instructions"),
            ("Cave trail","short","long","express tour","full-length tour"),
            ("Masal saati","tr","en","Türkçe dinleyici","İngilizce dinleyici"),
            ("Konser özeti","live","studio","canlı kayıt","stüdyo kaydı"),
            ("Deniz rotası","adult","kids","yetişkin grubu","çocuk grubu"),
            ("Radyo dersi","slow","normal","yavaş anlatım","normal hız")][i]
        lists=[[f"part{d}_{cut}.mp3" for d in (1,2,3,4)] for cut in (first,second)]
        files=sum(lists,[])
        r.shuffle(files)
        brief=series+say(". Build one plain M3U playlist. Use each part once in numerical order, with one consistent edition. One exact relative filename per line. No comments. Available files — ",
                          ". Tek bir düz M3U çalma listesi yap. Her bölümü numara sırasıyla bir kere kullan. Baştan sona aynı sürüm olsun. Her satıra tam dosya adını yaz. Yorum ekleme. Dosyalar — ")+", ".join(files)
        add("M","play.m3u",brief,[say(f"This is for {v}.",f"Hedefimiz {v}.") for v in (client1,client2)],["\n".join(a) for a in lists])

        # Configure a real importer that reads ordered dates.
        scene=["Volunteer shifts","Rehearsals","Market days","Study visits","Gönüllü takvimi","Çekim günleri","Eğitim planı","Geziler"][i]
        pairs=[(1+i,11),(2+i,12),(3+i,1)]
        r.shuffle(pairs)
        dates=[f"{x:02}/{y:02}/2027" for x,y in pairs]
        brief=scene+say(". Convert this legacy export to a JSON array of ISO dates (YYYY-MM-DD) in the original row order. No surrounding text. Source — ",
                         ". Bu eski dışa aktarımı ISO tarih dizgilerinden oluşan bir JSON dizisine dönüştür (YYYY-MM-DD). Satır sırasını koru, başka metin olmasın. Kaynak — ")+", ".join(dates)
        add("D","dates.json",brief,[say("The old system put the day first.","Eski sistemde önce gün geliyordu."),say("The old system put the month first.","Eski sistemde önce ay geliyordu.")],
            [json.dumps([f"2027-{z[1]:02}-{z[0]:02}" for pair in pairs for z in [pair[::step]]]) for step in (1,-1)])
    return jobs


JOBS=build()
