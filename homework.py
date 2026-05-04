from dotenv import load_dotenv
from telebot import TeleBot

import requests
from http import HTTPStatus
import os
import time
import logging

logging.basicConfig(filename='py_log.log', filemode='w')


load_dotenv()

PRACTICUM_TOKEN = os.getenv('PRACTICUM_TOKEN')
TELEGRAM_TOKEN = os.getenv('TOKEN')
TELEGRAM_CHAT_ID = 7790242011

RETRY_PERIOD = 600
ENDPOINT = 'https://practicum.yandex.ru/api/user_api/homework_statuses/'
HEADERS = {'Authorization': f'OAuth {PRACTICUM_TOKEN}'}


HOMEWORK_VERDICTS = {
    'approved': 'Работа проверена: ревьюеру всё понравилось. Ура!',
    'reviewing': 'Работа взята на проверку ревьюером.',
    'rejected': 'Работа проверена: у ревьюера есть замечания.',
}


def check_tokens():
    """Проверяет наличие токенов."""
    if not all([TELEGRAM_TOKEN, TELEGRAM_TOKEN, PRACTICUM_TOKEN]):
        msg: str = 'Необходимо указать переменные окружения'
        logging.critical(msg)
        raise ValueError(msg)


def send_message(bot, message):
    """Отправляет сообщение в чат с пользователем."""
    try:
        bot.send_message(
            chat_id=TELEGRAM_CHAT_ID,
            text=message,
        )
        logging.debug(f'Успешно отправлено {message=}')
    except Exception as e:
        logging.error(
            f'Возникла ошибка при отправке сообщения в Telegram: {e}')


def get_api_answer(timestamp: int = 0) -> dict:
    """
    Делает запрос к единственному эндпоинту API-сервиса.
    В качестве параметра в функцию передаётся временная метка.
    В случае успешного запроса должна вернуть ответ API,
    приведя его из формата JSON к типам данных Python.
    """
    url = 'https://practicum.yandex.ru/api/user_api/homework_statuses/'
    headers = {'Authorization': f'OAuth {PRACTICUM_TOKEN}'}
    payload = {'from_date': timestamp}
    try:
        response = requests.get(url, headers=headers, params=payload)
    except requests.exceptions.RequestException as error:
        raise ConnectionError(f'Ошибка при запросе к основному API: {error}')
    if response.status_code != HTTPStatus.OK:
        raise Exception(f'Эндпоинт {ENDPOINT} недоступен. Код ответа:'
                        f' {response.status_code}')
    return response.json()


def check_response(response: dict) -> dict | None:
    """
    Проверяет ответ API на соответствие документации из урока.
    В качестве параметра функция получает ответ API, приведённый к типам данных
    Python.
    """
    if not isinstance(response, dict):
        raise TypeError('Ответ должен быть в виде словаря.')

    homeworks_key: str = 'homeworks'

    if homeworks_key not in response.keys():
        raise KeyError(f'Ключа {homeworks_key} нет в словаре.')

    homeworks = response.get(homeworks_key)

    if not isinstance(homeworks, list):
        raise TypeError(f'Значение ключа {homeworks_key} должен быть списком.')

    if homeworks:
        return homeworks[0]
    return None


def parse_status(homework: dict) -> str:
    """
    Извлекает из информации о конкретной домашней работе статус этой работы.
    В качестве параметра функция получает только один элемент из списка
    домашних работ. В случае успеха функция возвращает подготовленную для
    отправки в Telegram строку, содержащую один из вердиктов словаря
    `HOMEWORK_VERDICTS`.
    """
    if (homework_name_key := 'homework_name') not in homework:
        raise KeyError(f'В {homework=} нет ключа {homework_name_key=} ')
    homework_name: str = homework[homework_name_key]

    if (status := homework['status']) not in HOMEWORK_VERDICTS.keys():
        raise KeyError(f'В {homework=} нет {status=}.')
    verdict: str = HOMEWORK_VERDICTS[status]

    return f'Изменился статус проверки работы "{homework_name}". {verdict}'


def main():
    """Основная логика работы бота."""
    check_tokens()

    bot = TeleBot(TELEGRAM_TOKEN)  # type: ignore

    timestamp = int(time.time())

    prv_message: str = ''
    while True:
        try:
            answer: dict = get_api_answer(timestamp)
            homework: dict = check_response(answer)
            message: str = parse_status(homework)
            if message != prv_message:
                send_message(bot, message)
                prv_message: str = message
        except Exception as error:
            msg = f'Сбой в работе программы: {error}'
            send_message(bot, msg)
        time.sleep(600)


if __name__ == '__main__':
    main()
