from datetime import datetime

from app.spreadsheet import carregar_planilha, salvar_planilha
from app.email_validator import validar_email_para_envio


def validar_planilha_inteira():
    print("====================================")
    print("Iniciando validação da planilha")
    print(datetime.now().strftime("%d/%m/%Y %H:%M:%S"))
    print("====================================")

    df = carregar_planilha()

    total_validos = 0
    total_invalidos = 0

    for index, linha in df.iterrows():
        empresa = str(linha.get("empresa", "")).strip()
        email = str(linha.get("email", "")).strip()
        status_atual = str(linha.get("status", "")).strip().upper()

        if status_atual in ["ENVIADO", "SIMULADO"]:
            continue

        if not email:
            df.at[index, "status"] = "EMAIL_INVALIDO"
            df.at[index, "observacao"] = "E-mail vazio"
            total_invalidos += 1
            continue

        validacao = validar_email_para_envio(email)

        if validacao["valido"]:
            if status_atual in ["", "ERRO", "EMAIL_INVALIDO", "SEM_MX"]:
                df.at[index, "status"] = ""
                df.at[index, "observacao"] = validacao["observacao"]

            total_validos += 1

            print(f"VALIDO: {empresa} - {email}")

        else:
            df.at[index, "status"] = validacao["status"]
            df.at[index, "observacao"] = validacao["observacao"]

            total_invalidos += 1

            print(
                f"INVALIDO: {empresa} - {email} | "
                f"{validacao['observacao']}"
            )

    salvar_planilha(df)

    print("====================================")
    print("Validação finalizada.")
    print(f"E-mails válidos: {total_validos}")
    print(f"E-mails inválidos: {total_invalidos}")
    print("====================================")


if __name__ == "__main__":
    validar_planilha_inteira()