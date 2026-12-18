from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, asdict


MODEL_VERSION = "offline-explainable-v1"

POSITIVE_WORDS = {
    "accurate",
    "balanced",
    "credible",
    "confirmed",
    "evidence",
    "good",
    "helpful",
    "official",
    "reliable",
    "verified",
    # Hindi and Tamil comment sentiment terms.
    "अच्छा",
    "विश्वसनीय",
    "सही",
    "पुष्टि",
    "நல்ல",
    "நம்பகமான",
    "உண்மை",
    "சரிபார்க்கப்பட்டது",
    "നല്ല",
    "വിശ്വസനീയമായ",
    "ശരിയായ",
    "ಒಳ್ಳೆಯ",
    "ವಿಶ್ವಾಸಾರ್ಹ",
    "ಸರಿಯಾದ",
    "మంచి",
    "నమ్మదగిన",
    "సరైన",
    "ভালো",
    "বিশ্বস্ত",
    "সঠিক",
}

NEGATIVE_WORDS = {
    "angry",
    "bias",
    "clickbait",
    "fake",
    "fraud",
    "hoax",
    "lie",
    "misleading",
    "panic",
    "propaganda",
    "rumor",
    "scam",
    "shocking",
    "unverified",
    "झूठ",
    "फर्जी",
    "अफवाह",
    "धोखा",
    "भ्रामक",
    "பொய்",
    "போலி",
    "வதந்தி",
    "ஏமாற்று",
    "தவறான",
    "വ്യാജം",
    "കള്ളം",
    "തെറ്റായ",
    "വഞ്ചന",
    "ನಕಲಿ",
    "ಸುಳ್ಳು",
    "ತಪ್ಪಾದ",
    "ಮೋಸ",
    "నకిలీ",
    "అబద్ధం",
    "తప్పుడు",
    "మోసం",
    "ভুয়া",
    "মিথ্যা",
    "ভুল",
    "প্রতারণা",
}

FAKE_SIGNALS = {
    "breaking",
    "shocking",
    "secret",
    "exposed",
    "miracle",
    "guaranteed",
    "viral",
    "must read",
    "they do not want you to know",
    "no evidence",
    "anonymous sources",
    # Hindi and Tamil sensational/fake-news phrases.
    "चौंकाने वाली खबर",
    "चमत्कारी इलाज",
    "गुप्त इलाज",
    "वे आपको यह नहीं बताना चाहते",
    "बिना सबूत",
    "अनाम सूत्र",
    "तुरंत वायरल",
    "அதிர்ச்சியான செய்தி",
    "ரகசிய சிகிச்சை",
    "அற்புத சிகிச்சை",
    "அவர்கள் இதை உங்களிடம் சொல்ல விரும்பவில்லை",
    "ஆதாரம் இல்லை",
    "பெயர் வெளியிடாத ஆதாரங்கள்",
    "வைரலான செய்தி",
    "വാർത്ത വൈറലായി",
    "അത്ഭുത ചികിത്സ",
    "തെളിവില്ലാതെ",
    "അജ്ഞാത ഉറവിടങ്ങൾ",
    "ಆಘಾತಕಾರಿ ಸುದ್ದಿ",
    "ಪವಾಡ ಚಿಕಿತ್ಸೆ",
    "ಸಾಕ್ಷ್ಯವಿಲ್ಲದೆ",
    "ಅನಾಮಧೇಯ ಮೂಲಗಳು",
    "ఆశ్చర్యకరమైన వార్త",
    "అద్భుత చికిత్స",
    "ఆధారం లేకుండా",
    "అజ్ఞాత వర్గాలు",
    "চাঞ্চল্যকর খবর",
    "অলৌকিক চিকিৎসা",
    "কোনও প্রমাণ নেই",
    "বেনামি সূত্র",
}

CREDIBILITY_SIGNALS = {
    "according to",
    "reported by",
    "official statement",
    "data from",
    "researchers said",
    "court documents",
    "public records",
    "press release",
    "ministry",
    "university",
    "आधिकारिक बयान",
    "सरकारी रिपोर्ट",
    "विश्वविद्यालय के शोधकर्ता",
    "सार्वजनिक रिकॉर्ड",
    "अधिकारियों ने कहा",
    "அதிகாரப்பூர்வ அறிக்கை",
    "அரசு அறிக்கை",
    "பல்கலைக்கழக ஆய்வாளர்கள்",
    "பொது பதிவுகள்",
    "அதிகாரிகள் தெரிவித்தனர்",
    "ഔദ്യോഗിക പ്രസ്താവന",
    "സർക്കാർ റിപ്പോർട്ട്",
    "ഗവേഷകർ പറഞ്ഞു",
    "പൊതു രേഖകൾ",
    "ಅಧಿಕೃತ ಹೇಳಿಕೆ",
    "ಸರ್ಕಾರಿ ವರದಿ",
    "ಸಂಶೋಧಕರು ತಿಳಿಸಿದ್ದಾರೆ",
    "ಸಾರ್ವಜನಿಕ ದಾಖಲೆಗಳು",
    "అధికారిక ప్రకటన",
    "ప్రభుత్వ నివేదిక",
    "పరిశోధకులు తెలిపారు",
    "ప్రజా రికార్డులు",
    "সরকারি বিবৃতি",
    "সরকারি প্রতিবেদন",
    "গবেষকরা বলেছেন",
    "সর্বজনীন নথি",
}

