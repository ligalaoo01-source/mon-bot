#!/usr/bin/env python3
"""
Bot Telegram - Accès Fournisseurs Premium
Accès : 200€ | Multi-catégories | Accompagnement client
"""

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes
)

# ─── CONFIGURATION ────────────────────────────────────────────────
BOT_TOKEN = "8650170468:AAHUkMAXFQlMy7jPvVcPez7QJ2XlQ_nA7wo"
ADMIN_ID = 6014112796           # Ton ID Telegram (obtenir via @userinfobot)
PRIX_ACCES = 200               # Prix en euros

# Lien de paiement (PayPal, Stripe, SumUp, etc.)
LIEN_PAIEMENT = "https://revolut.me/lligariusdetail"

# IDs des membres ayant payé (à gérer manuellement ou via base de données)
MEMBRES_PREMIUM = set()  # Ex: {123456, 789012}

# ─── FOURNISSEURS ─────────────────────────────────────────────────
FOURNISSEURS = {
    "👗 Mode & Vêtements": [
        {"nom": "FashionWholesale", "lien": "https://fashionwholesale.com", "desc": "Vêtements femme tendance, min. 50€"},
        {"nom": "AliExpress Mode", "lien": "https://aliexpress.com/category/women-clothing", "desc": "Fournisseur chinois, large catalogue"},
        {"nom": "Faire.com", "lien": "https://faire.com", "desc": "Marques indépendantes européennes"},
    ],
    "👠 Chaussures & Accessoires": [
        {"nom": "Shoes Wholesale", "lien": "https://shoeswholesale.fr", "desc": "Chaussures femme/homme, commande min. 100€"},
        {"nom": "DHgate Shoes", "lien": "https://dhgate.com/wholesale/shoes", "desc": "Prix très compétitifs, livraison monde"},
        {"nom": "Go-Sport Pro", "lien": "https://pro.go-sport.com", "desc": "Sport & lifestyle, compte pro requis"},
    ],
    "💄 Beauté & Cosmétiques": [
        {"nom": "Cosmetique Pro", "lien": "https://cosmetiquepro.fr", "desc": "Cosmétiques pro & revendeurs"},
        {"nom": "Niche Beauty", "lien": "https://nichebeauty.com", "desc": "Marques de niche beauté naturelle"},
        {"nom": "Trendrace Beauty", "lien": "https://trendrace.fr", "desc": "Soins capillaires afro & bouclés"},
    ],
    "🏠 Maison & Cuisine": [
        {"nom": "Maison Wholesale", "lien": "https://maisonwholesale.eu", "desc": "Déco maison, min. commande 150€"},
        {"nom": "CJDropshipping", "lien": "https://cjdropshipping.com", "desc": "Dropshipping maison, entrepôt France"},
        {"nom": "Ankorstore", "lien": "https://ankorstore.com", "desc": "Marketplace B2B européenne"},
    ],
    "📱 Électronique & High-Tech": [
        {"nom": "Banggood Pro", "lien": "https://banggood.com/wholesale", "desc": "Électronique & gadgets, prix pro"},
        {"nom": "1688.com", "lien": "https://1688.com", "desc": "Source directe Chine (agent requis)"},
        {"nom": "Etoren Wholesale", "lien": "https://etoren.com", "desc": "Smartphones & accessoires, garantie EU"},
    ],
    "👶 Bébé & Enfants": [
        {"nom": "BabyWholesale", "lien": "https://babywholesale.fr", "desc": "Vêtements & jouets bébé, certifiés CE"},
        {"nom": "Vertbaudet Pro", "lien": "https://vertbaudet.fr/pro", "desc": "Marque française reconnue"},
        {"nom": "Chicco Pro", "lien": "https://chicco.fr/revendeurs", "desc": "Puériculture haut de gamme"},
    ],
}

