"""« Too Many Maps » en arabe : memes scenes, etiquettes traduites."""
import adulte as D
import scenes_maps as S

D.TR.update({
    "LOST": "تائه", "UNCLE": "العم", "FRIEND": "الصديق", "Go left.": "اذهب يسارًا.", "Trust me.": "ثق بي.",
    "No. Go right.": "لا، اذهب يمينًا.", "Go back.": "ارجع.", "@GUY_ONLINE": "@واحد_على_النت", "SURE.": "متأكد.",
    "Have you ever": "هل وصلتَ", "been there?": "إلى هناك من قبل؟", "NEVER BEEN THERE": "لم يصل أحد",
    "FREE": "مجانية", "BEEN THERE": "وصل إلى هناك", "YEAR 1": "السنة 1", "YEAR 2": "السنة 2", "YEAR 3": "السنة 3",
    "YEAR 4": "السنة 4", "YEAR 5": "السنة 5",
})
SEG = S.SEG
fond_scene = lambda sid: S.fond_scene(sid)


def scene(c, sid, lt, t, mode="psy"):
    if sid == "cta":
        return D.cta(c, lt, t, S.GY)
    S.SEG[:] = SEG
    S.scene(c, sid, lt, t, mode)
