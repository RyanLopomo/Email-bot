from app.scheduler import iniciar_agendador
from app.sender import executar_envios


if __name__ == "__main__":
    TESTAR_AGORA = True

    if TESTAR_AGORA:
        executar_envios()
    else:
        iniciar_agendador()
