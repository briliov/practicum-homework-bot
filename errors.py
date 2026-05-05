import logging
import sys

logger = logging.getLogger(__name__)
handler = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter(
    fmt='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
)
handler.setFormatter(formatter)
logger.addHandler(handler)


class LoggingError(Exception):
    """Кастомная ошибка для обработки исключений в коде."""

    def __init__(self, message, *args):
        """Инициализация кастомной ошибки и логгирование сообщения ошибке."""
        logger.error(f"- [Техническая ошибка] {message}")
        super().__init__(message, *args)


class LoggingCriticalError(Exception):
    """Кастомная ошибка для обработки критических исключений в коде."""

    def __init__(self, message, *args):
        """
        Инициализация кастомной ошибки и логгирование сообщения о критической \
        ошибке.
        """
        logger.critical(f"- [Критическая ошибка] {message}")
        super().__init__(message, *args)
