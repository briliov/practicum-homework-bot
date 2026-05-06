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
    except ApiException as error:
        msg: str = f'Ошибка при отправке сообщения в Telegram: {error}'
        logger.error(msg)
        return False
    logger.debug(f'Успешно отправлено сообщение: {message=}')
    return True


def get_api_answer(timestamp: int = 0) -> dict:
    """Делает запрос к эндпоинту API-сервиса Практикум.Домашка."""
    try:
        response: Response = requests.get(
            ENDPOINT, headers=HEADERS, params={'from_date': timestamp})
    except requests.exceptions.RequestException as error:
        msg: str = f'Ошибка при запросе к основному API: {error}'
        logger.error(msg)
        raise ConnectionError(msg)

    if response.status_code != HTTPStatus.OK:
        msg = (f'Эндпоинт {ENDPOINT} недоступен. Код ответа: '
               f'{response.status_code}')
        logger.error(msg)
        raise ValueError(msg)

    return response.json()


def check_response(response: dict) -> None:
    """Проверяет ответ API на соответствие документации из урока."""
    if not isinstance(response, dict):
        msg: str = ('Ответ API не является словарём: ',
                    f'{type(response)} != dict')
        logger.error(msg)
        raise TypeError(msg)

    if (homeworks_key := 'homeworks') not in response.keys():
        msg: str = f'Ключа {homeworks_key} нет в словаре: {response.keys()=}'
        logger.error(msg)
        raise KeyError(msg)
    homeworks = response[homeworks_key]

    if not isinstance(homeworks, list):
        msg: str = (f'Значение ключа {homeworks_key} должен быть списком: '
                    f'{type(homeworks)} != list')
        logger.error(msg)
        raise TypeError(msg)


def parse_status(homework: dict) -> str:
    """Извлекает о конкретной домашней работе статус этой работы."""
    if (homework_name_key := 'homework_name') not in homework.keys():
        msg: str = f'Ключа {homework_name_key} нет в словаре.'
        logger.error(msg)
        raise KeyError(msg)
    homework_name = homework[homework_name_key]

    if (status_key := 'status') not in homework.keys():
        msg: str = f'Статуса {status_key} нет в словаре.'
        logger.error(msg)
        raise KeyError(msg)
    status = homework[status_key]

    if status not in HOMEWORK_VERDICTS:
        msg: str = f'Статуcа {status}, нет в возможных статусах.'
        logger.error(msg)
        raise ValueError(msg)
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
            logger.error(failure := f'Сбой в работе программы: {error}')
            send_message(bot, failure)
        time.sleep(RETRY_PERIOD)


if __name__ == '__main__':
    main()