AI_SIGNALS = {
    "in conclusion",
    "it is important to note",
    "furthermore",
    "moreover",
    "as an ai",
    "delve",
    "landscape",
    "underscore",
    "comprehensive",
    "multifaceted",
    "plays a crucial role",
    "निष्कर्ष रूप में",
    "यह ध्यान रखना महत्वपूर्ण है",
    "इसके अलावा",
    "समग्र",
    "முடிவாக",
    "கவனிக்க வேண்டியது",
    "மேலும்",
    "விரிவான",
    "முக்கிய பங்கு வகிக்கிறது",
    "উপসংহারে",
    "এটি মনে রাখা গুরুত্বপূর্ণ",
    "উপরন্তু",
    "ഉപസംഹാരമായി",
    "ഇത് ശ്രദ്ധിക്കേണ്ടതാണ്",
    "കൂടാതെ",
    "ಕೊನೆಯಲ್ಲಿ",
    "ಗಮನಿಸುವುದು പ്രധാനമാണ്",
    "ಇದಲ್ಲದೆ",
    "ముగింపుగా",
    "గమనించాల్సిన విషయం",
    "అదనంగా",
}


@dataclass
class SentimentSummary:
    label: str
    score: float
    positive: int
    neutral: int
    negative: int


@dataclass
class Prediction:
    fake_news_label: str
    fake_news_confidence: float
    ai_origin_label: str
    ai_origin_confidence: float
    sentiment: SentimentSummary
    final_risk_score: float
    explanation: list[str]
    model_version: str = MODEL_VERSION

    def to_dict(self) -> dict:
        data = asdict(self)
        return data


def predict_news(title: str, article: str, comments: list[str] | None = None) -> Prediction:
    comments = comments or []
    text = normalize_text(f"{title}. {article}")
    tokens = tokenize(text)

    credibility_score, credibility_reasons = score_fake_risk(text, tokens, comments)
    ai_score, ai_reasons = score_ai_origin(text, tokens)
    sentiment = analyze_comment_sentiment(comments)

    sentiment_risk = max(0.0, -sentiment.score) * 0.18
    final_risk = clamp((credibility_score * 0.62) + (ai_score * 0.20) + sentiment_risk, 0.0, 1.0)

    fake_label = "Fake" if final_risk >= 0.50 else "Real"
    fake_confidence = confidence_from_distance(final_risk, threshold=0.50)

    ai_label = "AI-generated" if ai_score >= 0.52 else "Human-written"
    ai_confidence = confidence_from_distance(ai_score, threshold=0.52)

    explanation = credibility_reasons + ai_reasons
    if comments:
        explanation.append(
            f"Comment sentiment is {sentiment.label.lower()} with {sentiment.negative} negative, "
            f"{sentiment.neutral} neutral, and {sentiment.positive} positive comments."
        )
    else:
        explanation.append("No user comments were provided, so the social sentiment feature was neutral.")

    return Prediction(
        fake_news_label=fake_label,
        fake_news_confidence=round(fake_confidence, 3),
        ai_origin_label=ai_label,
        ai_origin_confidence=round(ai_confidence, 3),
        sentiment=sentiment,
        final_risk_score=round(final_risk, 3),
        explanation=explanation[:6],
    )


def score_fake_risk(text: str, tokens: list[str], comments: list[str]) -> tuple[float, list[str]]:
    reasons: list[str] = []
    token_count = max(len(tokens), 1)

    fake_hits = count_phrase_hits(text, FAKE_SIGNALS)
    credibility_hits = count_phrase_hits(text, CREDIBILITY_SIGNALS)
    exclamations = text.count("!")
    caps_ratio = uppercase_ratio(text)
    url_count = len(re.findall(r"https?://|www\.", text))

    risk = 0.36
    risk += min(fake_hits * 0.09, 0.28)
    risk -= min(credibility_hits * 0.08, 0.24)
    risk += min(exclamations * 0.025, 0.10)
    risk += min(caps_ratio * 0.35, 0.12)
    risk += 0.07 if token_count < 80 else 0.0
    risk += 0.05 if url_count > 4 else 0.0

    if fake_hits:
        reasons.append(f"Article contains {fake_hits} sensational or low-credibility phrase signals.")
    if credibility_hits:
        reasons.append(f"Article contains {credibility_hits} source or evidence credibility signals.")
    if token_count < 80:
        reasons.append("Article is short, so there is less context available for verification.")
    if exclamations or caps_ratio > 0.12:
        reasons.append("Headline/body style contains urgency markers such as exclamation or uppercase emphasis.")
    if comments:
        reasons.append("User comments were included as social feedback for the final decision.")

    if not reasons:
        reasons.append("Article style is balanced and does not show strong sensational markers.")

    return clamp(risk, 0.0, 1.0), reasons


