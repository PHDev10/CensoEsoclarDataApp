import sys
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

ARQUIVO_MATRICULA = (
    BASE_DIR / "microdados_censo_escolar_2025" / "dados" / "Tabela_Matricula_2025.csv"
)
ARQUIVO_ESCOLA = (
    BASE_DIR / "microdados_censo_escolar_2025" / "dados" / "Tabela_Escola_2025.csv"
)
ARQUIVO_SAIDA = BASE_DIR / "datasets" / "escolas_pb_matriculas_2025.json"

COLUNAS_SAIDA = [
    "no_entidade",
    "co_entidade",
    "no_uf",
    "sg_uf",
    "co_uf",
    "no_municipio",
    "co_municipio",
    "no_mesorregiao",
    "co_mesorregiao",
    "no_microrregiao",
    "co_microrregiao",
    "nu_ano_censo",
    "no_regiao",
    "co_regiao",
    "qt_mat_bas",
    "qt_mat_inf",
    "qt_mat_fund",
    "qt_mat_med",
    "qt_mat_prof",
    "qt_mat_eja",
    "qt_mat_esp",
]


def processar_dados() -> pd.DataFrame:
    escolas = pd.read_csv(
        ARQUIVO_ESCOLA,
        encoding="latin-1",
        sep=";",
        low_memory=False,
    ).rename(columns=str.lower)

    matriculas = pd.read_csv(
        ARQUIVO_MATRICULA,
        encoding="latin-1",
        sep=";",
        low_memory=False,
    ).rename(columns=str.lower)
    colunas_repetidas = matriculas.columns.intersection(escolas.columns).drop(
        "co_entidade", errors="ignore"
    )
    matriculas = matriculas.drop(columns=colunas_repetidas)
    junto = pd.merge(escolas, matriculas, on="co_entidade")
    filtrado = junto[junto["co_uf"] == 25].copy()
    ordenado = filtrado.sort_values("qt_mat_bas", ascending=False)

    return ordenado


def exibir_tabela(df: pd.DataFrame, titulo: str = "TOP 30"):
    for i, (_, row) in enumerate(df.iterrows(), 1):
        nome = str(row.get("no_entidade", "N/A"))[:58]


def salvar_json(df: pd.DataFrame, caminho: Path):
    final = df[COLUNAS_SAIDA]

    caminho.parent.mkdir(parents=True, exist_ok=True)
    final.to_json(
        caminho,
        orient="records",
        indent=4,
        force_ascii=False,
    )


def main():
    if "--help" in sys.argv or "-h" in sys.argv:
        print(__doc__)
        return

    exibir_todos = "--all" in sys.argv

    try:
        dados_ordenados = processar_dados()
        if exibir_todos:
            dados_para_exibir = dados_ordenados
            titulo = "TODAS AS"
        else:
            dados_para_exibir = dados_ordenados.head(30)
            titulo = "TOP 30"

        exibir_tabela(dados_para_exibir, titulo)
        dados_para_salvar = dados_ordenados.head(30)
        salvar_json(dados_para_salvar, ARQUIVO_SAIDA)
        print("\nProcessamento concluido com sucesso!")

    except FileNotFoundError as e:
        print(f"\nERRO: Arquivo nao encontrado - {e}", file=sys.stderr)
        print(
            "Certifique-se de que os arquivos CSV estao no diretorio esperado.",
            file=sys.stderr,
        )
        sys.exit(1)
    except Exception as e:
        print(f"\nERRO: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
