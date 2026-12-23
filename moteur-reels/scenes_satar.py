"""« Saturdays » en arabe : on parle de « العطلة », les cases disent عمل / عطلة."""
import adulte as D
import scenes_sat as S

D.TR.update({
    "SO SHORT?": "عمر قصير؟", "WAITING...": "انتظار...", "ALIVE": "حيّ", "SUNDAY 10 PM": "آخر ليلة",
    "DREAD": "الهمّ", "40 YEARS OF WORK": "40 سنة من العمل", "28+ YEARS WAITING": "+28 سنة انتظار",
    "THE 5 DAYS": "الأيام الخمسة",
})
S.DAYS[:] = ["عمل", "عمل", "عمل", "عمل", "عمل", "عطلة", "عطلة"]
S.GLOWDAYS.update({1: "نزهة", 2: "اتصال بوالده", 3: "عشاء"})
SEG = S.SEG
fond_scene = lambda sid: S.fond_scene(sid)


def scene(c, sid, lt, t, mode="psy"):
    if sid == "cta":
        return D.cta(c, lt, t, S.GY)
    S.SEG[:] = SEG
    S.scene(c, sid, lt, t, mode)