# ─── CONSEILS ACCOMPAGNEMENT ──────────────────────────────────────
CONSEILS = {
    "démarrer": """
🚀 *Comment démarrer ton business ?*

1️⃣ *Choisis ta niche* → Commence par 1-2 catégories max
2️⃣ *Contacte le fournisseur* → Demande un compte revendeur
3️⃣ *Négocie les prix* → Mentionne que tu es revendeur
4️⃣ *Crée ta boutique* → Instagram, WhatsApp Business ou Shopify
5️⃣ *Lance ta première pub* → TikTok organique ou Instagram Reels

💡 *Conseil* : Commence avec 3-5 produits seulement !
""",
    "livraison": """
🚚 *Gérer la livraison en Guadeloupe*

✅ *Fournisseurs EU* → Délai 3-7 jours (Colissimo, Chronopost)
⚠️ *Fournisseurs Chine* → Délai 2-4 semaines (prévoir client)
📦 *Astuce dropshipping* → Utilise CJDropshipping (entrepôt France)

💰 *Prix livraison moyen Guadeloupe :*
• Colissimo : 8-15€
• Chronopost : 15-25€
• DHL Express : 20-40€

🎁 *Offre la livraison à partir d'un certain montant !*
""",
    "prix": """
💰 *Comment fixer tes prix ?*

📊 *Formule simple :*
Prix vente = Prix achat × 2.5 à 3

Exemple :
• Tu achètes à 10€ → Tu vends à 25-30€
• Tu achètes à 20€ → Tu vends à 50-60€

✅ *Inclure dans ton prix :*
• Frais de livraison fournisseur
• Frais livraison client
• Marge bénéficiaire (min. 30%)
• Frais publicité éventuels
""",
    "marketing": """
📱 *Marketing pour la Guadeloupe*

🔥 *Les canaux qui marchent :*
1. *WhatsApp Business* → Groupes locaux, stories
2. *Instagram* → Reels, stories, hashtags Gwada
3. *TikTok* → Contenu viral, tendances
4. *Facebook* → Groupes Guadeloupe, marketplace

💡 *Hashtags Guadeloupe :*
#guadeloupe #gwada #guadeloupienne #antilles #971

📸 *Contenu qui convertit :*
• Vidéos déballage produits
• Témoignages clients
• Avant/Après
• Prix choc limités
""",
}

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ─── FONCTIONS UTILITAIRES ────────────────────────────────────────

def est_premium(user_id: int) -> bool:
    return user_id in MEMBRES_PREMIUM or user_id == ADMIN_ID

def menu_principal():
    clavier = [
        [InlineKeyboardButton("📦 Accéder aux Fournisseurs", callback_data="fournisseurs")],
        [InlineKeyboardButton("🎓 Conseils Business", callback_data="conseils")],
        [InlineKeyboardButton("💬 Contacter le Support", callback_data="support")],
        [InlineKeyboardButton("ℹ️ À propos", callback_data="apropos")],
    ]
    return InlineKeyboardMarkup(clavier)

def menu_fournisseurs():
    clavier = []
    for categorie in FOURNISSEURS.keys():
        clavier.append([InlineKeyboardButton(categorie, callback_data=f"cat_{categorie}")])
    clavier.append([InlineKeyboardButton("🔙 Retour", callback_data="menu")])
    return InlineKeyboardMarkup(clavier)

def menu_conseils():
    clavier = [
        [InlineKeyboardButton("🚀 Comment démarrer", callback_data="conseil_démarrer")],
        [InlineKeyboardButton("🚚 Gérer la livraison", callback_data="conseil_livraison")],
        [InlineKeyboardButton("💰 Fixer ses prix", callback_data="conseil_prix")],
        [InlineKeyboardButton("📱 Marketing Guadeloupe", callback_data="conseil_marketing")],
        [InlineKeyboardButton("🔙 Retour", callback_data="menu")],
    ]
    return InlineKeyboardMarkup(clavier)

