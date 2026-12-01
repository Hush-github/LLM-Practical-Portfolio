"""Translation-assisted retrieval uses the same local generator; quality is not assumed."""
from config import LANGUAGES
from ollama_client import generate

def to_english(question, language, model):
    if language=='en': return question
    translated=generate(model, question, f'Translate this {LANGUAGES[language]} university question into English. Preserve names, numbers, module codes and the original meaning. Output only the translated question. Do not answer it.',limit=120)
    if not translated: raise RuntimeError('Translation returned no text.')
    return translated
