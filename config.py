"""Site-wide settings. Rebrand, domain change or licence number = edit here only."""

BRAND = "AURUM"                              # short brand, used in copy via {B}
BRAND_FULL = "AURUM Consulting Solutions"    # legal / footer name
BRAND_TITLE = "AURUM Consulting"             # used in <title> tags

SITE_URL = "https://aurum-consulting.solutions"  # no trailing slash

FOUNDER = "Carl Chan"
PHONE_DISPLAY = "+852 9168 8252"
PHONE_E164 = "+85291688252"
WHATSAPP = "85291688252"
EMAIL = "carl.chan@aurum-consulting.solutions"
LINKEDIN = "https://www.linkedin.com/in/carlchan91688252/"

# Insurance Authority licence. Leave empty to hide the line; never publish a placeholder.
IA_LICENCE_NO = ""
IA_BROKER_COMPANY = ""   # licensed broker company Carl is appointed by, if applicable

# Web3Forms access key (free, tied to Carl's inbox). Empty = forms fall back to WhatsApp.
FORM_ACCESS_KEY = ""

YEAR = 2026

# IndexNow (Bing, Yandex, …): key file is published at /<key>.txt and pinged on deploy.
INDEXNOW_KEY = "2e9650f88d5be3833b346b5168b5ada2"

# Old Squarespace URLs → new pages, so existing links and search results keep working.
REDIRECTS = {
    "home-1": "/",
    "home-1-1": "/zh/",
    "founder-1": "/founder/",
    "contact-1": "/contact/",
    "aurum-insight": "/insights/",
    "aurum-insight/the-power-of-compounding-for-couples-in-their-30s": "/insights/",
    "aurum-insight/wealth-is-built-on-structure-not-luck": "/insights/",
    "aurum-insight/how-much-life-insurance-do-you-actually-need": "/insights/",
}
