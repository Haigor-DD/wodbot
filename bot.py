import os
from collections import defaultdict
from telebot import TeleBot, types
from wood import calculate_frame

TOKEN = os.environ['BOT_TOKEN']
bot = TeleBot(TOKEN)

# {(chat_id, user_id): {step, L, H, frames, totals}}
sessions = {}


def get_session(chat_id, user_id):
    key = (chat_id, user_id)
    if key not in sessions:
        sessions[key] = _new_session()
    return sessions[key]


def reset_session(chat_id, user_id):
    sessions[(chat_id, user_id)] = _new_session()


def _new_session():
    return {
        'step': 'length',
        'L': None,
        'H': None,
        'frames': [],
        'totals': defaultdict(int),
    }


def _more_keyboard():
    kb = types.InlineKeyboardMarkup()
    kb.row(
        types.InlineKeyboardButton('➕ Ещё раму', callback_data='add'),
        types.InlineKeyboardButton('📋 Итого', callback_data='total'),
    )
    return kb


def _pieces_text(pieces, quantity=1):
    return '\n'.join(f'  {name} — {count * quantity} шт' for name, count in pieces.items())


@bot.message_handler(commands=['start', 'new'])
def cmd_start(msg):
    chat_id = msg.chat.id
    user_id = msg.from_user.id
    reset_session(chat_id, user_id)
    bot.send_message(
        chat_id,
        '🪵 *Расчёт рамы из бруска*\n\n'
        'Введи длину рамы в метрах\n'
        '_Пример: `3` или `2,5`_',
        parse_mode='Markdown',
    )


@bot.message_handler(func=lambda m: True)
def handle_text(msg):
    chat_id = msg.chat.id
    user_id = msg.from_user.id
    s = get_session(chat_id, user_id)
    text = msg.text.strip().replace(',', '.')

    if s['step'] == 'length':
        try:
            s['L'] = float(text) * 100
            s['step'] = 'height'
            bot.send_message(chat_id, 'Введи высоту рамы в метрах:')
        except ValueError:
            bot.send_message(chat_id, '❌ Введи число, например: `3` или `2,5`', parse_mode='Markdown')

    elif s['step'] == 'height':
        try:
            s['H'] = float(text) * 100
            s['step'] = 'quantity'
            bot.send_message(chat_id, 'Сколько таких рам?')
        except ValueError:
            bot.send_message(chat_id, '❌ Введи число, например: `2` или `2,5`', parse_mode='Markdown')

    elif s['step'] == 'quantity':
        try:
            N = int(text)
            if N <= 0:
                raise ValueError
            pieces = calculate_frame(s['L'], s['H'])
            frame_num = len(s['frames']) + 1
            L_m = s['L'] / 100
            H_m = s['H'] / 100

            text_out = (
                f'*Рама {frame_num}* ({L_m} × {H_m} м) × {N} шт:\n'
                + _pieces_text(pieces, N)
            )

            for name, count in pieces.items():
                s['totals'][name] += count * N
            s['frames'].append((L_m, H_m, N))
            s['step'] = 'length'

            bot.send_message(chat_id, text_out, parse_mode='Markdown', reply_markup=_more_keyboard())

        except ValueError:
            bot.send_message(chat_id, '❌ Введи целое число больше 0, например: `2`', parse_mode='Markdown')


@bot.callback_query_handler(func=lambda c: True)
def handle_callback(call):
    chat_id = call.message.chat.id
    user_id = call.from_user.id
    s = get_session(chat_id, user_id)
    bot.answer_callback_query(call.id)

    if call.data == 'add':
        s['step'] = 'length'
        bot.send_message(chat_id, 'Введи длину следующей рамы в метрах:')

    elif call.data == 'total':
        if not s['totals']:
            bot.send_message(chat_id, 'Нет данных для итога.')
            return

        lines = ['📋 *ИТОГО ПО ВСЕМ РАМАМ:*\n']
        lines.append(_pieces_text(s['totals']))
        lines.append('\n/new — начать новый расчёт')

        bot.send_message(chat_id, '\n'.join(lines), parse_mode='Markdown')
        reset_session(chat_id, user_id)


if __name__ == '__main__':
    print('Бот запущен...')
    bot.infinity_polling()
