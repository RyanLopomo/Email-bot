from app.config import CANDIDATE_NAME, OPENAI_API_KEY, TARGET_ROLE, USE_OPENAI


def gerar_mensagem_padrao(empresa, nome_recrutador, cargo, link_vaga):
    nome_destino = nome_recrutador if nome_recrutador else "time de recrutamento"
    cargo_alvo = cargo if cargo else TARGET_ROLE
    empresa_texto = f" da {empresa}" if empresa else ""
    link_texto = f"\n\nVi a vaga neste link: {link_vaga}" if link_vaga else ""

    return f"""Ola, {nome_destino}.

Meu nome e {CANDIDATE_NAME} e gostaria de me candidatar para a oportunidade de {cargo_alvo}{empresa_texto}.

Tenho conhecimentos em JavaScript, TypeScript, React, desenvolvimento web e Git/GitHub. Tambem venho desenvolvendo projetos proprios voltados para interfaces modernas e solucoes digitais para empresas.

Estou em busca de uma oportunidade como {TARGET_ROLE}, onde eu possa contribuir, aprender com o time e evoluir profissionalmente.{link_texto}

Envio meu curriculo em anexo e fico a disposicao para conversar.

Atenciosamente,
{CANDIDATE_NAME}"""


def gerar_mensagem_ia(empresa, nome_recrutador, cargo, link_vaga):
    from openai import OpenAI

    if not USE_OPENAI:
        return gerar_mensagem_padrao(empresa, nome_recrutador, cargo, link_vaga)

    if not OPENAI_API_KEY:
        return gerar_mensagem_padrao(empresa, nome_recrutador, cargo, link_vaga)

    client = OpenAI(api_key=OPENAI_API_KEY)
    nome_destino = nome_recrutador if nome_recrutador else "time de recrutamento"
    cargo_alvo = cargo if cargo else TARGET_ROLE

    prompt = f"""
Voce e um assistente que escreve e-mails profissionais de candidatura.

Crie um e-mail curto, humano e profissional em portugues do Brasil.

Dados:
- Nome do candidato: {CANDIDATE_NAME}
- Area desejada: {TARGET_ROLE}
- Empresa: {empresa}
- Recrutador ou destinatario: {nome_destino}
- Cargo/vaga desejada: {cargo_alvo}
- Link da vaga: {link_vaga if link_vaga else "nao informado"}

Experiencia/conhecimentos do candidato:
- JavaScript
- TypeScript
- React
- desenvolvimento web
- Git/GitHub
- criacao de interfaces modernas
- projetos proprios voltados para solucoes digitais e empresas

Regras:
- Nao invente experiencias.
- Nao diga que o candidato e especialista.
- Nao exagere.
- Nao use emojis.
- Nao ultrapasse 180 palavras.
- Nao use tom robotico.
- Termine com a assinatura:
{CANDIDATE_NAME}
"""

    try:
        response = client.responses.create(
            model="gpt-4.1-mini",
            input=prompt,
        )
        return response.output_text.strip()
    except Exception as erro:
        print(f"OpenAI indisponivel. Usando mensagem padrao. Motivo: {erro}")
        return gerar_mensagem_padrao(empresa, nome_recrutador, cargo, link_vaga)


def gerar_assunto(empresa, cargo):
    cargo_alvo = cargo if cargo else "Desenvolvedor de Software Junior"

    if empresa:
        return f"Candidatura | {cargo_alvo} | {CANDIDATE_NAME}"

    return f"Candidatura | {TARGET_ROLE} | {CANDIDATE_NAME}"
