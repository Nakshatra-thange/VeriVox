from pools import CITIES, DRUGS, FIRST_NAMES, LAST_NAMES, LOCALITIES, SOCIETIES
from spoken import (
    MONTHS,
    ONES,
    alnum_variants,
    amount_variants,
    below_hundred,
    date_variants,
    digits_variants,
    digits_words,
    dose_variants,
    flat_variants,
    format_indian,
    int_to_words,
    time_variants,
)

LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ"
MONTH_SHORT = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def random_digits(rng, length, first_low=0, first_high=9):
    first = str(rng.randint(first_low, first_high))
    rest = "".join(str(rng.randint(0, 9)) for _ in range(length - 1))
    return first + rest


def digits_entity(text):
    return {"kind": "digits", "text": text, "spoken": digits_variants(text)}


def pattern_text(rng, pattern):
    return "".join(rng.choice(LETTERS) if ch == "L" else str(rng.randint(0, 9)) for ch in pattern)


def alnum_entity(rng, patterns):
    text = pattern_text(rng, rng.choice(patterns))
    return {"kind": "alnum", "text": text, "spoken": alnum_variants(text)}


def phone(rng):
    body = random_digits(rng, 10, 6, 9)
    style = rng.choice(["plain", "spaced", "plus91", "tollfree"])
    if style == "plain":
        text = body
    elif style == "spaced":
        text = f"{body[:5]} {body[5:]}"
    elif style == "plus91":
        text = f"+91 {body[:5]} {body[5:]}"
    else:
        tail = random_digits(rng, 7)
        text = f"1800 {tail[:3]} {tail[3:]}"
    digits = "".join(c for c in text if c.isdigit())
    variants = digits_variants(digits)
    if text.startswith("+"):
        variants = ["plus " + v for v in variants]
    return {"kind": "phone", "text": text, "spoken": variants}


def repeated_digits(rng, total):
    digits = ""
    while len(digits) < total:
        digits += str(rng.randint(0, 9)) * rng.choice([2, 3, 3, 4])
    return digits[:total]


def repeated_phone(rng):
    body = str(rng.randint(6, 9)) + repeated_digits(rng, 9)
    return {"kind": "phone", "text": f"{body[:5]} {body[5:]}", "spoken": digits_variants(body)}


def amount_inr(rng):
    band = rng.choice(["small", "thousands", "thousands", "lakh", "crore"])
    low, high = {
        "small": (49, 999),
        "thousands": (1000, 99999),
        "lakh": (100000, 9999999),
        "crore": (10000000, 999999999),
    }[band]
    whole = rng.randint(low, high)
    if whole >= 1000:
        whole = whole // 100 * 100
    minor = 0
    if whole < 100000 and rng.random() < 0.25:
        minor = rng.choice([25, 50, 75, 99])
    number = format_indian(whole)
    if minor:
        number += f".{minor:02d}"
    prefix = rng.choice(["₹", "₹", "Rs. ", "INR "])
    return {
        "kind": "amount",
        "text": prefix + number,
        "spoken": amount_variants(whole, minor, "rupees", "paise", True),
    }


def amount_usd(rng):
    whole = rng.randint(5, 9999)
    minor = rng.choice([0, 0, 49, 50, 95, 99])
    number = f"{whole:,}"
    if minor:
        number += f".{minor:02d}"
    return {
        "kind": "amount",
        "text": "$" + number,
        "spoken": amount_variants(whole, minor, "dollars", "cents", False),
    }


def date_entity(rng):
    day = rng.randint(1, 28)
    month = rng.randint(1, 12)
    year = rng.choice([2026, 2027])
    style = rng.choice(["long", "short", "slash", "dash"])
    if style == "long":
        text = f"{day} {MONTHS[month - 1]} {year}"
    elif style == "short":
        text = f"{day} {MONTH_SHORT[month - 1]} {year}"
    elif style == "slash":
        text = f"{day:02d}/{month:02d}/{year}"
    else:
        text = f"{day:02d}-{month:02d}-{year}"
    return {"kind": "date", "text": text, "spoken": date_variants(day, month, year)}


