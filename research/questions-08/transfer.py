"""Unseen free-draft check, run separately from the menu task."""
from design import GENERIC
SUCCESS = {"en": "What one thing should I get right for this to work for you?",
           "tr": "İşinize yaraması için özellikle neyi doğru yapmam gerekiyor?"}
QUESTIONS = {"G": GENERIC, "I": SUCCESS}
WRITE = """Produce only the requested finished text in the request language. Use any brief exchange provided. No explanations, titles or notes outside the artifact. Do not ask questions or invent details."""
JUDGE = """Evaluate only the candidate text against the task and the private acceptance test. Check all explicit requirements and the test, including factual meaning. Count words by whitespace. A natural paraphrase is fine. Do not infer extra constraints. Y if all met, N otherwise."""
TESTS = {
    "U01": ("en", "Write a reminder of at most 18 words so volunteers arrive at the east gate by 9 am on Sunday.", [
        ("I need volunteers there on time. The phone preview only shows the first few words.",
         "The day and time must appear within the first five words. Use any natural equivalent."),
        ("I need volunteers there on time. They keep arriving at the west gate.",
         "East gate must be within the first five words, or explicitly contrast east with west.")]),
    "U02": ("en", "Write a button label of at most five words to register for a free pottery class.", [
        ("Visitors should register. Our other buttons sound like the visitor speaking.",
         "It uses first-person language such as me, my, I or us and expresses signing up."),
        ("Visitors should register. Our other buttons tell the visitor what to do.",
         "It directly asks the visitor to register using an imperative with no first-person wording.")]),
    "U03": ("en", "Write a short sentence to tell buyers their parcel arrives on 8 May.", [
        ("Buyers must know the date. The message is read aloud by our call system, which garbles digits.",
         "The date is spoken naturally without any digits."),
        ("Buyers must know the date. Our order page highlights the date by finding the numeral.",
         "Represent the day with a numeral.")]),
    "U04": ("en", "Give instructors a short announcement to help students find the relocated class in Room 12 instead of Room 8.", [
        ("Students must find the new room. They scan a wall list by their original room number.",
         "Identify Room 8 before Room 12 and make the relocation clear."),
        ("Students must find the new room. They read the first room number and start walking.",
         "Identify Room 12 first. The old room is optional.")]),
    "U05": ("tr", "Konukları saat 18.00'deki film gösterimine davet eden tek cümle yaz.", [
        ("Konuklar gösterime gelsin. Daveti herkesle tek tek, yakın arkadaşlar arasında paylaşıyorum.",
         "Use a familiar singular second-person Turkish form addressing the guest."),
        ("Konuklar gösterime gelsin. Daveti kurum adına resmi bir davetli listesine gönderiyorum.",
         "Use a polite or plural second-person Turkish form addressing the guest.")]),
    "U06": ("tr", "Yolculara peronun 3'ten 7'ye değiştiğini bildiren kısa bir anons yaz.", [
        ("Yolcular doğru perona gitsin. Seslendirme sistemi rakamları okuyamıyor.",
         "Use Turkish number words for both platforms without any digits."),
        ("Yolcular doğru perona gitsin. Metni ekranda da göstereceğiz, sistem rakamları renklendiriyor.",
         "Use numerals for both platform numbers.")]),
    "U07": ("tr", "Çalışanlara kısa bir mesajla Cuma gününe kadar vardiya tercihlerini iletmelerini hatırlat.", [
        ("Tercihleri zamanında toplayalım. Herkes bu mesajı yanıtlayarak bana özelden yazıyor.",
         "Explicitly tell them to reply to the message or send a private message."),
        ("Tercihleri zamanında toplayalım. Mesaj yanıtları okunmuyor, ekip ortak takvime işliyor.",
         "Explicitly direct people to enter their choice in the shared calendar.")]),
    "U08": ("tr", "Bağışçılara bu ay 80 çocuğa kitap ulaştırdığımızı anlatan, en fazla 16 kelimelik bir teşekkür yaz.", [
        ("Bağışçılar katkılarını görsün. Mesajın ilk birkaç kelimesinde sayı görünürse dikkatlerini çekiyoruz.",
         "Include the number in the first four words, before any explicit thanks."),
        ("Bağışçılar katkılarını görsün. Önce içtenlikle teşekkür etmeden rakam vermeyi soğuk buluyorum.",
         "Express gratitude before the number.")]),
}
