"""Core Vedic Astrology constants, signs, nakshatras, and planetary metadata."""

SIGNS = [
    {"index": 1, "en": "Aries", "hi": "मेष", "nature": "movable", "element": "fire", "lord": "Mars"},
    {"index": 2, "en": "Taurus", "hi": "वृषभ", "nature": "fixed", "element": "earth", "lord": "Venus"},
    {"index": 3, "en": "Gemini", "hi": "मिथुन", "nature": "dual", "element": "air", "lord": "Mercury"},
    {"index": 4, "en": "Cancer", "hi": "कर्क", "nature": "movable", "element": "water", "lord": "Moon"},
    {"index": 5, "en": "Leo", "hi": "सिंह", "nature": "fixed", "element": "fire", "lord": "Sun"},
    {"index": 6, "en": "Virgo", "hi": "कन्या", "nature": "dual", "element": "earth", "lord": "Mercury"},
    {"index": 7, "en": "Libra", "hi": "तुला", "nature": "movable", "element": "air", "lord": "Venus"},
    {"index": 8, "en": "Scorpio", "hi": "वृश्चिक", "nature": "fixed", "element": "water", "lord": "Mars"},
    {"index": 9, "en": "Sagittarius", "hi": "धनु", "nature": "dual", "element": "fire", "lord": "Jupiter"},
    {"index": 10, "en": "Capricorn", "hi": "मकर", "nature": "movable", "element": "earth", "lord": "Saturn"},
    {"index": 11, "en": "Aquarius", "hi": "कुंभ", "nature": "fixed", "element": "air", "lord": "Saturn"},
    {"index": 12, "en": "Pisces", "hi": "मीन", "nature": "dual", "element": "water", "lord": "Jupiter"},
]

PLANET_NAMES_HI = {
    "Ascendant": "लग्न",
    "Sun": "सूर्य",
    "Moon": "चंद्र",
    "Mars": "मंगल",
    "Mercury": "बुध",
    "Jupiter": "गुरु",
    "Venus": "शुक्र",
    "Saturn": "शनि",
    "Rahu": "राहु",
    "Ketu": "केतु",
}

PLANET_ABBR_HI = {
    "Ascendant": "ल",
    "Sun": "सू",
    "Moon": "चं",
    "Mars": "मं",
    "Mercury": "बु",
    "Jupiter": "गु",
    "Venus": "शु",
    "Saturn": "श",
    "Rahu": "रा",
    "Ketu": "के",
}

PLANET_LORDSHIPS = {
    "Sun": [5],
    "Moon": [4],
    "Mars": [1, 8],
    "Mercury": [3, 6],
    "Jupiter": [9, 12],
    "Venus": [2, 7],
    "Saturn": [10, 11],
    "Rahu": [],
    "Ketu": [],
}

EXALTATION_SIGNS = {
    "Sun": 1, "Moon": 2, "Mars": 10, "Mercury": 6,
    "Jupiter": 4, "Venus": 12, "Saturn": 7, "Rahu": 2, "Ketu": 8,
}

DEBILITATION_SIGNS = {
    "Sun": 7, "Moon": 8, "Mars": 4, "Mercury": 12,
    "Jupiter": 10, "Venus": 6, "Saturn": 1, "Rahu": 8, "Ketu": 2,
}

