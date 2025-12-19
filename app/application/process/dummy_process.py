import logging

from application.process.base_process import BaseProcess, ProcessChecker
from colorama import Fore, Style

logger = logging.getLogger(__name__)

class DummyProcess(BaseProcess):
    def __init__(
        self,
        *args,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)
        logger.debug(f"Init {self.name}")

    def run(self):
        self.start_running()

        while self.is_running:
            logger.debug(
                f"Running process {self.name} [{Fore.CYAN}{self.pid}{Style.RESET_ALL}]"
            )
            self.terminate_flag.wait(timeout=1)


class DummyProcessChecker(ProcessChecker[DummyProcess]):
    process_type = DummyProcess
