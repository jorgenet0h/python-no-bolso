"""Enums do domínio (SPEC.md, cabeçalho; D-01 a D-03)."""

TIPOS = ("prever_saida", "completar_lacuna", "ordenar_linhas", "achar_bug")
# Tipo do modo "Montar código" (REQ-047). Fora de TIPOS de propósito: filtros, progresso e o modo
# Praticar seguem só com os quatro tipos acima. Só o gerador e o validador conhecem este.
TIPO_MONTAR_BLOCOS = "montar_blocos"
TIPOS_GERADOR = TIPOS + (TIPO_MONTAR_BLOCOS,)
NIVEIS = ("iniciante", "intermediario", "avancado")
TEMAS = ("variaveis", "condicionais", "lacos", "listas", "funcoes", "strings", "dicionarios", "erros")
