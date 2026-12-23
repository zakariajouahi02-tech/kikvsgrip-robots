"""« 500 Friends » en arabe : memes scenes, etiquettes traduites."""
import adulte as D
import scenes_friends as S

D.TR.update({
    "500 FRIENDS": "500 صديق", "NOBODY TO CALL?": "ولا أحد يتصل به؟", "MOST POPULAR": "الأكثر شعبية",
    "2:00 AM": "2:00 فجرًا", "500 NAMES": "500 اسم", "0 CALLS": "0 اتصال", "LIKE": "إعجاب",
    "NOBODY SHOWED UP": "لم يحضر أحد", "OLD FRIEND": "صديق قديم", "FIRST RING": "أول رنّة",
    "1 WHO ANSWERS": "واحد يردّ",
})
S.FMT_LIKES = "{} إعجاب"
S.NAMES[:] = ["أحمد", "يوسف", "كريم", "سامي", "عمر", "مهدي", "ياسين", "حمزة", "رامي", "نبيل", "خالد", "طارق",
              "بلال", "هشام", "أنس", "زياد", "وليد", "سعيد"]
SEG = S.SEG
fond_scene = lambda sid: S.fond_scene(sid)


def scene(c, sid, lt, t, mode="psy"):
    if sid == "cta":
        return D.cta(c, lt, t, S.GY)
    S.SEG[:] = SEG
    S.scene(c, sid, lt, t, mode)
