from pathlib import Path
import pandas as pd

from app.config import PLANILHA_PATH


COLUNAS_OBRIGATORIAS = [
    "empresa",
    "email",
    "nome_recrutador",
    "cargo",
    "link_vaga",
    "status",
    "enviado_em",
    "observacao",
]


STATUS_BLOQUEADOS = [
    "ENVIADO",
    "SIMULADO",
    "EMAIL_INVALIDO",
    "SEM_MX",
    "BOUNCE",
]


def carregar_planilha():
    path = Path(PLANILHA_PATH)

    if not path.exists():
        raise FileNotFoundError(f"Planilha não encontrada: {PLANILHA_PATH}")

    df = pd.read_excel(path)

    for coluna in COLUNAS_OBRIGATORIAS:
        if coluna not in df.columns:
            df[coluna] = ""

    df = df.fillna("")

    return df


def salvar_planilha(df):
    df.to_excel(PLANILHA_PATH, index=False)


def selecionar_pendentes(df, limite_diario):
    df["status"] = df["status"].fillna("").astype(str)

    pendentes = df[
        (df["email"].astype(str).str.strip() != "")
        & (~df["status"].str.upper().isin(STATUS_BLOQUEADOS))
    ]

    return pendentes.head(limite_diario)