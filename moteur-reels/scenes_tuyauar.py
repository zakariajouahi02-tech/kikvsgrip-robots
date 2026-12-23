"""« The Pipe » en arabe : memes scenes, etiquettes traduites."""
import adulte as D
import scenes_tuyau as S

D.TR.update({
    "HIM": "هو", "HIS FRIEND": "صديقه", "30 YEARS LATER?": "بعد 30 سنة؟", "NEW PHONE": "هاتف جديد",
    "NEW SHOES": "حذاء جديد", "THE PLAN": "الخطة", "You're wasting": "أنت تضيّع", "your evenings.": "أمسياتك.",
    "$300 / WEEK": "$300 في الأسبوع", "$200 / WEEK": "$200 في الأسبوع", "DOUBT": "شك", "BLISTERS": "جروح",
    "COLD": "برد", "YEAR 1": "السنة 1", "YEAR 2": "السنة 2", "AGE 50": "العمر 50", "STILL PAYING": "ما زال يربح",
    "BUCKET": "سطل", "PIPE": "أنبوب",
})
SEG = S.SEG
fond_scene = lambda sid: D.bg_outdoor(S.GY, moon=(180, 760)) if sid == 'cta' else S.fond_scene(sid)


def scene(c, sid, lt, t, mode="psy"):
    if sid == "cta":
        return D.cta(c, lt, t, S.GY)
    S.SEG[:] = SEG
    S.scene(c, sid, lt, t, mode)
