"""« Two fathers » en arabe : memes scenes, etiquettes traduites."""
import adulte as D
import scenes_papa as S

D.TR.update({
    "SCHOOL": "المدرسة", "30 YEARS LATER?": "بعد 30 سنة؟", "FATHER 1": "الأب الأول", "FATHER 2": "الأب الثاني",
    "Leave it to me.": "اتركها لي.", "Try again.": "حاول مرة أخرى.", "I'm right here.": "أنا هنا.",
    "What kind of father": "أيّ أبٍ هذا", "just watches?": "يتفرج فقط؟", "AGE 10": "العمر 10", "AGE 15": "العمر 15",
    "AGE 20": "العمر 20", "AGE 30": "العمر 30", "CARRIED FOR HIM": "حُملت عنه", "CARRIED HIS OWN": "حمل حقيبته",
    "Dad, can you fix it?": "أبي، حُلّها لي", "TIRED": "تعب", "CARRIED THE WEIGHT": "حمل الثقل",
    "BUILT THE BACK": "بنى الظهر",
})
SEG = S.SEG
fond_scene = lambda sid: S.fond_scene(sid)


def scene(c, sid, lt, t, mode="psy"):
    if sid == "cta":
        return D.cta(c, lt, t, S.GY)
    S.SEG[:] = SEG
    S.scene(c, sid, lt, t, mode)
