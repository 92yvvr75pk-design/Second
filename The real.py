from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes, ConversationHandler

TOKEN = "8824424965:AAG9Nxx248hgqPTYdFlN7JlekzuZFTjOUAw"

OUR_PRICE = 5.5        # € per 1000 robux
OFFICIAL  = 0.0125     # € per 1 robux
TAX       = 0.30       # 30%
MIN_ROBUX = 1000

CHOOSING, TYPING = range(2)

def calc(robux_before_tax):
    receive     = robux_before_tax * (1 - TAX)
    our_cost    = (robux_before_tax / 1000) * OUR_PRICE
    offic_cost  = robux_before_tax * OFFICIAL
    savings     = offic_cost - our_cost
    pct         = (savings / offic_cost) * 100
    return receive, our_cost, offic_cost, savings, pct

def result_msg(robux_before_tax):
    receive, our_cost, offic_cost, savings, pct = calc(robux_before_tax)
    return (
        f"🎮 *Souk Robux Calculator*\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"📦 Robux ordered: `{robux_before_tax:,.0f}`\n"
        f"📩 Robux you receive: `{receive:,.0f}` _(after 30% tax)_\n\n"
        f"💸 Official price: `€{offic_cost:.4f}`\n"
        f"✅ Our price: `€{our_cost:.4f}`\n\n"
        f"🤑 You save: `€{savings:.4f}` _({pct:.1f}% cheaper!)_\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"_Min. order: 1,000 Robux_"
    )

def budget_msg(budget_eur):
    robux = (budget_eur / OUR_PRICE) * 1000
    receive = robux * (1 - TAX)
    offic_robux = budget_eur / OFFICIAL
    return (
        f"💶 *Souk — Budget Calculator*\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"💰 Your budget: `€{budget_eur:.2f}`\n\n"
        f"✅ Robux from us: `{robux:,.0f}` _(before tax)_\n"
        f"📩 You receive: `{receive:,.0f}` _(after 30% tax)_\n\n"
        f"💸 Official would give you: `{offic_robux:,.0f}` Robux\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"_Min. order: 1,000 Robux_"
    )

def main_menu():
    keyboard = [
        [InlineKeyboardButton("🎮 How much do X Robux cost?", callback_data="mode_robux")],
        [InlineKeyboardButton("💶 How many Robux for my budget?", callback_data="mode_budget")],
        [InlineKeyboardButton("📩 What do I receive after tax?", callback_data="mode_receive")],
    ]
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Welcome to *Souk Calculator* 🛒\n\n"
        "We sell Robux at *€5.50 per 1,000* 💰\n"
        "Official price is €0.0125 per Robux 😬\n\n"
        "What do you wanna calculate?",
        parse_mode="Markdown",
        reply_markup=main_menu()
    )
    return CHOOSING

async def button(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    ctx.user_data["mode"] = query.data

    prompts = {
        "mode_robux":   "📦 Type how many Robux you want to buy:\n_(min. 1,000)_",
        "mode_budget":  "💶 Type your budget in € _(e.g. 10 or 25.50)_:",
        "mode_receive": "📩 Type how many Robux you want to *receive* after tax:\n_(min. 1,000)_",
    }
    await query.edit_message_text(prompts[query.data], parse_mode="Markdown")
    return TYPING

async def handle_input(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    mode = ctx.user_data.get("mode")
    text = update.message.text.replace(",", ".").strip()

    try:
        amount = float(text)
    except ValueError:
        await update.message.reply_text("❌ Please enter a valid number!")
        return TYPING

    if mode == "mode_robux":
        if amount < MIN_ROBUX:
            await update.message.reply_text("❌ Minimum is 1,000 Robux!")
            return TYPING
        msg = result_msg(amount)

    elif mode == "mode_budget":
        robux = (amount / OUR_PRICE) * 1000
        if robux < MIN_ROBUX:
            await update.message.reply_text(f"❌ Minimum budget is €{OUR_PRICE * MIN_ROBUX / 1000:.2f} for 1,000 Robux!")
            return TYPING
        msg = budget_msg(amount)

    elif mode == "mode_receive":
        robux_before = amount / (1 - TAX)
        if amount < MIN_ROBUX:
            await update.message.reply_text("❌ Minimum received is 1,000 Robux!")
            return TYPING
        msg = result_msg(robux_before)

    keyboard = [[InlineKeyboardButton("🔄 Calculate again", callback_data=mode)],
                [InlineKeyboardButton("🏠 Main menu", callback_data="menu")]]
    await update.message.reply_text(msg, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))
    return CHOOSING

async def back_menu(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "menu":
        await query.edit_message_text(
            "👋 Welcome to *Souk Calculator* 🛒\n\nWhat do you wanna calculate?",
            parse_mode="Markdown",
            reply_markup=main_menu()
        )
        return CHOOSING
    ctx.user_data["mode"] = query.data
    prompts = {
        "mode_robux":   "📦 Type how many Robux you want to buy:\n_(min. 1,000)_",
        "mode_budget":  "💶 Type your budget in € _(e.g. 10 or 25.50)_:",
        "mode_receive": "📩 Type how many Robux you want to *receive* after tax:\n_(min. 1,000)_",
    }
    await query.edit_message_text(prompts[query.data], parse_mode="Markdown")
    return TYPING

def main():
    app = Application.builder().token(TOKEN).build()
    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            CHOOSING: [CallbackQueryHandler(back_menu)],
            TYPING:   [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_input),
                CallbackQueryHandler(back_menu),
            ],
        },
        fallbacks=[CommandHandler("start", start)],
    )
    app.add_handler(conv)
    print("🤖 Souk Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
