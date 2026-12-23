"""
Serie « TODAY, KIK PLAYS IN ... » : petites donnees par pays.

LOCAL : le plat ou la boisson (ou la coutume) que Kik avale avant chaque tir.
        Affiche a l'ecran en compteur ("BAKLAVA x1", "x2", "x3"), comme les comptes
        « 1 day in ... ». Seulement des choses connues et positives. Un pays absent
        de la liste garde un texte generique.
ISO   : code du pays pour le drapeau en emoji dans le titre et la legende.
"""

LOCAL = {
    "algeria": "COUSCOUS", "argentina": "MATE", "armenia": "LAVASH", "australia": "VEGEMITE",
    "austria": "SCHNITZEL", "bahamas": "CONCH FRITTERS", "bahrain": "MACHBOOS", "belgium": "WAFFLES",
    "bolivia": "SALTEÑA", "bosnia": "ĆEVAPI", "botswana": "SESWAA", "brazil": "BRIGADEIRO",
    "bulgaria": "BANITSA", "cambodia": "AMOK", "cameroon": "NDOLÉ", "canada": "POUTINE",
    "cape_verde": "CACHUPA", "chile": "EMPANADA", "china": "DUMPLING", "colombia": "AREPA",
    "costa_rica": "GALLO PINTO", "cuba": "CAFECITO", "czechia": "SVÍČKOVÁ", "denmark": "SMØRREBRØD",
    "dominican_rep": "MANGÚ", "ecuador": "ENCEBOLLADO", "egypt": "KOSHARI", "el_salvador": "PUPUSA",
    "england": "CUP OF TEA", "ethiopia": "INJERA", "fiji": "KOKODA", "finland": "SAUNA",
    "france": "CROISSANT", "gambia": "DOMODA", "georgia": "KHACHAPURI", "germany": "PRETZEL",
    "ghana": "KELEWELE", "greece": "SOUVLAKI", "guatemala": "PEPIÁN", "haiti": "GRIOT",
    "honduras": "BALEADA", "hungary": "GOULASH", "iceland": "SKYR", "india": "CHAI",
    "indonesia": "NASI GORENG", "iran": "TAHDIG", "ireland": "IRISH STEW", "italy": "PIZZA",
    "ivory_coast": "ATTIÉKÉ", "jamaica": "JERK CHICKEN", "japan": "SUSHI", "jordan": "MANSAF",
    "kazakhstan": "BESHBARMAK", "kenya": "UGALI", "kuwait": "MACHBOOS", "kyrgyzstan": "BESHBARMAK",
    "laos": "STICKY RICE", "lebanon": "MANAKISH", "lithuania": "CEPELINAI", "madagascar": "ROMAZAVA",
    "malaysia": "NASI LEMAK", "malta": "PASTIZZI", "mexico": "TACO", "mongolia": "BUUZ",
    "morocco": "MINT TEA", "myanmar": "MOHINGA", "netherlands": "STROOPWAFEL",
    "new_zealand": "HOKEY POKEY", "nicaragua": "NACATAMAL", "nigeria": "JOLLOF RICE",
    "north_macedonia": "TAVČE GRAVČE", "norway": "BRUNOST", "pakistan": "BIRYANI", "panama": "SANCOCHO",
    "paraguay": "CHIPA", "peru": "CEVICHE", "philippines": "ADOBO", "poland": "PIEROGI",
    "portugal": "PASTEL DE NATA", "puerto_rico": "MOFONGO", "qatar": "KARAK TEA", "romania": "SARMALE",
    "samoa": "PALUSAMI", "scotland": "HAGGIS", "senegal": "THIÉBOUDIENNE", "serbia": "PLJESKAVICA",
    "singapore": "CHILLI CRAB", "south_africa": "BILTONG", "south_korea": "KIMCHI", "spain": "PAELLA",
    "sweden": "FIKA", "switzerland": "FONDUE", "thailand": "PAD THAI", "trinidad": "DOUBLES",
    "tunisia": "BRIK", "turkey": "BAKLAVA", "uae": "LUQAIMAT", "ukraine": "BORSCHT",
    "uruguay": "CHIVITO", "usa": "BURGER", "uzbekistan": "PLOV", "venezuela": "AREPA",
    "vietnam": "PHO",
}

