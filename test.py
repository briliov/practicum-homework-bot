from constants import PRACTICUM_TOKEN, TELEGRAM_CHAT_ID, TELEGRAM_TOKEN

pr = PRACTICUM_TOKEN
tg_t = None
tg_ch_i = None

tokens = {'PRACTICUM_TOKEN': pr,
          'TELEGRAM_TOKEN': tg_t,
          'TELEGRAM_CHAT_ID': tg_ch_i}

if missing := [name for name, value in tokens.items() if not value]:
    msg: str = (
            f'Не указанны следующие переменные окружения: {','.join(missing)}'
        )
        
    raise ValueError(msg)
    
        
