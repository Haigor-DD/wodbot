import os
from collections import defaultdict
from telebot import TeleBot, types
from wood import calculate_frame

TOKEN = os.environ['BOT_TOKEN']
bot = TeleBot(TOKEN)

# {user_id: {step, L, H, frames, totals}}
sessions = {}


def get_session(uid):
    if uid not in sessions:
        sessions[uid] = _new_session()
    return sessions[uid]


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
    uid = msg.from_user.id
    sessions[uid] = _new_session()
    bot.send_message(
        uid,
        '🪵 *Расчёт рамы из бруска*\n\n'
        'Введи длину рамы в метрах\n'
        '_Пример: `3` или `2,5`_',
        parse_mode='Markdown',
    )


@bot.message_handler(func=lambda m: True)
def handle_text(msg):
    uid = msg.from_user.id
    s = get_session(uid)
    text = msg.text.strip().replace(',', '.')

    if s['step'] == 'length':
        try:
            s['L'] = float(text) * 100
            s['step'] = 'height'
            bot.send_message(uid, 'Введи высоту рамы в метрах:')
        except ValueError:
            bot.send_message(uid, '❌ Введи число, например: `3` или `2,5`', parse_mode='Markdown')

    elif s['step'] == 'height':
        try:
            s['H'] = float(text) * 100
            s['step'] = 'quantity'
            bot.send_message(uid, 'Сколько таких рам?')
        except ValueError:
            bot.send_message(uid, '❌ Введи число, например: `2` или `2,5`', parse_mode='Markdown')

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

            bot.send_message(uid, text_out, parse_mode='Markdown', reply_markup=_more_keyboard())

        except ValueError:
            bot.send_message(uid, '❌ Введи целое число больше 0, например: `2`', parse_mode='Markdown')

    else:
        bot.send_message(uid, 'Напиши /new чтобы начать новый расчёт.')


@bot.callback_query_handler(func=lambda c: True)
def handle_callback(call):
    uid = call.from_user.id
    s = get_session(uid)
    bot.answer_callback_query(call.id)

    if call.data == 'add':
        s['step'] = 'length'
        bot.send_message(uid, 'Введи длину следующей рамы в метрах:')

    elif call.data == 'total':
        if not s['totals']:
            bot.send_message(uid, 'Нет данных для итога.')
            return

        lines = ['📋 *ИТОГО ПО ВСЕМ РАМАМ:*\n']
        lines.append(_pieces_text(s['totals']))
        lines.append('\n/new — начать новый расчёт')

        bot.send_message(uid, '\n'.join(lines), parse_mode='Markdown')
        sessions[uid] = _new_session()


if __name__ == '__main__':
    print('Бот запущен...')
    bot.infinity_polling()
