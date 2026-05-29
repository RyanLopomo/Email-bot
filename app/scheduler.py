from apscheduler.schedulers.blocking import BlockingScheduler

from app.config import DAILY_LIMIT, DRY_RUN, SEND_HOUR, SEND_MINUTE
from app.sender import executar_envios


def iniciar_agendador():
    scheduler = BlockingScheduler(timezone="America/Sao_Paulo")

    scheduler.add_job(
        executar_envios,
        "cron",
        hour=SEND_HOUR,
        minute=SEND_MINUTE,
    )

    print("=" * 50)
    print("Sistema iniciado.")
    print(f"Horario configurado: {SEND_HOUR:02d}:{SEND_MINUTE:02d}")
    print(f"Limite diario: {DAILY_LIMIT}")
    print(f"Modo simulacao: {DRY_RUN}")
    print("=" * 50)

    scheduler.start()
