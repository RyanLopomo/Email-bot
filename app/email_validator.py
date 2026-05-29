import re

import dns.resolver


def validar_email(email: str) -> bool:
    if not email or not isinstance(email, str):
        return False

    email = email.strip()
    padrao = r"^[\w\.-]+@[\w\.-]+\.\w+$"

    return bool(re.match(padrao, email))


def extrair_dominio(email: str) -> str:
    return email.split("@", 1)[1].strip().lower()


def dominio_tem_mx(email: str) -> bool:
    try:
        dominio = extrair_dominio(email)
        resposta = dns.resolver.resolve(dominio, "MX")

        return len(resposta) > 0
    except Exception:
        return False


def validar_email_para_envio(email: str):
    """
    Retorna:
    {
        "valido": bool,
        "status": str,
        "observacao": str
    }
    """

    if not validar_email(email):
        return {
            "valido": False,
            "status": "EMAIL_INVALIDO",
            "observacao": "Formato de e-mail invalido",
        }

    if not dominio_tem_mx(email):
        return {
            "valido": False,
            "status": "SEM_MX",
            "observacao": "Dominio sem registro MX / nao recebe e-mail",
        }

    return {
        "valido": True,
        "status": "EMAIL_VALIDO",
        "observacao": "E-mail valido para tentativa de envio",
    }
