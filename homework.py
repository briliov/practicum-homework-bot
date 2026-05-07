import sys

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


logger = logging.getLogger(__name__)
handler = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter(
    fmt='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
)
handler.setFormatter(formatter)
logger.addHandler(handler)


def check_tokens() -> None:
    """Проверяет доступность переменных окружения необходимых для работы."""
    tokens = {'PRACTICUM_TOKEN': PRACTICUM_TOKEN,
              'TELEGRAM_TOKEN': TELEGRAM_TOKEN,
              'TELEGRAM_CHAT_ID': TELEGRAM_CHAT_ID}

    if missing := [name for name, value in tokens.items() if not value]:
        msg: str = (
            f'Не указанны следующие переменные окружения: {','.join(missing)}'
        )
        logger.critical(msg)
        raise ValueError(msg)


def send_message(bot: TeleBot, message: str) -> bool:
    """Отправляет сообщение в чат с пользователем."""
    try:
        bot.send_message(chat_id=TELEGRAM_CHAT_ID, text=message)
    except Exception as error:
        logger.error(f'Ошибка при отправке сообщения в Telegram: {error}')
        return False
    logger.debug(f'Успешно отправлено сообщение: {message=}')
    return True


def get_api_answer(timestamp: int = 0) -> dict:
    """Делает запрос к эндпоинту API-сервиса Практикум.Домашка."""
    try:
        response: Response = requests.get(
            ENDPOINT, headers=HEADERS, params={'from_date': timestamp})
    except requests.exceptions.RequestException as error:
        raise ConnectionError(f'Ошибка при запросе к основному API: {error}')

    if response.status_code != HTTPStatus.OK:
        raise ValueError(f'Эндпоинт {ENDPOINT} недоступен. Код ответа: '
                         f'{response.status_code}' != {HTTPStatus.OK})

    return response.json()


def check_response(response: dict) -> None:
    """Проверяет ответ API на соответствие документации из урока."""
    if not isinstance(response, dict):
        raise TypeError('Ответ API не является словарём: ',
                        f'{type(response)} != dict')

    if (homeworks_key := 'homeworks') not in response.keys():
        raise KeyError(f'Ключа {homeworks_key} нет в словаре: '
                       f'{response.keys()=}')
    homeworks = response[homeworks_key]

    if not isinstance(homeworks, list):
        raise TypeError(f'Значение ключа {homeworks_key} должен быть списком: '
                        f'{type(homeworks)} != list')


def parse_status(homework: dict) -> str:
    """Извлекает о конкретной домашней работе статус этой работы."""
    if (homework_name_key := 'homework_name') not in homework.keys():
        raise KeyError(f'Ключа {homework_name_key} нет в словаре.')
    homework_name = homework[homework_name_key]

    if (status_key := 'status') not in homework.keys():
        raise KeyError(f'Статуса {status_key} нет в словаре.')
    status = homework[status_key]

    if status not in HOMEWORK_VERDICTS:
        raise ValueError(f'Статуcа {status}, нет в возможных статусах.')
    verdict = HOMEWORK_VERDICTS[status]

    return f'Изменился статус проверки работы "{homework_name}". {verdict}'


def main():
    """Основная логика работы бота."""
    check_tokens()

    bot = TeleBot(TELEGRAM_TOKEN)  # type: ignore

    timestamp = int(time.time())

    prv_message: str | None = None
    prv_error_message: str | None = None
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
                logger.debug('Нет новых статусов домашних работ.')
            prv_error_message: str | None = None
        except Exception as error:
            error_message: str | None = f'Сбой в работе программы: {error}'
            if error_message != prv_error_message:
                logger.error(error_message)
                send_message(bot, error_message)
                prv_error_message: str | None = error_message
        time.sleep(RETRY_PERIOD)


if __name__ == '__main__':
    main()
