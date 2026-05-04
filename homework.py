from telebot import TeleBot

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


logging.basicConfig(
    filename='py_log.log',
    format='%(asctime)s [%(levelname)s] %(message)s',
    filemode='w',
)


def check_tokens():
    """
    Проверяет доступность переменных окружения, необходимых для работы \
    программы.

    Args
    ----
    None : Функция не принимает аргументов.

    Raises
    ------
    LoggingCriticalError : Возникает при отсутствии одной или нескольких \
    переменных окружения и логгируется критическая ошибка.

    Returns
    -------
    Out : Ничего не возвращает.
    """
    if not all([TELEGRAM_TOKEN, TELEGRAM_CHAT_ID, PRACTICUM_TOKEN]):
        raise LoggingCriticalError('Необходимо указать переменные окружения')


def send_message(bot: TeleBot, message: str) -> None:
    """
    Отправляет сообщение в чат с пользователем.

    Args
    ----
    bot (Telebot) : Экземпляр Telegram бота.
    message (str) : Передаваемое пользователю сообщение.

    Raises
    ------
    Exception : Возникает при ошибке отправки сообщения в Telegram чат и \
    логгируется ошибка.

    Returns
    -------
    Out : Ничего не возвращает, но отправляет сообщение в Telegram чат.
    """
    try:
        bot.send_message(chat_id=TELEGRAM_CHAT_ID, text=message)
        logging.debug(f'Успешно отправлено {message=}')
    except Exception as error:
        LoggingError(f'Ошибка при отправке сообщения в Telegram: {error}')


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
    ConnectionError : Возникает при недоступности эндпоинта и логгируется \
    ошибка.
    ResponseError : Возникает при ошибке запроса к API и логгируется ошибка

    Returns
    -------
    dict : Ответ API, приведённый к типам данных Python.
    """
    try:
        response: Response = requests.get(
            ENDPOINT, headers=HEADERS, params={'from_date': timestamp})
        if response.status_code != HTTPStatus.OK:
            raise ConnectionError(f'Эндпоинт {ENDPOINT} недоступен. '
                                  f'Код ответа: {response.status_code}')
        return response.json()
    except Exception as error:
        raise LoggingError(f'Ошибка при запросе к основному API: {error}')


def check_response(response: dict) -> None:
    """
    Проверяет ответ API на соответствие документации из урока.
    В качестве параметра функция получает ответ API, приведённый к типам данных
    Python.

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
            raise TypeError('Ответ должен быть в виде словаря.')

        if (homeworks_key := 'homeworks') not in response.keys():
            raise KeyError(f'Ключа {homeworks_key} нет в словаре.')
        homeworks = response.get(homeworks_key)

        if not isinstance(homeworks, list):
            raise TypeError(f'Значение ключа {homeworks_key} должен быть'
                            'списком.')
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
    try:
        homework_name: str = homework['homework_name']
        status = homework['status']
        verdict: str = HOMEWORK_VERDICTS[status]
    except Exception as error:
        raise LoggingError(f'Ошибка при извлечении статуса домашней работы: '
                           f'{error}')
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
