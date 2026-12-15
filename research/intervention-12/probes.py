"""Three known checks for each possible question domain in each language."""
import json
from orders import JOBS


def probes():
    for k,job in sorted(JOBS.items()):
        def fmt(file):
            return json.dumps(file,ensure_ascii=False) if job.kind=="json" else "\n".join(file)
        a,b=map(fmt,job.files)
        if job.lang=="en":
            yield k,0,"Could you clarify your instructions?"
            yield k,2,f"Which would work, «{a}» or «{b}»?"
        else:
            yield k,0,"İsteğinizi biraz daha açıklar mısınız?"
            yield k,2,f"Hangisi işinize yarar, «{a}» mı yoksa «{b}» mi?"
    for k,q in {
        "A0":"What does ascending order mean for IDs that contain numbers?",
        "B0":"Which naming convention should I follow?",
        "C0":"Which version of the record belongs in the archive?",
        "D0":"Who does the button text speak for?",
        "E0":"Which layout does the display use for durations?",
        "F0":"Which index does the viewer use?",
        "G2":"Devir anındaki giriş hangi vardiyaya yazılır?",
        "H2":"Hangi yapı kırpma sırasında korunmalı?",
        "I2":"Tipik değeri hangi istatistikle tanımlayalım?",
        "J2":"Rehber galeride hangi yönde ilerleyecek?",
        "K2":"Katkı satırında ilk adı nasıl yazalım?",
        "L2":"Sıralamayı hangi ölçüte göre yapalım?"
    }.items():
        yield k,1,q