# ─── HANDLERS ─────────────────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id

    if est_premium(user_id):
        texte = (
            f"👋 Bon retour *{user.first_name}* !\n\n"
            f"✅ Ton accès *Premium* est actif.\n"
            f"Que veux-tu faire aujourd'hui ?"
        )
        await update.message.reply_text(texte, parse_mode="Markdown", reply_markup=menu_principal())
    else:
        texte = (
            f"👋 Bienvenue *{user.first_name}* !\n\n"
            f"🌴 *Bot Fournisseurs Guadeloupe*\n\n"
            f"Accède à des dizaines de fournisseurs sélectionnés "
            f"pour lancer ou développer ton business depuis la Guadeloupe.\n\n"
            f"💼 *Ce que tu obtiens :*\n"
            f"✅ Accès à + de 18 fournisseurs triés\n"
            f"✅ 6 catégories de produits\n"
            f"✅ Conseils business personnalisés\n"
            f"✅ Support WhatsApp inclus\n"
            f"✅ Mises à jour gratuites à vie\n\n"
            f"💰 *Prix : {PRIX_ACCES}€ — Accès à vie*\n\n"
            f"👇 Clique pour obtenir ton accès :"
        )
        clavier = InlineKeyboardMarkup([
            [InlineKeyboardButton(f"💳 Payer {PRIX_ACCES}€ et accéder", url=LIEN_PAIEMENT)],
            [InlineKeyboardButton("✅ J'ai payé — Valider mon accès", callback_data="valider_paiement")],
            [InlineKeyboardButton("❓ Questions / Contact", callback_data="support")],
        ])
        await update.message.reply_text(texte, parse_mode="Markdown", reply_markup=clavier)


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    data = query.data

    # ── Menu principal
    if data == "menu":
        await query.edit_message_text(
            "🏠 *Menu Principal*\nQue veux-tu faire ?",
            parse_mode="Markdown",
            reply_markup=menu_principal()
        )

    # ── Valider paiement (demande vérification admin)
    elif data == "valider_paiement":
        texte = (
            "✅ *Demande de validation envoyée !*\n\n"
            "Ton paiement va être vérifié sous 24h.\n"
            "Tu recevras un message dès que ton accès est activé.\n\n"
            "📸 *Pour accélérer :* envoie une capture de ton paiement ici."
        )
        await query.edit_message_text(texte, parse_mode="Markdown")

        # Notifie l'admin
        await context.bot.send_message(
            ADMIN_ID,
            f"🔔 *Nouvelle demande d'accès !*\n"
            f"👤 Utilisateur : {query.from_user.first_name}\n"
            f"🆔 ID : `{user_id}`\n\n"
            f"Pour valider : `/valider {user_id}`\n"
            f"Pour refuser : `/refuser {user_id}`",
            parse_mode="Markdown"
        )

    # ── Fournisseurs (vérifie accès)
    elif data == "fournisseurs":
        if not est_premium(user_id):
            clavier = InlineKeyboardMarkup([
                [InlineKeyboardButton(f"💳 Payer {PRIX_ACCES}€", url=LIEN_PAIEMENT)],
                [InlineKeyboardButton("🔙 Retour", callback_data="menu")],
            ])
            await query.edit_message_text(
                "🔒 *Accès Premium requis*\n\nCette section est réservée aux membres.\nObtiens ton accès pour {PRIX_ACCES}€.",
                parse_mode="Markdown", reply_markup=clavier
            )
            return
        await query.edit_message_text(
            "📦 *Catalogue Fournisseurs*\nChoisis une catégorie :",
            parse_mode="Markdown",
            reply_markup=menu_fournisseurs()
        )

    # ── Catégorie fournisseur
    elif data.startswith("cat_"):
        if not est_premium(user_id):
            await query.edit_message_text("🔒 Accès réservé aux membres Premium.")
            return
        categorie = data[4:]
        fournisseurs = FOURNISSEURS.get(categorie, [])
        texte = f"*{categorie}*\n\n"
        clavier = []
        for f in fournisseurs:
            texte += f"🏪 *{f['nom']}*\n📝 {f['desc']}\n\n"
            clavier.append([InlineKeyboardButton(f"🔗 {f['nom']}", url=f['lien'])])
        clavier.append([InlineKeyboardButton("🔙 Retour catégories", callback_data="fournisseurs")])
        await query.edit_message_text(texte, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(clavier))

    # ── Conseils
    elif data == "conseils":
        if not est_premium(user_id):
            clavier = InlineKeyboardMarkup([
                [InlineKeyboardButton(f"💳 Payer {PRIX_ACCES}€", url=LIEN_PAIEMENT)],
                [InlineKeyboardButton("🔙 Retour", callback_data="menu")],
            ])
            await query.edit_message_text(
                "🔒 *Accès Premium requis*",
                parse_mode="Markdown", reply_markup=clavier
            )
            return
        await query.edit_message_text(
            "🎓 *Conseils Business*\nChoisis un sujet :",
            parse_mode="Markdown",
            reply_markup=menu_conseils()
        )

    # ── Conseil spécifique
    elif data.startswith("conseil_"):
        sujet = data[8:]
        conseil = CONSEILS.get(sujet, "Conseil non trouvé.")
        clavier = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Retour conseils", callback_data="conseils")]])
        await query.edit_message_text(conseil, parse_mode="Markdown", reply_markup=clavier)

    # ── Support
    elif data == "support":
        texte = (
            "💬 *Support Client*\n\n"
            "Pour toute question, contacte-nous directement :\n\n"
            "📱 WhatsApp : +590 XXX XXX XXX\n"
            "📧 Email : contact@tonbusiness.com\n"
            "⏰ Disponible : Lun-Sam, 8h-20h\n\n"
            "Nous répondons sous 2h en moyenne ! 🚀"
        )
        clavier = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Retour", callback_data="menu")]])
        await query.edit_message_text(texte, parse_mode="Markdown", reply_markup=clavier)

    # ── À propos
    elif data == "apropos":
        texte = (
            "ℹ️ *À propos*\n\n"
            "🌴 *Bot Fournisseurs Guadeloupe*\n\n"
            "Ce bot te donne accès à une sélection de fournisseurs "
            "fiables pour lancer ton business depuis la Guadeloupe.\n\n"
            f"💼 *Accès unique* : {PRIX_ACCES}€ à vie\n"
            "🔄 *Mises à jour* : Gratuites et régulières\n"
            "🛡️ *Garantie* : Satisfait ou remboursé 7 jours\n"
        )
        clavier = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Retour", callback_data="menu")]])
        await query.edit_message_text(texte, parse_mode="Markdown", reply_markup=clavier)


