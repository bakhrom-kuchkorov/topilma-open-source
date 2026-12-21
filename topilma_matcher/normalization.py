"""Small, explicit multilingual vocabulary; not a translation engine."""

import re
import unicodedata

_APOSTROPHES = str.maketrans(dict.fromkeys("‘’ʻʼ`´", "'"))
_WORD = re.compile(r"[^\W_]+(?:'[^\W_]+)*", re.UNICODE)


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).casefold().translate(_APOSTROPHES)
    return " ".join(_WORD.findall(value.replace("ё", "е")))


def _aliases(groups: dict[str, tuple[str, ...]]) -> dict[str, str]:
    aliases: dict[str, str] = {}
    for canonical, variants in groups.items():
        for value in (canonical, *variants):
            key = normalize(value)
            if key in aliases and aliases[key] != canonical:
                raise ValueError(f"Ambiguous alias: {value}")
            aliases[key] = canonical
    return aliases


CATEGORIES = _aliases({
    "passport": ("pasport", "паспорт"),
    "identity card": ("id card", "id karta", "id-карта", "личная карта", "удостоверение личности", "shaxsiy guvohnoma", "шахсий гувоҳнома"),
    "document": ("documents", "hujjat", "ҳужжат", "документ", "документы"),
    "wallet": ("hamyon", "ҳамён", "кошелек", "бумажник"),
    "phone": ("telefon", "телефон", "smartphone", "смартфон", "mobile phone"),
    "bag": ("sumka", "сумка", "сумочка"),
    "backpack": ("ryukzak", "рюкзак"),
    "keys": ("key", "kalit", "калит", "ключ", "ключи"),
    "glasses": ("ko'zoynak", "кўзойнак", "очки"),
    "laptop": ("noutbuk", "ноутбук"),
    "umbrella": ("soyabon", "соябон", "зонт"),
    "headphones": ("quloqchin", "қулоқчин", "наушники"),
    "jewelry": ("taqinchoq", "тақинчоқ", "украшение"),
})

COLORS = _aliases({
    "black": ("qora", "қора", "черный", "черная", "черное", "черные"),
    "white": ("oq", "оқ", "белый", "белая", "белое", "белые"),
    "red": ("qizil", "қизил", "красный", "красная", "красное"),
    "blue": ("ko'k", "кўк", "синий", "синяя", "синее"),
    "green": ("yashil", "яшил", "зеленый", "зеленая", "зеленое"),
    "brown": ("jigarrang", "жигарранг", "коричневый", "коричневая"),
    "gray": ("grey", "kulrang", "кулранг", "серый", "серая"),
    "yellow": ("sariq", "сариқ", "желтый", "желтая"),
    "purple": ("binafsha", "бинафша", "фиолетовый", "фиолетовая"),
    "pink": ("pushti", "пушти", "розовый", "розовая"),
})

LOCATIONS = _aliases({
    "tashkent": ("toshkent", "ташкент", "тошкент"),
    "samarkand": ("samarqand", "самарканд", "самарқанд"),
    "bukhara": ("buxoro", "бухара", "бухоро"),
    "andijan": ("andijon", "андижан", "андижон"),
    "namangan": ("наманган",),
    "fergana": ("farg'ona", "фергана", "фарғона"),
    "nukus": ("нукус",),
    "khiva": ("xiva", "хива"),
    "urgench": ("urganch", "ургенч", "урганч"),
    "karshi": ("qarshi", "карши", "қарши"),
    "termez": ("termiz", "термез", "термиз"),
    "navoi": ("navoiy", "навои", "навоий"),
    "jizzakh": ("jizzax", "джизак", "жиззах"),
    "gulistan": ("guliston", "гулистан", "гулистон"),
})

_ATTRIBUTES = _aliases({
    "leather": ("charm", "чарм", "кожаный", "кожаная", "кожа"),
    "metal": ("metall", "металл", "металлический", "металлическая"),
    "plastic": ("plastik", "пластик", "пластиковый", "пластиковая"),
    "small": ("kichik", "кичик", "маленький", "маленькая"),
    "large": ("katta", "катта", "большой", "большая"),
    "zipper": ("молния", "fermuar", "фермуар"),
    "case": ("g'ilof", "ғилоф", "чехол"),
})
_TOKENS = {
    **{k: v for k, v in CATEGORIES.items() if " " not in k},
    **{k: v for k, v in COLORS.items() if " " not in k},
    **_ATTRIBUTES,
}
_STOPWORDS = set("a an the of in on near with and lost found at va bilan uchun yonida topildi yo'qoldi и в на у с около найден найдена потерян потеряна".split())


def canonical(value: str, vocabulary: dict[str, str]) -> str:
    key = normalize(value)
    return vocabulary.get(key, key)


def description_tokens(value: str) -> frozenset[str]:
    return frozenset(
        _TOKENS.get(token, token)
        for token in normalize(value).split()
        if token not in _STOPWORDS
    )
