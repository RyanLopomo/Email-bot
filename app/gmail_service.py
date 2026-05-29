import base64
import mimetypes
import os
from email.message import EmailMessage
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from app.config import CV_PATH, SCOPES


GMAIL_API_HELP = (
    "A Gmail API nao esta habilitada no projeto do Google Cloud usado pelo "
    "credentials.json. Abra este link, habilite a API e tente novamente apos "
    "alguns minutos: "
    "https://console.developers.google.com/apis/api/gmail.googleapis.com/overview"
)


def autenticar_gmail():
    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists("credentials.json"):
                raise FileNotFoundError(
                    "Arquivo credentials.json nao encontrado. "
                    "Baixe ele no Google Cloud Console e coloque na raiz do projeto."
                )

            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json",
                SCOPES,
            )

            creds = flow.run_local_server(port=0)

        with open("token.json", "w", encoding="utf-8") as token:
            token.write(creds.to_json())

    return build("gmail", "v1", credentials=creds)


def criar_email(destinatario, assunto, corpo, anexo_path=CV_PATH):
    msg = EmailMessage()

    msg["To"] = destinatario
    msg["From"] = "me"
    msg["Subject"] = assunto

    msg.set_content(corpo)

    anexo = Path(anexo_path)

    if not anexo.exists():
        raise FileNotFoundError(f"CV nao encontrado: {anexo_path}")

    mime_type, _ = mimetypes.guess_type(anexo)

    if mime_type is None:
        mime_type = "application/octet-stream"

    main_type, sub_type = mime_type.split("/", 1)

    with open(anexo, "rb") as file:
        msg.add_attachment(
            file.read(),
            maintype=main_type,
            subtype=sub_type,
            filename=anexo.name,
        )

    encoded_message = base64.urlsafe_b64encode(msg.as_bytes()).decode()

    return {"raw": encoded_message}


def enviar_email_gmail(service, destinatario, assunto, corpo):
    mensagem = criar_email(
        destinatario=destinatario,
        assunto=assunto,
        corpo=corpo,
        anexo_path=CV_PATH,
    )

    try:
        envio = (
            service.users()
            .messages()
            .send(userId="me", body=mensagem)
            .execute()
        )
    except HttpError as erro:
        conteudo = erro.content.decode("utf-8", errors="ignore")
        if "accessNotConfigured" in conteudo or "gmail.googleapis.com" in conteudo:
            raise RuntimeError(GMAIL_API_HELP) from erro
        raise

    return envio
