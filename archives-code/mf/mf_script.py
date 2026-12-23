# Kik et Grip : Mexique et France (videos drapeaux). Grip = Harry, Kik = Jessica.

MEXICO = [
    ("Grip", "[smug] Kik. Find the flags hidden in the flag of Mexico."),
    ("Kik", "[curious] Easy. Remove the eagle... [excited] Italy!"),
    ("Grip", "[annoyed] Hey! I liked the eagle."),
    ("Kik", "[mischievously] Paint the red orange... Ireland!"),
    ("Grip", "[surprised] And green on both sides?"),
    ("Kik", "[excited] Nigeria!"),
    ("Grip", "[shouting] GIVE ME BACK THE EAGLE!"),
]

MEXICO2 = [
    ("Grip", "[smug] Kik. Find the flags hidden in the flag of Mexico. No painting!"),
    ("Kik", "[curious] Easy. Remove the eagle... [excited] Italy!"),
    ("Grip", "[annoyed] Hey! I liked the eagle."),
    ("Kik", "[mischievously] Now turn it... [excited] Hungary!"),
    ("Grip", "[surprised] Okay... that one is real."),
    ("Kik", "[mischievously] Turn it back, paint the red orange... Ireland!"),
    ("Grip", "[shouting] CHEATER! NO PAINTING!"),
]

FRANCE = [
    ("Grip", "[smug] Kik. Find the flags hidden in the flag of France."),
    ("Kik", "[mischievously] Turn it... [excited] Netherlands!"),
    ("Grip", "[annoyed] Lucky."),
    ("Kik", "[excited] Lighter blue... Luxembourg!"),
    ("Grip", "[surprised] That's the same flag!"),
    ("Kik", "[laughs] Not the same blue! [mischievously] Turn it back... paint the white yellow... Romania!"),
    ("Grip", "[sighs] That's Chad."),
    ("Kik", "[excited] It's both!"),
    ("Grip", "[shouting] STOP PAINTING FLAGS!"),
]

if __name__ == "__main__":
    import json
    for name, part in (("MEXICO", MEXICO), ("FRANCE", FRANCE)):
        print(name, "chars", sum(len(t) for _, t in part))
        print(json.dumps([{"speakerName": a, "text": t} for a, t in part], ensure_ascii=False))
