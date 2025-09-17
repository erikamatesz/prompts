def calcular_descontos(produto, quantidade, preco_unitario):
    if produto == "caneta":
        if quantidade > 100:
            return quantidade * preco_unitario * 0.9
        else:
            return quantidade * preco_unitario
    elif produto == "caderno":
        if quantidade > 50:
            return quantidade * preco_unitario * 0.85
        else:
            return quantidade * preco_unitario
    elif produto == "mochila":
        if quantidade > 10:
            return quantidade * preco_unitario * 0.8
        else:
            return quantidade * preco_unitario
    else:
        return quantidade * preco_unitario