def time_entity(rng):
    hour = rng.randint(1, 12)
    if rng.random() < 0.9:
        minute = rng.choice(list(range(0, 60, 5)))
    else:
        minute = rng.randint(1, 59)
    meridiem = rng.choice(["AM", "PM"])
    hour_text = f"{hour:02d}" if rng.random() < 0.3 else str(hour)
    return {
        "kind": "time",
        "text": f"{hour_text}:{minute:02d} {meridiem}",
        "spoken": time_variants(hour, minute, meridiem),
    }


def time_hindi(rng):
    hour = rng.randint(1, 12)
    minute = rng.choice([0, 15, 30, 45])
    if minute == 0:
        spoken = f"{ONES[hour]} baje"
    else:
        spoken = f"{ONES[hour]} {below_hundred(minute)} baje"
    return {"kind": "time", "text": f"{hour}:{minute:02d} baje", "spoken": [spoken]}


def count_entity(rng, low, high):
    n = rng.randint(low, high)
    return {"kind": "count", "text": str(n), "spoken": [int_to_words(n, False)]}


def months_entity(rng):
    n = rng.choice([6, 12, 18, 24, 36, 48, 60])
    return {"kind": "count", "text": str(n), "spoken": [int_to_words(n, False)]}


def rate_entity(rng):
    whole = rng.randint(8, 18)
    fraction = rng.choice(["", "25", "5", "75"])
    if fraction:
        text = f"{whole}.{fraction}%"
        spoken = f"{int_to_words(whole, False)} point {digits_words(fraction)} percent"
    else:
        text = f"{whole}%"
        spoken = f"{int_to_words(whole, False)} percent"
    return {"kind": "rate", "text": text, "spoken": [spoken]}


def person(rng):
    name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
    return {"kind": "person", "text": name, "spoken": [name]}


def doctor(rng):
    name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
    return {"kind": "doctor", "text": f"Dr. {name}", "spoken": [f"Doctor {name}"]}


def pool_entity(kind, pool):
    return lambda rng: {"kind": kind, "text": (value := rng.choice(pool)), "spoken": [value]}


def dose(rng):
    milligrams = rng.choice([5, 10, 20, 40, 50, 75, 100, 150, 250, 500, 650, 750, 1000])
    return {"kind": "dose", "text": f"{milligrams} mg", "spoken": dose_variants(milligrams)}


def flat(rng):
    if rng.random() < 0.7:
        number = rng.randint(101, 999)
    else:
        number = rng.randint(1001, 1899)
    return {"kind": "flat", "text": str(number), "spoken": flat_variants(number)}


GENERATORS = {
    "otp6": lambda rng: digits_entity(random_digits(rng, 6)),
    "otp4": lambda rng: digits_entity(random_digits(rng, 4)),
    "acct4": lambda rng: digits_entity(random_digits(rng, 4)),
    "order8": lambda rng: digits_entity(random_digits(rng, 8)),
    "pnr": lambda rng: digits_entity(random_digits(rng, 10)),
    "train_no": lambda rng: digits_entity(random_digits(rng, 5, 1, 2)),
    "pin": lambda rng: digits_entity(random_digits(rng, 6, 1, 8)),
    "rep4": lambda rng: digits_entity(repeated_digits(rng, 4)),
    "rep8": lambda rng: digits_entity(repeated_digits(rng, 8)),
    "rep_phone": repeated_phone,
    "phone": phone,
    "ref": lambda rng: alnum_entity(rng, ["LLDLDD", "LLLDDD", "LDLDLD", "LLDDDDL"]),
    "tracking": lambda rng: alnum_entity(rng, ["LLDDDDDDDD"]),
    "amount": amount_inr,
    "amount_usd": amount_usd,
    "date": date_entity,
    "time": time_entity,
    "time_hi": time_hindi,
    "small": lambda rng: count_entity(rng, 1, 12),
    "days": lambda rng: count_entity(rng, 2, 14),
    "months": months_entity,
    "rate": rate_entity,
    "person": person,
    "doctor": doctor,
    "drug": pool_entity("drug", DRUGS),
    "dose": dose,
    "flat": flat,
    "locality": pool_entity("place", LOCALITIES),
    "city": pool_entity("place", CITIES),
    "society": pool_entity("place", SOCIETIES),
}


def make_entity(slot, rng):
    return GENERATORS[slot.split("__")[0]](rng)