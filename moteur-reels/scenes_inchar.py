"""« One Inch at a Time » en arabe : memes scenes, etiquettes traduites."""
import adulte as D
import scenes_inch as S

D.TR.update({
    "HOW DID IT START?": "كيف بدأ الأمر؟", "JUST A CORNER": "ركن فقط", "HIS": "له", "CAT'S": "للقطة",
    "It's just half.": "إنه النصف فقط.", "PILLOW": "الوسادة", "BLANKET": "البطانية", "CORNER": "الركن",
    "HALF": "النصف", "TOO SMALL": "أمر صغير", "NO": "لا", "0 TIMES": "ولا مرة",
})
SEG = S.SEG
fond_scene = lambda sid: S.fond_scene(sid)


def scene(c, sid, lt, t, mode="psy"):
    if sid == "cta":
        return D.cta(c, lt, t, S.GY)
    S.SEG[:] = SEG
    S.scene(c, sid, lt, t, mode)
