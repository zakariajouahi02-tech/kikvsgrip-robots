"""« The Rope » en arabe : memes scenes, etiquettes traduites."""
import adulte as D
import scenes_rope as S

D.TR.update({
    "WORK": "العمل", "BUSINESS": "المشروع", "PROMOTION": "الترقية", "SUCCESS": "النجاح", "10 YEARS": "10 سنوات",
    "SHE STAYED": "بقيت", "Let go.": "اتركي الحبل.", "Come with me.": "تعالي معي.",
})
S.FMT_YEAR = "السنة {}"
SEG = S.SEG
fond_scene = lambda sid: S.fond_scene(sid)


def scene(c, sid, lt, t, mode="psy"):
    if sid == "cta":
        return D.cta(c, lt, t, S.GY)
    S.SEG[:] = SEG
    S.scene(c, sid, lt, t, mode)
