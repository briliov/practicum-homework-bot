import logging


class LoggingError(Exception):
    """Кастомная ошибка для обработки исключений в коде."""

    def __init__(self, message, *args):
        """Инициализация кастомной ошибки и логгирование сообщения об \
        ошибке."""
        logging.error(f"- [Техническая ошибка] {message}")
        super().__init__(message, *args)


class LoggingCriticalError(Exception):
    """Кастомная ошибка для обработки критических исключений в коде."""

    def __init__(self, message, *args):
        """Инициализация кастомной ошибки и логгирование сообщения о \
        критической ошибке."""
        logging.critical(f"- [Критическая ошибка] {message}")
        super().__init__(message, *args)