# ─── COMMANDES ADMIN ──────────────────────────────────────────────

async def valider_membre(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    try:
        membre_id = int(context.args[0])
        MEMBRES_PREMIUM.add(membre_id)
        await update.message.reply_text(f"✅ Accès activé pour l'utilisateur `{membre_id}`", parse_mode="Markdown")
        await context.bot.send_message(
            membre_id,
            "🎉 *Ton accès Premium est activé !*\n\nTape /start pour accéder au catalogue de fournisseurs.",
            parse_mode="Markdown"
        )
    except (IndexError, ValueError):
        await update.message.reply_text("Usage: /valider <user_id>")


async def refuser_membre(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    try:
        membre_id = int(context.args[0])
        await update.message.reply_text(f"❌ Accès refusé pour `{membre_id}`", parse_mode="Markdown")
        await context.bot.send_message(
            membre_id,
            "❌ *Paiement non confirmé.*\n\nSi tu penses qu'il s'agit d'une erreur, contacte le support.",
            parse_mode="Markdown"
        )
    except (IndexError, ValueError):
        await update.message.reply_text("Usage: /refuser <user_id>")


async def liste_membres(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    if MEMBRES_PREMIUM:
        texte = f"👥 *Membres Premium ({len(MEMBRES_PREMIUM)}) :*\n"
        for mid in MEMBRES_PREMIUM:
            texte += f"• `{mid}`\n"
    else:
        texte = "Aucun membre premium pour l'instant."
    await update.message.reply_text(texte, parse_mode="Markdown")


async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Gère les messages texte libres"""
    user_id = update.effective_user.id

    # Si c'est l'admin qui envoie un message de paiement (capture d'écran)
    if update.message.photo and user_id != ADMIN_ID:
        await context.bot.send_message(
            ADMIN_ID,
            f"📸 *Capture de paiement reçue !*\n👤 ID : `{user_id}`\n👤 Nom : {update.effective_user.first_name}",
            parse_mode="Markdown"
        )
        await update.message.reply_text(
            "📸 Capture reçue ! Ton accès sera vérifié et activé sous 24h. Merci 🙏"
        )
        return

    await update.message.reply_text(
        "Tape /start pour accéder au menu principal 👇",
        reply_markup=menu_principal()
    )


# ─── LANCEMENT ────────────────────────────────────────────────────

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    # Commandes
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("valider", valider_membre))
    app.add_handler(CommandHandler("refuser", refuser_membre))
    app.add_handler(CommandHandler("membres", liste_membres))

    # Boutons
    app.add_handler(CallbackQueryHandler(button_handler))

    # Messages
    app.add_handler(MessageHandler(filters.ALL, message_handler))

    print("🤖 Bot démarré ! En attente de messages...")
    app.run_polling()


if __name__ == "__main__":
    main()
