import ctypes
import logging
from multiprocessing import Process, Value, Event
import signal as sgn
from typing import TypeVar, Generic, Any

from colorama import Fore, Style

logger = logging.getLogger(__name__)

class BaseProcess(Process):
    def __init__(
        self,
        *args,
        **kwargs,
    ) -> None:
        super().__init__(*args, **kwargs)
        # self.logger = logging.getLogger(self.__class__.__name__)
        self._is_running = Value(ctypes.c_bool, False, lock=True)
        self.terminate_flag = Event()

    def _signal_handler(self, signum: int, frame: Any) -> None:
        logger.debug(f"Stopping process with signal {signum}")
        self.stop_running()

    def start_running(self) -> None:
        sgn.signal(sgn.SIGTERM, self._signal_handler)
        self._is_running.value = True

    def stop_running(self) -> None:
        self._is_running.value = False
        self.terminate_flag.set()

    @property
    def is_running(self) -> bool:
        return self._is_running.value


BaseProcessType = TypeVar("BaseProcessType", bound=BaseProcess)


class ProcessChecker(Generic[BaseProcessType]):
    process_type: type[BaseProcessType]

    def __init__(
        self,
        *process_args,
        **process_kwargs,
    ) -> None:
        self.log = logging.getLogger(self.__class__.__name__)
        self.process_args = process_args
        self.process_kwargs = process_kwargs
        self.process_instance = self.process_type(
            *self.process_args,
            **self.process_kwargs,
        )

    def healthcheck(self) -> bool:  # True если здоров
        return self.process_instance.is_alive()

    def restart(self) -> None:
        self.log.info(
            f"Restart process"
            f" {Fore.GREEN}'{self.process_instance.name}'{Style.RESET_ALL}"
            f" [{Fore.CYAN}{self.process_instance.pid}{Style.RESET_ALL}]"
        )
        self.stop()
        self.process_instance: BaseProcessType = self.process_type(
            *self.process_args,
            **self.process_kwargs,
        )
        self.start()

    def start(self) -> None:
        self.log.info(
            f"Starting process {Fore.GREEN}'{self.process_instance.name}'{Style.RESET_ALL}"
        )
        try:
            self.process_instance.start()
            self.log.info(
                f"Started process"
                f" {Fore.GREEN}'{self.process_instance.name}'{Style.RESET_ALL}"
                f" [{Fore.CYAN}{self.process_instance.pid}{Style.RESET_ALL}]"
            )

        except Exception as ex:
            self.log.exception(
                f"Caught exception {ex.__repr__()} while starting "
                f"process {Fore.GREEN}{self.name}{Style.RESET_ALL} failed."
            )
            self.stop()
            exit()

    def stop(self) -> None:
        self.log.warning(
            f"Stop process"
            f" {Fore.GREEN}{self.process_instance.name}{Style.RESET_ALL}"
            f" [{Fore.CYAN}{self.process_instance.pid}{Style.RESET_ALL}]"
        )
        self.process_instance.stop_running()
        self.process_instance.join(3)
        exitcode = self.process_instance.exitcode
        if exitcode is None:
            self.process_instance.kill()
            self.log.warning(
                f"Process"
                f" {Fore.GREEN}{self.process_instance.name}{Style.RESET_ALL}"
                f" [{Fore.CYAN}{self.process_instance.pid}{Style.RESET_ALL}]"
                f" forcibly killed"
            )
        else:
            self.log.info(
                f"Process"
                f" {Fore.GREEN}{self.process_instance.name}{Style.RESET_ALL}"
                f" [{Fore.CYAN}{self.process_instance.pid}{Style.RESET_ALL}]"
                f" gracefully stopped with code {exitcode}"
            )

    @property
    def pid(self) -> int | None:
        return self.process_instance.pid

    @property
    def name(self) -> str:
        return self.process_instance.name
