from datetime import datetime

from app.ai_writer import gerar_assunto, gerar_mensagem_ia
from app.config import DAILY_LIMIT, DRY_RUN
from app.email_validator import validar_email_para_envio
from app.gmail_service import autenticar_gmail, criar_email
from app.spreadsheet import (
    carregar_planilha,
    salvar_planilha,
    selecionar_pendentes,
)


def enviar_email_gmail(
    service,
    destinatario: str,
    assunto: str,
    corpo: str,
):
    mensagem = criar_email(
        destinatario=destinatario,
        assunto=assunto,
        corpo=corpo,
    )

    if DRY_RUN:
        print("\n==============================")
        print("SIMULACAO DE ENVIO")
        print("==============================")
        print(f"Para: {destinatario}")
        print(f"Assunto: {assunto}")
        print("\nCorpo:")
        print(corpo)
        print("==============================\n")

        return {"id": "dry-run"}

    envio = (
        service.users()
        .messages()
        .send(
            userId="me",
            body=mensagem,
        )
        .execute()
    )

    return envio


def executar_envios():
    print("====================================")
    print("Iniciando rotina de envio")
    print(datetime.now().strftime("%d/%m/%Y %H:%M:%S"))
    print("====================================")

    df = carregar_planilha()
    pendentes = selecionar_pendentes(df, DAILY_LIMIT)

    if pendentes.empty:
        print("Nenhum contato pendente.")
        return

    service = None if DRY_RUN else autenticar_gmail()

    total_processado = 0
    total_ignorados = 0

    for index, linha in pendentes.iterrows():
        empresa = str(linha.get("empresa", "")).strip()
        email = str(linha.get("email", "")).strip()
        nome_recrutador = str(linha.get("nome_recrutador", "")).strip()
        cargo = str(linha.get("cargo", "")).strip()
        link_vaga = str(linha.get("link_vaga", "")).strip()

        validacao = validar_email_para_envio(email)

        if not validacao["valido"]:
            df.at[index, "status"] = validacao["status"]
            df.at[index, "observacao"] = validacao["observacao"]

            print(
                f"IGNORADO: {empresa} - {email} | "
                f"{validacao['observacao']}"
            )

            total_ignorados += 1
            continue

        try:
            assunto = gerar_assunto(empresa=empresa, cargo=cargo)

            corpo = gerar_mensagem_ia(
                empresa=empresa,
                nome_recrutador=nome_recrutador,
                cargo=cargo,
                link_vaga=link_vaga,
            )

            resultado = enviar_email_gmail(
                service=service,
                destinatario=email,
                assunto=assunto,
                corpo=corpo,
            )

            agora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

            if DRY_RUN:
                df.at[index, "status"] = "SIMULADO"
            else:
                df.at[index, "status"] = "ENVIADO"

            df.at[index, "enviado_em"] = agora
            df.at[index, "observacao"] = f"Gmail ID: {resultado.get('id')}"

            total_processado += 1

            print(f"OK: {empresa} - {email}")

        except Exception as erro:
            df.at[index, "status"] = "ERRO"
            df.at[index, "observacao"] = str(erro)

            print(f"ERRO: {empresa} - {email}")
            print(erro)

    salvar_planilha(df)

    print("====================================")
    print("Rotina finalizada.")
    print(f"Enviados/processados: {total_processado}")
    print(f"Ignorados: {total_ignorados}")
    print("====================================")
