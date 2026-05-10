import re
from collections import Counter


WORD_PATTERN = r"[A-Za-z]+(?:[-'][A-Za-z]+)*"


def levenshtein_distance(word1, word2, limit=None):
    if limit is not None and abs(len(word1) - len(word2)) > limit:
        return limit + 1

    previous = list(range(len(word2) + 1))

    for i, char1 in enumerate(word1, 1):
        current = [i]

        for j, char2 in enumerate(word2, 1):
            insert = current[j - 1] + 1
            delete = previous[j] + 1
            replace = previous[j - 1] + (char1 != char2)

            current.append(min(insert, delete, replace))

        if limit is not None and min(current) > limit:
            return limit + 1

        previous = current

    return previous[-1]


def get_grade(errors):
    if errors <= 1:
        return "A"
    if errors <= 3:
        return "B"
    if errors <= 5:
        return "C"
    if errors <= 7:
        return "D"
    return "E"


def load_corpus():
    with open("books.txt", "r", encoding="utf-8") as file:
        corpus = file.read()

    words = [word.lower() for word in re.findall(WORD_PATTERN, corpus)]

    vocabulary = []
    seen = set()

    for word in words:
        if word not in seen:
            seen.add(word)
            vocabulary.append(word)

    bigrams = Counter(zip(words, words[1:]))

    return vocabulary, seen, bigrams


def find_corrections(word, vocabulary):
    min_distance = None
    corrections = []

    for vocab_word in vocabulary:
        if min_distance is not None and abs(len(word) - len(vocab_word)) > min_distance:
            continue

        distance = levenshtein_distance(word, vocab_word, min_distance)

        if min_distance is None or distance < min_distance:
            min_distance = distance
            corrections = [vocab_word]
        elif distance == min_distance:
            corrections.append(vocab_word)

    return corrections


def choose_best_correction(options, previous_word, next_word, bigrams):
    best_option = options[0]
    best_score = -1

    for option in options:
        score = 0

        if previous_word is not None:
            score += bigrams[(previous_word, option)]

        if next_word is not None:
            score += bigrams[(option, next_word)]

        if score > best_score:
            best_score = score
            best_option = option

    return best_option


def match_case(original, correction):
    if original.isupper():
        return correction.upper()

    if original[0].isupper():
        return correction.capitalize()

    return correction


print("Hello! Please, enter a text here:")
text = input()

vocabulary, vocabulary_set, bigrams = load_corpus()

word_matches = list(re.finditer(WORD_PATTERN, text))
original_words = [match.group() for match in word_matches]
lower_words = [word.lower() for word in original_words]
corrected_words = lower_words[:]

corrections = {}
errors = 0

for index, word in enumerate(lower_words):
    if word not in vocabulary_set:
        errors += 1
        options = find_corrections(word, vocabulary)

        previous_word = corrected_words[index - 1] if index > 0 else None
        next_word = lower_words[index + 1] if index + 1 < len(lower_words) else None

        best = choose_best_correction(options, previous_word, next_word, bigrams)

        corrections[index] = best
        corrected_words[index] = best

grade = get_grade(errors)

print(f"Your grade is {grade}. Errors found in the text: {errors}.")

result = []
last_position = 0

for index, match in enumerate(word_matches):
    start, end = match.span()

    result.append(text[last_position:start])

    original_word = match.group()

    if index in corrections:
        result.append(match_case(original_word, corrections[index]))
    else:
        result.append(original_word)

    last_position = end

result.append(text[last_position:])

print("".join(result))
