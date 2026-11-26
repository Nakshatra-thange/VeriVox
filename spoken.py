ONES = [
    "zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
    "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
    "seventeen", "eighteen", "nineteen",
]
TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
DIGIT_EN = ONES[:10]
DIGIT_HI = ["shunya", "ek", "do", "teen", "chaar", "paanch", "chhah", "saat", "aath", "nau"]
MONTHS = [
    "January", "February", "March", "April", "May", "June", "July", "August",
    "September", "October", "November", "December",
]
ORDINALS = [
    "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth",
    "tenth", "eleventh", "twelfth", "thirteenth", "fourteenth", "fifteenth", "sixteenth",
    "seventeenth", "eighteenth", "nineteenth", "twentieth", "twenty first", "twenty second",
    "twenty third", "twenty fourth", "twenty fifth", "twenty sixth", "twenty seventh",
    "twenty eighth", "twenty ninth", "thirtieth", "thirty first",
]


def unique(items):
    seen = set()
    result = []
    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result


def below_hundred(n):
    if n < 20:
        return ONES[n]
    word = TENS[n // 10]
    if n % 10:
        word += " " + ONES[n % 10]
    return word


def below_thousand(n):
    hundreds, rest = divmod(n, 100)
    parts = []
    if hundreds:
        parts.append(ONES[hundreds] + " hundred")
    if rest:
        parts.append(below_hundred(rest))
    return " ".join(parts)


def int_to_words(n, indian=True):
    if n == 0:
        return "zero"
    parts = []
    if indian:
        crore, n = divmod(n, 10_000_000)
        lakh, n = divmod(n, 100_000)
        thousand, n = divmod(n, 1000)
        if crore:
            parts.append(int_to_words(crore, True) + " crore")
        if lakh:
            parts.append(below_hundred(lakh) + " lakh")
        if thousand:
            parts.append(below_hundred(thousand) + " thousand")
        if n:
            parts.append(below_thousand(n))
        return " ".join(parts)
    scales = ["", " thousand", " million", " billion"]
    index = 0
    while n:
        n, chunk = divmod(n, 1000)
        if chunk:
            parts.append(below_thousand(chunk) + scales[index])
        index += 1
    return " ".join(reversed(parts))


def format_indian(n):
    digits = str(n)
    if len(digits) <= 3:
        return digits
    head, tail = digits[:-3], digits[-3:]
    groups = []
    while len(head) > 2:
        groups.insert(0, head[-2:])
        head = head[:-2]
    if head:
        groups.insert(0, head)
    return ",".join(groups + [tail])


def digits_words(digits):
    return " ".join(DIGIT_EN[int(c)] for c in digits)


def digit_tokens(digits, words, collapse):
    if not collapse:
        return [words[int(d)] for d in digits]
    tokens = []
    i = 0
    while i < len(digits):
        j = i
        while j < len(digits) and digits[j] == digits[i]:
            j += 1
        run = j - i
        word = words[int(digits[i])]
        if run == 3:
            tokens += ["triple", word]
        else:
            remaining = run
            while remaining >= 2:
                tokens += ["double", word]
                remaining -= 2
            if remaining == 1:
                tokens.append(word)
        i = j
    return tokens


def digits_variants(digits):
    return unique([
        " ".join(digit_tokens(digits, DIGIT_EN, False)),
        " ".join(digit_tokens(digits, DIGIT_EN, True)),
        " ".join(digit_tokens(digits, DIGIT_HI, False)),
    ])


def alnum_variants(text):
    english = " ".join(DIGIT_EN[int(c)] if c.isdigit() else c.upper() for c in text)
    hindi = " ".join(DIGIT_HI[int(c)] if c.isdigit() else c.upper() for c in text)
    return unique([english, hindi])


def amount_variants(whole, minor, major_unit, minor_unit, indian):
    styles = [True, False] if indian and whole >= 100_000 else [indian]
    results = []
    for style in styles:
        text = f"{int_to_words(whole, style)} {major_unit}"
        if minor:
            text += f" and {int_to_words(minor, False)} {minor_unit}"
        results.append(text)
    if major_unit == "rupees":
        results += [r.replace("rupees", "rupaye") for r in results]
    return unique(results)


def year_variants(year):
    century = below_hundred(year // 100)
    low = year % 100
    short = f"{century} {below_hundred(low)}" if low >= 10 else f"{century} oh {ONES[low]}"
    long_form = f"two thousand {below_hundred(low)}" if low else "two thousand"
    return [short, long_form]


def date_variants(day, month, year):
    results = []
    for year_form in year_variants(year):
        for connective in ("", "of "):
            results.append(f"{ORDINALS[day - 1]} {connective}{MONTHS[month - 1]} {year_form}")
    return results


def period_of_day(hour, meridiem):
    if meridiem == "AM":
        return "at night" if hour == 12 else "in the morning"
    if hour == 12 or hour <= 4:
        return "in the afternoon"
    if hour <= 8:
        return "in the evening"
    return "at night"


def time_variants(hour, minute, meridiem):
    hour_word = ONES[hour]
    if minute == 0:
        clocks = [hour_word, f"{hour_word} o'clock"]
    elif minute < 10:
        clocks = [f"{hour_word} oh {ONES[minute]}"]
    else:
        clocks = [f"{hour_word} {below_hundred(minute)}"]
    letters = "A M" if meridiem == "AM" else "P M"
    results = [f"{clock} {letters}" for clock in clocks]
    results += [f"{clock} {period_of_day(hour, meridiem)}" for clock in clocks]
    return unique(results)


def flat_variants(number):
    digits = str(number)
    with_oh = " ".join("oh" if c == "0" else DIGIT_EN[int(c)] for c in digits)
    with_zero = " ".join(DIGIT_EN[int(c)] for c in digits)
    variants = [with_oh, with_zero]
    if len(digits) == 3:
        hundreds = ONES[int(digits[0])] + " hundred"
        rest = int(digits[1:])
        if rest == 0:
            variants.append(hundreds)
        else:
            variants.append(f"{hundreds} {below_hundred(rest)}")
            variants.append(f"{hundreds} and {below_hundred(rest)}")
    elif len(digits) == 4:
        front = below_hundred(int(digits[:2]))
        rest = int(digits[2:])
        if rest == 0:
            variants.append(f"{front} hundred")
        elif rest < 10:
            variants.append(f"{front} oh {ONES[rest]}")
        else:
            variants.append(f"{front} {below_hundred(rest)}")
    return unique(variants)


def dose_variants(milligrams):
    words = int_to_words(milligrams, False)
    return [f"{words} milligrams", f"{words} M G"]