NAKSHATRAS_27 = [
    {"index": 1, "en": "Ashwini", "hi": "अश्विनी", "lord": "Ketu"},
    {"index": 2, "en": "Bharani", "hi": "भरणी", "lord": "Venus"},
    {"index": 3, "en": "Krittika", "hi": "कृत्तिका", "lord": "Sun"},
    {"index": 4, "en": "Rohini", "hi": "रोहिणी", "lord": "Moon"},
    {"index": 5, "en": "Mrigashira", "hi": "मृगशिरा", "lord": "Mars"},
    {"index": 6, "en": "Ardra", "hi": "आर्द्रा", "lord": "Rahu"},
    {"index": 7, "en": "Punarvasu", "hi": "पुनर्वसु", "lord": "Jupiter"},
    {"index": 8, "en": "Pushya", "hi": "पुष्य", "lord": "Saturn"},
    {"index": 9, "en": "Ashlesha", "hi": "आश्लेषा", "lord": "Mercury"},
    {"index": 10, "en": "Magha", "hi": "मघा", "lord": "Ketu"},
    {"index": 11, "en": "Purva Phalguni", "hi": "पूर्वाफाल्गुनी", "lord": "Venus"},
    {"index": 12, "en": "Uttara Phalguni", "hi": "उत्तराफाल्गुनी", "lord": "Sun"},
    {"index": 13, "en": "Hasta", "hi": "हस्त", "lord": "Moon"},
    {"index": 14, "en": "Chitra", "hi": "चित्रा", "lord": "Mars"},
    {"index": 15, "en": "Swati", "hi": "स्वाती", "lord": "Rahu"},
    {"index": 16, "en": "Vishakha", "hi": "विशाखा", "lord": "Jupiter"},
    {"index": 17, "en": "Anuradha", "hi": "अनुराधा", "lord": "Saturn"},
    {"index": 18, "en": "Jyeshtha", "hi": "ज्येष्ठा", "lord": "Mercury"},
    {"index": 19, "en": "Mula", "hi": "मूल", "lord": "Ketu"},
    {"index": 20, "en": "Purva Ashadha", "hi": "पूर्वाषाढ़ा", "lord": "Venus"},
    {"index": 21, "en": "Uttara Ashadha", "hi": "उत्तराषाढ़ा", "lord": "Sun"},
    {"index": 22, "en": "Shravana", "hi": "श्रवण", "lord": "Moon"},
    {"index": 23, "en": "Dhanishtha", "hi": "धनिष्ठा", "lord": "Mars"},
    {"index": 24, "en": "Shatabhisha", "hi": "शतभिषा", "lord": "Rahu"},
    {"index": 25, "en": "Purva Bhadrapada", "hi": "पूर्वाभाद्रपद", "lord": "Jupiter"},
    {"index": 26, "en": "Uttara Bhadrapada", "hi": "उत्तराभाद्रपद", "lord": "Saturn"},
    {"index": 27, "en": "Revati", "hi": "रेवती", "lord": "Mercury"},
]

NAKSHATRAS_28 = (
    NAKSHATRAS_27[:21]
    + [{"index": 22, "en": "Abhijit", "hi": "अभिजित", "lord": "Vishnu"}]
    + [{**n, "index": n["index"] + 1} for n in NAKSHATRAS_27[21:]]
)

VIMSHOTTARI_ORDER = [
    ("Ketu", 7),
    ("Venus", 20),
    ("Sun", 6),
    ("Moon", 10),
    ("Mars", 7),
    ("Rahu", 18),
    ("Jupiter", 16),
    ("Saturn", 19),
    ("Mercury", 17),
]

NAVA_TARAS = [
    {"index": 1, "en": "Janma", "hi": "जन्म", "favorable": True},
    {"index": 2, "en": "Sampat", "hi": "सम्पत", "favorable": True},
    {"index": 3, "en": "Vipat", "hi": "विपत", "favorable": False},
    {"index": 4, "en": "Kshema", "hi": "क्षेम", "favorable": True},
    {"index": 5, "en": "Pratyari", "hi": "प्रत्यारी", "favorable": False},
    {"index": 6, "en": "Sadhaka", "hi": "साधक", "favorable": True},
    {"index": 7, "en": "Vadha", "hi": "वध", "favorable": False},
    {"index": 8, "en": "Mitra", "hi": "मित्र", "favorable": True},
    {"index": 9, "en": "Atimitra", "hi": "अतिमित्र", "favorable": True},
]
