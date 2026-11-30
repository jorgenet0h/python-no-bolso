"""Exercícios de exemplo para o e2e (D-31): 1 de cada tipo, iniciante e variaveis.
Em prever_saida a opção certa é o índice 1."""

SEMENTE_E2E = {
    "prever_saida": {
        "enunciado": "O que o código imprime?",
        "codigo": "x = 2\ny = 3\nprint(x + y)",
        "opcoes": ["4", "5", "6", "23"], "gabarito": [1], "saida_esperada": "5\n",
    },
    "completar_lacuna": {
        "enunciado": "Complete a lacuna para imprimir 10.",
        "codigo": "total = 4 + ___\nprint(total)",
        "opcoes": ["5", "6", "7", "8"], "gabarito": [1], "saida_esperada": "10\n",
    },
    "ordenar_linhas": {
        "enunciado": "Ordene e indente as linhas para imprimir 3.",
        "codigo": "",
        "opcoes": ["print(total)", "for i in range(3):", "total += i", "total = 0"],
        "gabarito": [[3, 0], [1, 0], [2, 1], [0, 0]], "saida_esperada": "3\n",
    },
    "achar_bug": {
        "enunciado": "Qual linha tem o bug?",
        "codigo": "n = 5\nsoma = 0\nfor i in range(n):\n    soma += i\nprint(soma)",
        "opcoes": ["n = 5", "soma = 0", "for i in range(n):", "soma += i"],
        "gabarito": [2], "saida_esperada": "15\n",
        "codigo_corrigido": "n = 5\nsoma = 0\nfor i in range(1, n + 1):\n    soma += i\nprint(soma)",
    },
}
