import asyncio
import io
import re
from collections import Counter

import nltk
import pandas as pd
import requests
import webvtt
from deep_translator import GoogleTranslator
from nltk.corpus import stopwords

from app.domain.models import FilmWord

try:
    stopwords.words("english")
except LookupError:
    nltk.download("stopwords", quiet=True)


def _download_text(source: str) -> str:
    if "http" in source:
        response = requests.get(source, timeout=30)
        response.raise_for_status()
        return response.text
    elif source:
        return source
    raise ValueError("Required subtitle source is missing")


async def process_subtitles(film_id: int, source: str):
    vtt_text = await asyncio.to_thread(_download_text, source)

    buffer = io.StringIO(vtt_text)
    subtitles = webvtt.read_buffer(buffer)

    subtitles_dict = [
        {"start": caption.start, "end": caption.end, "text": caption.text}
        for caption in subtitles
    ]
    df_timestamps = pd.DataFrame(subtitles_dict)

    stop_words = set(stopwords.words("english"))
    html_tags = re.compile(r"(</?\w+>)")
    only_words = re.compile(r"(?<!\w)'|'(?!\w)|[^a-zA-Zа-яА-ЯёЁ'\s]")

    def preprocess_text(t):
        t = html_tags.sub("", t)
        t = only_words.sub(" ", t)
        t = re.sub(r"\s+", " ", t).strip().lower()
        return " ".join([word for word in t.split() if word not in stop_words])

    seen_words = set()
    unique_timestamp_words_series = []
    unique_words_for_translation = []

    words_counter = Counter()

    for text_raw in df_timestamps["text"]:
        words_cleaned = preprocess_text(text_raw)
        words_list = words_cleaned.split()

        words_counter.update(words_list)

        unique_timestamp_words = []
        for word in words_list:
            if word not in seen_words:
                unique_timestamp_words.append(word)
                seen_words.add(word)
                unique_words_for_translation.append(word)

        unique_timestamp_words_series.append(unique_timestamp_words)

    df_timestamps["unique_timestamp_words"] = unique_timestamp_words_series

    df_exploded = df_timestamps.explode("unique_timestamp_words", ignore_index=True)
    df_exploded["unique_timestamp_words"] = (
        df_exploded["unique_timestamp_words"].astype("string").str.strip()
    )
    mask_not_empty = df_exploded["unique_timestamp_words"].notna() & (
        df_exploded["unique_timestamp_words"] != ""
    )
    df_exploded = df_exploded[mask_not_empty]

    total_words = len(unique_words_for_translation)
    translations = {}

    def _translate(w: str) -> str:
        try:
            return GoogleTranslator(source="en", target="ru").translate(w)
        except Exception:
            return ""

    for idx, word in enumerate(unique_words_for_translation, start=1):
        trans = await asyncio.to_thread(_translate, word)
        translations[word] = trans
        yield None, idx, total_words

    for _, row in df_exploded.iterrows():
        word = row["unique_timestamp_words"]
        film_word = FilmWord(
            film_id=film_id,
            word=word,
            translation=translations.get(word, ""),
            timestamp_start=row["start"],
            timestamp_end=row["end"],
            context_text=row["text"],
            frequency=words_counter.get(word, 1),
        )
        yield film_word, total_words, total_words
