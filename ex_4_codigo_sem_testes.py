from __future__ import annotations
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import re

def fibonacci(n: int) -> int:
    """
    Calcula o n-ésimo número de Fibonacci de forma iterativa.

    Regras/contratos (ótimos para gerar testes):
    - n deve ser int >= 0.
    - fibonacci(0) == 0
    - fibonacci(1) == 1
    - Para n grandes, o resultado deve ser exato (inteiros arbitrários em Python).
    - TypeError se n não for int.
    - ValueError se n < 0.
    """
    if not isinstance(n, int):
        raise TypeError("n deve ser int")
    if n < 0:
        raise ValueError("n deve ser >= 0")

    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def slugify(text: str, max_length: int = 50) -> str:
    """
    Converte um texto em um 'slug' para URLs.

    Regras/contratos:
    - Converte para minúsculas.
    - Substitui espaços e separadores por '-'.
    - Remove caracteres fora de [a-z0-9-].
    - Colapsa múltiplos '-' em um só.
    - Remove '-' no começo/fim.
    - Limita ao max_length (corte "bruto").
    - text deve ser str (TypeError caso contrário).
    - max_length deve ser int > 0 (ValueError caso contrário).
    - Retorna string vazia se, após limpeza, não restar nada.

    Exemplos:
    - slugify("Olá, Mundo!") -> "ola-mundo"
    - slugify("A  B   C") -> "a-b-c"
    - slugify("###") -> ""
    """
    if not isinstance(text, str):
        raise TypeError("text deve ser str")
    if not isinstance(max_length, int):
        raise TypeError("max_length deve ser int")
    if max_length <= 0:
        raise ValueError("max_length deve ser > 0")

    s = text.lower()
    # Troca qualquer coisa que pareça separador por espaço
    s = re.sub(r"[\s\-_]+", " ", s)
    # Remove acentos de forma simples (opcionalmente poderia usar unicodedata)
    # Mantemos simples para facilitar testes: só troca caracteres não ASCII
    s = s.encode("ascii", "ignore").decode("ascii")
    # Troca espaços por '-'
    s = re.sub(r"\s+", "-", s)
    # Mantém apenas [a-z0-9-]
    s = re.sub(r"[^a-z0-9\-]", "", s)
    # Colapsa múltiplos '-'
    s = re.sub(r"-{2,}", "-", s)
    # Remove '-' nos extremos
    s = s.strip("-")
    # Aplica limite
    s = s[:max_length]
    # Remove '-' finais se o corte parar no meio de uma sequência
    s = s.strip("-")
    return s


def safe_divide(a: int | float | str | Decimal,
                b: int | float | str | Decimal,
                decimals: int = 2) -> Decimal:
    """
    Divide 'a' por 'b' usando Decimal e arredondamento HALF_UP.

    Regras/contratos:
    - Aceita int/float/str/Decimal para a e b (strings devem representar número).
    - ZeroDivisionError se b == 0.
    - ValueError se 'a' ou 'b' não forem parseáveis como número.
    - TypeError se 'decimals' não for int >= 0.
    - Retorna Decimal quantizado com 'decimals' casas.
    - Arredondamento: ROUND_HALF_UP (ex.: 2.345 -> 2.35 com decimals=2).

    Exemplos:
    - safe_divide(10, 4, 2) -> Decimal('2.50')
    - safe_divide("1.005", "0.1", 2) -> Decimal('10.05')
    """
    if not isinstance(decimals, int) or decimals < 0:
        raise TypeError("decimals deve ser int >= 0")

    try:
        da = Decimal(str(a)) if not isinstance(a, Decimal) else a
        db = Decimal(str(b)) if not isinstance(b, Decimal) else b
    except (InvalidOperation, ValueError):
        raise ValueError("a e b devem ser números ou strings numéricas")

    if db == 0:
        raise ZeroDivisionError("divisão por zero")

    quant = Decimal(1).scaleb(-decimals)  # 10^-decimals
    result = (da / db).quantize(quant, rounding=ROUND_HALF_UP)
    return result
