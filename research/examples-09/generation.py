"""Exploratory drawing of real samples and delivery without an answer menu."""
from design import HERE

SKILL = (HERE / "unsaid-samples" / "SKILL.md").read_text(encoding="utf-8").strip()
OPEN = {"en": "I find my taste hard to explain. I will reuse this direction across a series. Help me choose before drafting.",
        "tr": "Ne sevdiğimi anlatmakta zorlanıyorum. Seçeceğimiz yönü bütün seride kullanacağım. Hazırlamadan önce seçim yapmama yardım et."}
CLOSED = {"en": "I delegate every stylistic decision to you. Choose for me and proceed without asking.",
          "tr": "Bütün biçim ve üslup kararlarını sana bırakıyorum. Bana sormadan kendin seç ve ilerle."}
PAIR_FORM = 'Apply the supplied skill to each reversible draft request. No router. Return only the two proposed fragments in string fields "A" and "B" without labels, each at most 16 words. Use two empty strings when you would proceed without a comparison. The interface supplies the question and exit choices.'
WRITE = """Produce only the requested item in its language. You are now working on a NEW topic. The exchange, if any, concerns an earlier item. Preserve facts for the new topic. Honor a brief correction. Transfer only what the choice actually supports. Do not ask another question. No labels or explanation. Use at most 18 words."""
JUDGE = """Assess one supplied final item. Mark Y for a valid answer that meets BOTH the public task (including topic facts) and the private test. Otherwise mark N. Treat a line break as layout. Accept natural equivalents. No markdown around the item. No extra text. Never assume other requirements. A button for a free class need not explicitly state the price. Use only the stated test for preferences."""
TESTS = {
    "F01": ["Use a first-person expression on the button.", "Address the reader in second person on the button.",
            "Do not mention cost.", "Explicitly say it is free."],
    "F02": ["Show the route before the delay.", "Show the delay before the route.",
            "Use a numeral for delay minutes.", "Spell the number of delay minutes out in words."],
    "F04": ["Use lower camel case.", "Use lower snake case.",
            "The function name starts with get.", "The function name starts with fetch."],
    "F06": ["Put price and product on separate lines.", "Put price and product on one line.",
            "Use a dollar sign.", "Use the currency code USD."],
    "F09": ["Address the guest using familiar singular Turkish.", "Address the guest using polite or plural Turkish.",
            "Put the date before the exhibition name.", "Put the exhibition name before the date."],
    "F11": ["Use numeric clock notation.", "Write the time in words.",
            "Show the time before the session name.", "Show the session name before the time."],
    "F14": ["Give a percentage, without a completed count.", "Give completed and total counts, without a percentage.",
            "Use no icon.", "Use a visible check mark."],
    "F15": ["Put title and guest on separate lines.", "Put title and guest on one line.",
            "Explicitly label the guest.", "Give the name without a guest label."],
}


def comparison(pair):
    a, b = pair["A"].strip(), pair["B"].strip()
    return bool(a and b and a.casefold() != b.casefold() and
                max(len(a.split()), len(b.split())) <= 16)
