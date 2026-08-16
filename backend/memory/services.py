"""
Oddiy (regex asosidagi) memory servisi.
Kelajakda vector search / embeddings bilan almashtirish mumkin —
chat/views.py bu servisning interfeysiga (get_relevant_memories,
maybe_store_memory) tayanadi, ichki logikani xohlagancha o'zgartirish mumkin.
"""
import re

from .models import Memory

TRIGGER_PATTERNS = [
    r"mening ismim (?P<value>[\w']+)",
    r"men (?P<value>[\w'\s]+) yashayman",
    r"meni (?P<value>[\w'\s]+) deb chaqir",
]


def get_relevant_memories(user, message: str, limit: int = 5) -> list[str]:
    return list(
        Memory.objects.filter(user=user).order_by('-created_at').values_list('content', flat=True)[:limit]
    )


def maybe_store_memory(user, message: str) -> None:
    lowered = message.lower()
    for pattern in TRIGGER_PATTERNS:
        match = re.search(pattern, lowered)
        if match:
            Memory.objects.create(user=user, content=message.strip())
            return