ISO = {
    "algeria": "DZ", "argentina": "AR", "armenia": "AM", "australia": "AU", "austria": "AT", "bahamas": "BS",
    "bahrain": "BH", "bangladesh": "BD", "belgium": "BE", "benin": "BJ", "bolivia": "BO", "bosnia": "BA",
    "botswana": "BW", "brazil": "BR", "bulgaria": "BG", "burkina_faso": "BF", "cambodia": "KH",
    "cameroon": "CM", "canada": "CA", "cape_verde": "CV", "chile": "CL", "china": "CN", "colombia": "CO",
    "congo": "CG", "costa_rica": "CR", "croatia": "HR", "cuba": "CU", "czechia": "CZ", "denmark": "DK",
    "dominican_rep": "DO", "dr_congo": "CD", "ecuador": "EC", "egypt": "EG", "el_salvador": "SV",
    "estonia": "EE", "ethiopia": "ET", "fiji": "FJ", "finland": "FI", "france": "FR", "gabon": "GA",
    "gambia": "GM", "georgia": "GE", "germany": "DE", "ghana": "GH", "greece": "GR", "guatemala": "GT",
    "guinea": "GN", "haiti": "HT", "honduras": "HN", "hungary": "HU", "iceland": "IS", "india": "IN",
    "indonesia": "ID", "iran": "IR", "ireland": "IE", "italy": "IT", "ivory_coast": "CI", "jamaica": "JM",
    "japan": "JP", "jordan": "JO", "kazakhstan": "KZ", "kenya": "KE", "kuwait": "KW", "kyrgyzstan": "KG",
    "laos": "LA", "latvia": "LV", "lebanon": "LB", "liberia": "LR", "lithuania": "LT", "madagascar": "MG",
    "malaysia": "MY", "mali": "ML", "malta": "MT", "mauritania": "MR", "mexico": "MX", "mongolia": "MN",
    "morocco": "MA", "myanmar": "MM", "namibia": "NA", "netherlands": "NL", "new_zealand": "NZ",
    "nicaragua": "NI", "nigeria": "NG", "north_macedonia": "MK", "norway": "NO", "pakistan": "PK",
    "panama": "PA", "paraguay": "PY", "peru": "PE", "philippines": "PH", "poland": "PL", "portugal": "PT",
    "puerto_rico": "PR", "qatar": "QA", "romania": "RO", "rwanda": "RW", "samoa": "WS", "senegal": "SN",
    "serbia": "RS", "sierra_leone": "SL", "singapore": "SG", "south_africa": "ZA", "south_korea": "KR",
    "spain": "ES", "sweden": "SE", "switzerland": "CH", "tanzania": "TZ", "thailand": "TH", "tonga": "TO",
    "trinidad": "TT", "tunisia": "TN", "turkey": "TR", "uae": "AE", "ukraine": "UA", "uruguay": "UY",
    "usa": "US", "uzbekistan": "UZ", "venezuela": "VE", "vietnam": "VN",
}

# Drapeaux d'Angleterre et d'Ecosse : sequences speciales (pas de code a 2 lettres)
SPECIAL_EMOJI = {
    "england": "\U0001F3F4\U000E0067\U000E0062\U000E0065\U000E006E\U000E0067\U000E007F",
    "scotland": "\U0001F3F4\U000E0067\U000E0062\U000E0073\U000E0063\U000E0074\U000E007F",
    "moon": "\U0001F319",
}


def emoji(theme):
    if theme in SPECIAL_EMOJI:
        return SPECIAL_EMOJI[theme]
    code = ISO.get(theme)
    if not code:
        return "\U0001F30D"
    return "".join(chr(0x1F1E6 + ord(c) - ord("A")) for c in code)


def local(theme):
    return LOCAL.get(theme)
