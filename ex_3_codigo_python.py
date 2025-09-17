from __future__ import annotations
from dataclasses import dataclass
from collections import deque, defaultdict
from typing import Deque, Dict, List, Iterable, Tuple, Optional
import time
import asyncio
import math

class InvalidScoreError(ValueError):
    """Lançada quando um score não atende aos requisitos de validação."""

@dataclass(frozen=True)
class Event:
    """Um evento de score associado a um usuário."""
    user_id: str
    score: float
    ts: float  # epoch seconds

def now() -> float:
    return time.time()

def validate_score(score: float) -> None:
    """Valida o score (não NaN, finito, dentro do intervalo)."""
    if score is None or isinstance(score, bool) or math.isnan(float(score)) or not math.isfinite(float(score)):
        raise InvalidScoreError("score inválido (NaN/infinito).")
    if float(score) < 0 or float(score) > 1000:
        raise InvalidScoreError("score deve estar entre 0 e 1000.")

class RollingStats:
    """
    Mantém estatísticas deslizantes por janela (em segundos).
    Armazena eventos recentes e expira os antigos sob demanda.
    """
    def __init__(self, window_sec: int = 60):
        if window_sec <= 0:
            raise ValueError("window_sec deve ser > 0")
        self.window_sec = int(window_sec)
        self._events: Deque[Event] = deque()
        self._by_user: Dict[str, Deque[Event]] = defaultdict(deque)

    def _expire(self, current_ts: Optional[float] = None) -> None:
        """Remove eventos fora da janela, em O(k) para eventos expirados."""
        cutoff = (current_ts or now()) - self.window_sec
        while self._events and self._events[0].ts < cutoff:
            ev = self._events.popleft()
            dq = self._by_user.get(ev.user_id)
            if dq and dq and dq[0].ts == ev.ts:
                dq.popleft()
            if dq and not dq:
                self._by_user.pop(ev.user_id, None)

    def add(self, user_id: str, score: float, ts: Optional[float] = None) -> None:
        """Adiciona um evento validado."""
        validate_score(score)
        ev = Event(user_id=user_id, score=float(score), ts=(ts or now()))
        self._events.append(ev)
        self._by_user[user_id].append(ev)
        self._expire(ev.ts)

    def user_avg(self, user_id: str) -> float:
        """Média do usuário na janela atual. 0.0 se sem dados."""
        self._expire()
        dq = self._by_user.get(user_id)
        if not dq:
            return 0.0
        total = sum(e.score for e in dq)
        return total / len(dq)

    def top_k(self, k: int = 5) -> List[Tuple[str, float]]:
        """
        Top-k usuários por média na janela. Empates resolvidos por ordem lexicográfica do user_id.
        Retorna lista [(user_id, average)].
        """
        self._expire()
        avgs = ((uid, sum(e.score for e in dq) / len(dq)) for uid, dq in self._by_user.items() if dq)
        # Ordena por média desc, depois user_id asc
        return sorted(avgs, key=lambda x: (-x[1], x[0]))[:max(0, k)]

    def snapshot(self) -> Dict[str, List[Event]]:
        """Cópia superficial do estado atual (para depuração/testes)."""
        self._expire()
        return {uid: list(dq) for uid, dq in self._by_user.items()}


async def fetch_profile(user_id: str) -> Dict[str, str]:
    """
    Simula uma chamada externa. Em produção haveria HTTP.
    Aqui apenas espera um pouquinho e retorna algo determinístico.
    """
    await asyncio.sleep(0.01)
    return {
        "user_id": user_id,
        "display_name": user_id.title(),
    }

async def enrich_top_k(stats: RollingStats, k: int = 3) -> List[Dict[str, object]]:
    """
    Retorna o top-k com perfis “enriquecidos”.
    Ex.: [{"user_id": "ana", "avg": 87.5, "display_name": "Ana"}]
    """
    top = stats.top_k(k)
    # Executa fetches em paralelo
    profiles = await asyncio.gather(*(fetch_profile(uid) for uid, _ in top))
    profile_map = {p["user_id"]: p for p in profiles}
    return [
        {"user_id": uid, "avg": avg, "display_name": profile_map.get(uid, {}).get("display_name", uid)}
        for uid, avg in top
    ]


def demo() -> None:
    stats = RollingStats(window_sec=30)
    t0 = now()

    stats.add("ana", 80, t0 - 5)
    stats.add("bob", 90, t0 - 4)
    stats.add("ana", 95, t0 - 3)
    stats.add("carlos", 70, t0 - 2)
    stats.add("bob", 88, t0 - 1)

    print("Média ana:", round(stats.user_avg("ana"), 2))
    print("Top 2:", stats.top_k(2))

    async def _run():
        enriched = await enrich_top_k(stats, 3)
        print("Top 3 (enriquecido):", enriched)

    asyncio.run(_run())

if __name__ == "__main__":
    demo()
