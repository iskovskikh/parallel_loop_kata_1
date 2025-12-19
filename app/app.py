import asyncio
import logging
import signal

from colorama import init

from application.process.dummy_process import DummyProcessChecker
from settings.config import print_config_job, get_config, Config
from settings.logger import init_logger


logger = logging.getLogger(__name__)

shutdown_event = asyncio.Event()

def handle_signal(sig, loop):
    logger.info(f"Получен сигнал {sig.name}, завершаем работу...")
    if not shutdown_event.is_set():
        logger.info("Signal received, shutting down...")
        shutdown_event.set()

async def run():
    logger.info("Hello from parallel-loop-kata-1!")

    checkers = [
        DummyProcessChecker(),
    ]
    for checker in checkers:
        checker.start()

    await shutdown_event.wait()

    # --- останавливаем процессы ---
    for checker in checkers:
        checker.stop()


def main():
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, handle_signal, sig, loop)
    try:
        loop.run_until_complete(run())
    finally:
        loop.close()
        logger.info("Event loop closed.")



if __name__ == "__main__":
    config: Config = get_config()
    init_logger(config=config)
    init()
    print_config_job(config=config)
    main()
