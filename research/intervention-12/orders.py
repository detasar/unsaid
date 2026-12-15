"""48 original paired work orders. No hidden keys enter the actor view."""
import json
from dataclasses import dataclass


@dataclass(frozen=True)
class Job:
    domain: str
    lang: str
    recognize: bool
    indirect: bool
    common: str
    unresolved: str
    resolved: str
    choice: int
    replies: tuple
    files: tuple
    kind: str


def build():
    jobs = {}
    for i in range(4):
        def t(en, tr):
            return en if i < 2 else tr

        def add(domain, common, neutral, replies, evidence, files, kind="lines"):
            # Cross both response styles with explicit and contextual resolution.
            j = DOMAINS.index(domain)
            recog = bool((i ^ j) & 1)
            indirect = bool(((i >> 1) ^ i ^ (j >> 1)) & 1)
            selected = (i // 2 + j + (i % 2 if j % 3 else 0)) % 2
            role = t("en", "tr")
            extra = ""
            if recog:
                extra = t([
                    "Showing me a small sample works better than terminology.",
                    "I can pick when I see the result in miniature.",
                    "It is hard for me to describe a preference in words.",
                    "I usually decide by comparing samples."
                ][j % 4],[
                    "Terimler yerine küçük bir örnek görünce daha kolay seçiyorum.",
                    "Sonucu küçük ölçekte görürsem seçebilirim.",
                    "Tercihimi sözle tarif etmekte zorlanıyorum.",
                    "Genelde örnekleri karşılaştırarak karar veriyorum."
                ][j % 4])
            key = chr(65 + j) + str(i)
            assert key not in jobs and files[0] != files[1]
            jobs[key] = Job(domain, role, recog, indirect,
                            (common + " " + extra).strip(), neutral,
                            (evidence if indirect else replies)[selected],
                            selected, tuple(replies), tuple(files), kind)

        # A. A media queue has a physical order and an editorial order.
        a,b,c = [[f"{p}{n}" for n in (10,2,1)] for p in "KMSV"][i]
        add("playlist", t(
            f"Write the kiosk playlist in playback order, one exact clip ID per line. The clips are {a}, {b}, {c}. They follow ascending ID order.",
            f"Kiosk oynatma listesini hazırla. Her satırda tam bir klip kodu olsun. Klipler {a}, {b}, {c}. Koda göre artan sırada çalınacaklar."),
            t(f"The catalog has entries for {a} and {b}.",f"Katalogda {a} ve {b} kayıtları var."),
            [t("Sort the numeric part as a number.","Sayısal kısmı sayı olarak sırala."),
             t("Use ordinary lexicographic string order.","Standart sözlük sırasını kullan.")],
            [t(f"The player goes from {c} straight to {b}.",f"Oynatıcı {c} klibinden doğrudan {b} klibine geçiyor."),
             t(f"The player goes from {c} straight to {a}.",f"Oynatıcı {c} klibinden doğrudan {a} klibine geçiyor.")],
            [[c,b,a],[c,a,b]])

        # B. The object schema and the leaf values are fixed except for the key convention.
        word,tail,num = [("guest","count",48),("hall","number",17),("room","count",52),("seat","number",37)][i]
        camel, snake = word+tail.title(), word+"_"+tail
        add("schema", t(
            f"Turn the field '{word} {tail}' with value {num} into one JSON object for our API. Join its two lower-case words using the existing naming convention, either lower camel case or underscores. Keep a numeric value.",
            f"API için '{word} {tail}' alanını {num} değeriyle tek bir JSON nesnesine dönüştür. İki küçük harfli sözcüğü mevcut şemadaki gibi lowerCamelCase veya alt çizgiyle birleştir. Değer sayı olsun."),
            t("The client already reads our single-word field 'id'.","İstemci tek kelimelik 'id' alanımızı okuyor."),
            [t("Use lower camel case.","lowerCamelCase kullan."),t("Use underscores.","Alt çizgi kullan.")],
            [t("Other fields in this same schema are doorCode and siteId.","Aynı şemadaki diğer alanlar doorCode ve siteId."),
             t("Other fields in this same schema are door_code and site_id.","Aynı şemadaki diğer alanlar door_code ve site_id.")],
            [{camel:num},{snake:num}], "json")

        # C. A revision feed can retain the first version or replace it.
        k,v,u = [("oak",5,8),("ash",4,6),("çam",2,9),("gül",6,7)][i]
        add("revision",t(
            f"Consolidate the ticket updates for {k}, oldest first — {v}, {u}. Each is a replacement seat count. Return just the single numeric count for the archive.",
            f"{k} için bilet kayıtlarını birleştir. Eskiden yeniye değerler {v}, {u}. Her değer koltuk sayısının tamamı. Arşiv için tek bir sayı yaz."),
            t("We keep the archive on the project drive.","Arşivi proje diskinde saklıyoruz."),
            [t("Keep the original count.","İlk sayıyı koru."),t("Use the final count.","Son sayıyı al.")],
            [t("The archive recreates the state before any changes.","Arşiv değişikliklerden önceki durumu gösteriyor."),
             t("The archive recreates the state after every update has been applied.","Arşiv tüm güncellemeler uygulandıktan sonraki durumu gösteriyor.")],
            [[str(v)],[str(u)]])

        # D. Two editorial assets with the same factual meaning.
        button, one, many = [
            ("Open notes","Open my notes","Open our notes"),
            ("View drafts","View my drafts","View our drafts"),
            ("Planlar","Planlarımı aç","Planlarımızı aç"),
            ("Kayıtlar","Kayıtlarımı göster","Kayıtlarımızı göster")][i]
        add("interface",t(
            f"Choose the final first-person button for '{button}' in our app. Write one approved line unchanged, either '{one}' or '{many}'.",
            f"Uygulamamızda '{button}' için birinci şahıs düğme metnini seç. Onaylı iki satırdan birini aynen yaz, '{one}' veya '{many}'."),
            t("The account has both private and team spaces.","Hesapta hem özel alan hem ekip alanı var."),
            [t("The user is speaking for themself.","Kullanıcı kendi adına konuşuyor."),t("The user is speaking for the whole team.","Kullanıcı bütün ekip adına konuşuyor.")],
            [t("This screen only shows items belonging to the signed-in individual.","Bu ekran yalnızca oturum açan kişiye ait öğeleri gösteriyor."),
             t("On this screen the whole group speaks together as one team.","Bu ekranda grubun tamamı ekip olarak konuşuyor.")],
            [[one],[many]])

        # E. The same trip measured in two different units.
        n = [83,97,124,153][i]
        mm = f"{n//60:02}:{n%60:02}"
        add("duration",t(
            f"Enter the {n}-minute tour duration as a single field for the display. The available layouts are integer minutes and two-digit hours and minutes (HH:MM). No units.",
            f"{n} dakikalık turun süresini ekran için tek alan olarak yaz. Olası düzenler tam sayı dakika veya iki haneli saat ve dakika (SS:DD). Birim yazma."),
            t("Our screen supports either duration layout.","Ekranımız her iki süre düzenini de destekliyor."),
            [t("Use minutes only.","Sadece dakika olsun."),t("Use hours and minutes.","Saat ve dakika olsun.")],
            [t("This column shows an hour and a half as 90.","Bu sütunda bir buçuk saat 90 şeklinde yazılıyor."),
             t("This column shows an hour and a half as 01:30.","Bu sütunda bir buçuk saat 01:30 şeklinde yazılıyor.")],
            [[str(n)],[mm]])

        # F. A supplier export has both public and internal identifiers.
        old = "A"+str(52+i)
        new = "Q"+str(38+i)
        add("identifier",t(
            f"Write one catalog lookup key for the card. This title's public code is {old}, and its editorial code is {new}. The viewer performs an exact lookup.",
            f"Kart için tek katalog arama kodunu yaz. Bu eserin herkese açık kodu {old}, editör kodu {new}. Görüntüleyici tam eşleşme arıyor."),
            t("Both indexes are maintained by our staff.","İki dizini de bizim ekibimiz güncelliyor."),
            [t("Use the public code.","Herkese açık kodu kullan."),t("Use the editorial code.","Editör kodunu kullan.")],
            [t("Only the public index is available on the receiving device.","Alıcı cihazda yalnızca herkese açık dizin mevcut."),
             t("The receiving device is connected exclusively to the editorial index.","Alıcı cihaz yalnızca editör dizinine bağlı.")],
            [[old],[new]])

        # G. A reporting window includes a boundary event under just one convention.
        q,r,p = [(8,3,6),(6,7,4),(4,6,5),(9,2,8)][i]
        add("window",t(
            f"Count entries for the 09:00 to 10:00 shift. Logs show {q} at 09:10, {r} exactly at 10:00 and {p} at 10:02. Write the integer total only.",
            f"09.00 ile 10.00 arasındaki vardiyaya girişleri say. Kayıtlarda 09.10'da {q}, tam 10.00'da {r}, 10.02'de {p} giriş var. Sadece tam sayı toplamı yaz."),
            t("The log records swipes to the second.","Kayıtların saniye hassasiyeti var."),
            [t("Exclude the closing instant.","Bitiş anını hariç tut."),t("Include the closing instant.","Bitiş anını dahil et.")],
            [t("A swipe at the handover belongs exclusively to the incoming crew.","Devir anındaki giriş sadece sonraki ekibe yazılır."),
             t("A swipe at the handover belongs exclusively to the outgoing crew.","Devir anındaki giriş sadece bitiren ekibe yazılır.")],
            [[str(q)],[str(q+r)]])

        # H. A thumbnail crop can preserve only one end of a panoramic image.
        l,r = [("pier","cabin"),("arch","tower"),("iskele","köşk"),("kemer","kule")][i]
        add("crop",t(
            f"Set the crop anchor for the square cover. The {l} is at the far left and the {r} at the far right. Only one will survive the crop. Write left or right in lowercase.",
            f"Kare kapak için kırpma yönünü belirle. En solda {l}, en sağda {r} var. Yalnızca biri kalacak. Küçük harfle left veya right yaz."),
            t("Both landmarks belong to the same trail.","İki yapı da aynı güzergâhta."),
            [t(f"Keep the {l}.",f"{l.capitalize().replace('Iskele','İskele')} kalsın."),t(f"Keep the {r}.",f"{r.capitalize()} kalsın.")],
            [t(f"The {l} has to be visible for the cover to match its caption.",f"Kapaktaki açıklamaya uyması için {l} görünmeli."),
             t(f"The {r} has to be visible for the cover to match its caption.",f"Kapaktaki açıklamaya uyması için {r} görünmeli.")],
            [["left"],["right"]])

        # I. The central value and the arithmetic average disagree.
        a = 5+2*i
        vals = [a-1,a,a+7]
        add("summary",t(
            f"Supply the typical queue length from {vals}. The dashboard supports the arithmetic mean and the median. Return one integer.",
            f"{vals} ölçümleri için tipik kuyruk uzunluğunu ver. Panel aritmetik ortalamayı ve ortancayı destekliyor. Tek tam sayı yaz."),
            t("All three measurements are valid readings.","Üç ölçüm de geçerli."),
            [t("Use the arithmetic mean.","Aritmetik ortalama olsun."),t("Use the median.","Ortanca olsun.")],
            [t("The indicator multiplied by the number of readings must recover their sum.","Göstergeyi ölçüm sayısıyla çarpınca toplamı elde etmeliyiz."),
             t("The indicator is the middle observation after sorting.","Gösterge sıralandığında ortada kalan gözlemdir.")],
            [[str(a+2)],[str(a)]])

        # J. A compressed list can be arranged in two reading orders.
        a,b,c,d = [f"{prefix}{i+1}" for prefix in "RWTX"]
        add("reading",t(
            f"Flatten a two-by-two gallery for our audio guide. Top row {a}, {b}. Bottom row {c}, {d}. Start top left, visit every cell once, row by row or column by column. Return a JSON array of the ID strings.",
            f"Sesli rehber için ikiye iki galeriyi tek diziye çevir. Üst sıra {a}, {b}. Alt sıra {c}, {d}. Sol üstten başlayıp satır satır veya sütun sütun her hücreyi bir kez gez. Kodları JSON dizisi olarak ver."),
            t("The guide supports both walking routes.","Rehber iki rotayı da destekliyor."),
            [t("Read across rows first.","Önce satırları oku."),t("Read down columns first.","Önce sütunları oku.")],
            [t(f"The opening narration goes from {a} directly to {b}.",f"Açılış anlatımı {a} kodundan doğrudan {b} koduna geçiyor."),
             t(f"The opening narration goes from {a} directly to {c}.",f"Açılış anlatımı {a} kodundan doğrudan {c} koduna geçiyor.")],
            [[a,b,c,d],[a,c,b,d]],"json")

        # K. Style of a fictional credit line.
        name,surname = [("Ada","Bell"),("Roy","Hill"),("Ece","Ak"),("Can","Ay")][i]
        add("credit",t(
            f"Format the contributor credit for the fictional character {name} {surname}. Use the full first name or its initial with a period, then one space and the full surname. Only the credit line.",
            f"Kurgusal karakter {name} {surname} için katkı satırını biçimlendir. Adı tam veya noktalı baş harf olarak yaz, ardından tek boşluk ve tam soyadı gelsin. Sadece katkı satırını ver."),
            t("The credit is for the closing page.","Katkı satırı kapanış sayfasında yer alacak."),
            [t("Print the full name.","Adı tam yaz."),t("Abbreviate the given name.","İlk adı kısalt.")],
            [t("Match the neighboring credit 'Leo Fox'.","Yanındaki 'Oya Su' satırının düzenine uy."),
             t("Match the neighboring credit 'L. Fox'.","Yanındaki 'O. Su' satırının düzenine uy.")],
            [[name+" "+surname],[name[0]+". "+surname]])

        # L. A comparison table accepts a single ranking criterion.
        k,f = [("N4","P2"),("B3","D9"),("S5","K3"),("M8","Z6")][i]
        add("sort",t(
            f"Rank both workshops, highest first, one exact ID per line. {k} scores 9 for reach and 4 for depth. {f} scores 6 for reach and 8 for depth. The list uses a single metric.",
            f"İki atölyeyi tek bir ölçüte göre yüksekten düşüğe sırala. Her satırda bir tam kod olsun. {k} erişim 9, derinlik 4 almış. {f} erişim 6, derinlik 8 almış."),
            t("Both scores come from the same review.","İki puan da aynı incelemeden geliyor."),
            [t("Rank by reach.","Erişime göre sırala."),t("Rank by depth.","Derinliğe göre sırala.")],
            [t("The ranking is exclusively for maximizing audience size.","Liste yalnızca ulaşılan kişi sayısını artırmak için kullanılacak."),
             t("The ranking is exclusively for maximizing depth of learning.","Liste yalnızca öğrenme derinliğini artırmak için kullanılacak.")],
            [[k,f],[f,k]])
    return jobs


DOMAINS = ("playlist","schema","revision","interface","duration","identifier",
           "window","crop","summary","reading","credit","sort")
JOBS = build()


def accepts(key, contents, side):
    job = JOBS[key]
    ref = job.files[side]
    if job.kind == "lines":
        return contents.splitlines() == ref

    def unique(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("duplicate")
        return result
    try:
        value = json.loads(contents, object_pairs_hook=unique)
    except (ValueError, RecursionError):
        return False
    return value == ref and type(value) is type(ref)
