"""« The Bridge » en arabe : memes scenes, etiquettes traduites."""
import adulte as D
import scenes_bridge as S

D.TR.update({
    "SAFE": "الأمان", "DREAM": "الحلم", "Too far.": "بعيد جدًا.", "Stay safe.": "ابقَ في أمان.",
    "YEAR 1": "السنة 1", "YEAR 3": "السنة 3", "YEAR 7": "السنة 7",
})
SEG = S.SEG
fond_scene = lambda sid: S.fond_scene(sid)


def scene(c, sid, lt, t, mode="psy"):
    if sid == "cta":
        S.cliffs(c, t=t)
        for i in range(S.NPL):
            S.plank(c, i)
        return D.cta(c, lt, t, S.GY)
    S.SEG[:] = SEG
    S.scene(c, sid, lt, t, mode)
