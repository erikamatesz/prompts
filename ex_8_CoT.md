Você é um especialista em algoritmos.

Recebeu o seguinte código em Python que deveria calcular números primos até n, mas está retornando resultados incorretos.

Tarefa:

Analise o código.

Raciocine passo a passo (mostre o raciocínio antes da conclusão).

Aponte onde está o erro, explique o motivo e sugira uma correção.

Código:

def primos_ate_n(n):
    primos = []
    for i in range(2, n):
        for j in range(2, i):
            if i % j == 0:
                break
        else:
            primos.append(i)
    return primos

print(primos_ate_n(10))
