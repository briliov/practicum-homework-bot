import sys

from telebot import TeleBot
from telebot.apihelper import ApiException

import requests
from requests import Response
from http import HTTPStatus
import time
import logging

from constants import (
    PRACTICUM_TOKEN,
    TELEGRAM_TOKEN,
    TELEGRAM_CHAT_ID,
    RETRY_PERIOD,
    ENDPOINT,
    HEADERS,
    HOMEWORK_VERDICTS,
)
from errors import LoggingError, LoggingCriticalError


logger = logging.getLogger(__name__)
handler = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter(
    fmt='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
)
handler.setFormatter(formatter)
logger.addHandler(handler)


"""
PS >
Я не стал убирать «/» из DocSring'ов, потому что:
1. Линтер постоянно ругается на необходисть наличия «.», в первой строке, хотя
сторока ещё не завершена, потому что на следующей строке прододжение.
2. Отображение в функциях VSC значительно ухудшилось: неккоректные отображения
переносов и выделения параметров.
"""


def check_tokens() -> None:
    """.
    Проверяет доступность переменных окружения, необходимых для работы \
    программы.

    Args
    ----
    None : Функция не принимает аргументов.

    Raises
    ------
    LoggingCriticalError : Возникает при отсутствии переменных окружения и \
    логгируется критическая ошибка.

    Returns
    -------
    Out : Ничего не возвращает.
    """
    tokens = (PRACTICUM_TOKEN, TELEGRAM_TOKEN, TELEGRAM_CHAT_ID)

    if missing := {f'{token=}' for token in tokens if not token}:
        raise LoggingCriticalError(
            'Необходимо указать все переменные окружения: '
            f'{", ".join(missing)}',
        )


def send_message(bot: TeleBot, message: str) -> bool:
    """
    Отправляет сообщение в чат с пользователем.

    Args
    ----
    bot (Telebot) : Экземпляр Telegram бота.
    message (str) : Передаваемое пользователю сообщение.

    Raises
    ------
    ApiException : Возникает при ошибке отправки сообщения в Telegram чат и \
    логгируется ошибка.

    Returns
    -------
    bool : True, если сообщение успешно отправлено, иначе False.
    """
    try:
        bot.send_message(chat_id=TELEGRAM_CHAT_ID, text=message)
    except ApiException as error:
        LoggingError(f'Ошибка при отправке сообщения в Telegram: {error}')
        return False
    logger.debug(f'Успешно отправлено {message=}')
    return True


def get_api_answer(timestamp: int = 0) -> dict:
    """
    Делает запрос к единственному эндпоинту API-сервиса Практикум.Домашка \
    с момента, указанного в timestamp.

    Args
    ----
    timestamp (int) : Временная метка в формате Unix, с которой начинается \
    поиск домашних работ. По умолчанию - 0, что означает, что будут \
    возвращены все домашние работы.

    Raises
    ------
    LoggingError : Возникает при ошибке запроса к API и логгируется ошибка. \
    LoggingError : Возникает при несоответствии ответа API ожиданиям и \
    логгируется ошибка.

    Returns
    -------
    dict : Ответ API, приведённый к типам данных Python.
    """
    try:
        response: Response = requests.get(
            ENDPOINT, headers=HEADERS, params={'from_date': timestamp})
    except requests.exceptions.RequestException as error:
        raise LoggingError(f'Ошибка при запросе к основному API: {error}')

    try:
        if response.status_code != HTTPStatus.OK:
            raise LoggingError(
                f'Ответ API не соответствует ожиданиям: {response.status_code}'
                ' != 200')
    except LoggingError as error:
        raise LoggingError(f'Ошибка при обработке ответа API: {error}')

    return response.json()


def check_response(response: dict) -> None:
    """
    Проверяет ответ API на соответствие документации из урока.
    Args
    ----
    response (dict) : Ответ API, приведённый к типам данных Python.

    Raises
    ------
    TypeError : Возникает при несоответствии типа данных ответа API и \
    логгируется ошибка.
    KeyError : Возникает при отсутствии ключа 'homeworks' в ответе API и \
    логгируется ошибка.
    TypeError : Возникает при несоответствии типа данных по ключу 'homeworks' \
    и логгируется ошибка.

    Returns
    -------
    Out : Ничего не возвращает, но проверяет ответ API на соответствие \
    документации из урока.
    """
    try:
        if not isinstance(response, dict):
            raise TypeError('Ответ API не является словарём: ',
                            f'{type(response)} != dict')

        if (homeworks_key := 'homeworks') not in response.keys():
            raise KeyError(f'Ключа {homeworks_key} нет в словаре.')
        homeworks = response[homeworks_key]

        if not isinstance(homeworks, list):
            raise TypeError(f'Значение ключа {homeworks_key} должен быть'
                            f'списком: {type(homeworks)} != list')
    except Exception as error:
        LoggingError(f'Ошибка при проверке ответа API: {error}')
        raise error


def parse_status(homework: dict) -> str:
    """
    Извлекает из информации о конкретной домашней работе статус этой работы \
    и формирует подготовленную для отправки в Telegram строку с одним из \
    вердиктов словаря `HOMEWORK_VERDICTS`, в зависимости от статуса.

    Args
    ----
    homework (dict) : Словарь с информацией о конкретной домашней работе.

    Raises
    ------
    KeyError : Возникает при отсутствии ключей 'homework_name' или 'status' в \
    словаре `homework` и логгируется ошибка.
    KeyError : Возникает при отсутствии статуса домашней работы в словаре \
    `HOMEWORK_VERDICTS` и логгируется ошибка.

    Returns
    -------
    str : Подготовленная для отправки в Telegram строка, содержащая один из \
    вердиктов словаря `HOMEWORK_VERDICTS`.
    """
    if (homework_name_key := 'homework_name') not in homework.keys():
        raise KeyError(f'Ключа {homework_name_key} нет в словаре.')
    homework_name = homework[homework_name_key]

    if (status_key := 'status') not in homework.keys():
        raise KeyError(f'Статуса {status_key} нет в словаре.')
    status = homework[status_key]

    if status not in HOMEWORK_VERDICTS:
        raise LoggingError(f'Статуcа {status}, нет в возможных статусах.')
    verdict = HOMEWORK_VERDICTS[status]

    return f'Изменился статус проверки работы "{homework_name}". {verdict}'


def main():
    """Основная логика работы бота."""
    check_tokens()

    bot = TeleBot(TELEGRAM_TOKEN)  # type: ignore

    timestamp = int(time.time())
    timestamp = 0

    prv_message: str | None = None
    while True:
        try:
            answer: dict = get_api_answer(timestamp)
            check_response(answer)
            if (homeworks := answer['homeworks']):
                last_homework = homeworks[0]
                message: str = parse_status(last_homework)
                if message != prv_message:
                    send_message(bot, message)
                    prv_message: str | None = message
            else:
                logging.debug('Нет новых статусов домашних работ.')
        except Exception as error:
            LoggingError((failure := f'Сбой в работе программы: {error}'))
            send_message(bot, failure)
        time.sleep(RETRY_PERIOD)


if __name__ == '__main__':
    main()
