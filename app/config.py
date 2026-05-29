import os
from dotenv import load_dotenv


load_dotenv()


OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
USE_OPENAI = os.getenv("USE_OPENAI", "true").lower() == "true"

CANDIDATE_NAME = os.getenv("CANDIDATE_NAME", "Seu Nome")
TARGET_ROLE = os.getenv(
    "TARGET_ROLE",
    "Desenvolvedor de Software Junior ou Estagio em Desenvolvimento",
)

PLANILHA_PATH = os.getenv("PLANILHA_PATH", "data/empresas.xlsx")
CV_PATH = os.getenv("CV_PATH", "data/curriculo.pdf")

DAILY_LIMIT = int(os.getenv("DAILY_LIMIT", "10"))
SEND_HOUR = int(os.getenv("SEND_HOUR", "9"))
SEND_MINUTE = int(os.getenv("SEND_MINUTE", "30"))

DRY_RUN = os.getenv("DRY_RUN", "true").lower() == "true"

SCOPES = ["https://www.googleapis.com/auth/gmail.send"]