def score_ai_origin(text: str, tokens: list[str]) -> tuple[float, list[str]]:
    reasons: list[str] = []
    token_count = max(len(tokens), 1)
    sentence_lengths = [len(tokenize(sentence)) for sentence in split_sentences(text) if sentence.strip()]
    repeated_ratio = repetition_ratio(tokens)
    ai_phrase_hits = count_phrase_hits(text, AI_SIGNALS)
    avg_sentence = sum(sentence_lengths) / max(len(sentence_lengths), 1)
    variance = sentence_variance(sentence_lengths)

    score = 0.30
    score += min(ai_phrase_hits * 0.11, 0.33)
    score += min(repeated_ratio * 0.75, 0.22)
    score += 0.10 if 18 <= avg_sentence <= 32 else 0.0
    score += 0.10 if token_count > 140 and variance < 35 else 0.0
    score -= 0.08 if has_named_attribution(text) else 0.0

    if ai_phrase_hits:
        reasons.append(f"AI-origin module found {ai_phrase_hits} generic generated-writing phrase signals.")
    if repeated_ratio > 0.09:
        reasons.append("Text has noticeable word repetition, which can indicate generated content.")
    if token_count > 140 and variance < 35:
        reasons.append("Sentence lengths are unusually uniform for a long article.")
    if has_named_attribution(text):
        reasons.append("Named attribution and reporting details reduce the AI-origin score.")
    if not reasons:
        reasons.append("AI-origin module did not find strong generated-writing indicators.")

    return clamp(score, 0.0, 1.0), reasons


def analyze_comment_sentiment(comments: list[str]) -> SentimentSummary:
    positive = 0
    negative = 0
    neutral = 0
    total_score = 0.0

    for comment in comments:
        tokens = tokenize(normalize_text(comment))
        pos_hits = sum(1 for token in tokens if token in POSITIVE_WORDS)
        neg_hits = sum(1 for token in tokens if token in NEGATIVE_WORDS)
        score = pos_hits - neg_hits
        total_score += score
        if score > 0:
            positive += 1
        elif score < 0:
            negative += 1
        else:
            neutral += 1

    if not comments:
        return SentimentSummary(label="Neutral", score=0.0, positive=0, neutral=0, negative=0)

    normalized = clamp(total_score / max(len(comments) * 2, 1), -1.0, 1.0)
    if normalized > 0.12:
        label = "Positive"
    elif normalized < -0.12:
        label = "Negative"
    else:
        label = "Neutral"

    return SentimentSummary(
        label=label,
        score=round(normalized, 3),
        positive=positive,
        neutral=neutral,
        negative=negative,
    )


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def tokenize(text: str) -> list[str]:
    # Unicode-aware tokenization keeps Hindi and Tamil words available to the
    # sentiment and repetition features while preserving English behavior.
    return re.findall(r"[^\W\d_][^\W\d_'-]*", text.lower(), flags=re.UNICODE)


def split_sentences(text: str) -> list[str]:
    return re.split(r"[.!?]+", text)


def count_phrase_hits(text: str, phrases: set[str]) -> int:
    lowered = text.lower()
    return sum(1 for phrase in phrases if phrase in lowered)


def uppercase_ratio(text: str) -> float:
    letters = [char for char in text if char.isalpha()]
    if not letters:
        return 0.0
    return sum(1 for char in letters if char.isupper()) / len(letters)


def repetition_ratio(tokens: list[str]) -> float:
    filtered = [token for token in tokens if len(token) > 4]
    if not filtered:
        return 0.0
    counts = Counter(filtered)
    repeated = sum(count - 1 for count in counts.values() if count > 1)
    return repeated / len(filtered)


def sentence_variance(lengths: list[int]) -> float:
    if len(lengths) < 2:
        return 100.0
    mean = sum(lengths) / len(lengths)
    return sum((length - mean) ** 2 for length in lengths) / len(lengths)


def has_named_attribution(text: str) -> bool:
    return bool(re.search(r"\b[A-Z][a-z]+ [A-Z][a-z]+\b", text)) or "according to" in text.lower()


def confidence_from_distance(score: float, threshold: float) -> float:
    distance = abs(score - threshold)
    return clamp(0.58 + (distance * 0.75), 0.58, 0.96)


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))
