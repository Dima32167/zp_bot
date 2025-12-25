import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

# Используем токен из переменной окружения
TOKEN = os.environ['TOKEN']

# Словарь для хранения данных пользователей
users = {}

# Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    users[chat_id] = {}
    await update.message.reply_text('Введи свой оклад:')

# Обработка всех сообщений
async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    if chat_id not in users:
        await update.message.reply_text('Напиши /start')
        return

    data = users[chat_id]

    try:
        value = float(update.message.text)
    except ValueError:
        await update.message.reply_text('Пиши ТОЛЬКО число')
        return

    if 'oklad' not in data:
        data['oklad'] = value
        await update.message.reply_text('Введи общее кол-во часов:')
        return

    if 'ob_h' not in data:
        data['ob_h'] = value
        await update.message.reply_text('Введи количество ночных часов:')
        return

    if 'nochi' not in data:
        data['nochi'] = value
        await update.message.reply_text('Введи норму часов на месяц:')
        return

    if 'norma' not in data:
        data['norma'] = value
        await update.message.reply_text('Введи премию (%):')
        return

    if 'premia' not in data:
        data['premia'] = value
        await update.message.reply_text('Часы с 1 по 16 включительно:')
        return

    if 'avans2' not in data:
        data['avans2'] = value
        await update.message.reply_text('Ночные часы с 1 по 16 включительно:')
        return

    if 'avans1' not in data:
        data['avans1'] = value
        await update.message.reply_text('Количество двояников:')
        return

    if 'dvoiniki' not in data:
        data['dvoiniki'] = value

        # ===== Расчёт з/п =====
        stoim_1h = data['oklad'] / data['norma']
        zp_po_okladu = stoim_1h * data['ob_h']

        you_primia = (
            zp_po_okladu +
            (zp_po_okladu * 0.04) +
            ((stoim_1h * data['nochi']) * 0.4)
        ) / 100 * data['premia']

        avans = (
            (data['avans2'] * stoim_1h) +
            ((data['avans1'] * stoim_1h) * 0.4) +
            ((data['avans2'] * stoim_1h) * 0.04)
        ) * 0.87

        nochi = data['nochi'] * stoim_1h * 0.4
        pererab = data['dvoiniki'] * 12 * stoim_1h
        moloko = data['ob_h'] * 6.236

        zp = (
            zp_po_okladu +
            zp_po_okladu * 0.04 +
            you_primia +
            nochi +
            pererab +
            moloko
        ) * 0.87

        await update.message.reply_text(
            f'💰 ТВОЯ ЗП, РАБОТЯГА:\n\n'
            f'Итого: {zp:.2f}\n'
            f'Аванс: {avans:.2f}\n'
            f'Ночные: {nochi:.2f}\n'
            f'Переработка: {pererab:.2f}'
        )

        users.pop(chat_id)

# Основная функция
def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler('start', start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))
    app.run_polling()

if __name__ == '__main__':
    main()

