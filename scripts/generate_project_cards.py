"""Build original winter project cards from the reviewed bilingual project data."""

from html import escape
import json
from pathlib import Path
import textwrap

ROOT = Path(__file__).resolve().parents[1]

PROJECT_COPY = {
    "taxi_system": {
        "en": ("MOBILITY / BACKEND", "Fare quotes, dispatch and live ride updates.", "Passenger and driver booking workflows.", "Implemented pricing, dispatch, ride transitions and a Flutter client."),
        "uz": ("MOBIL / BACKEND", "Narx, haydovchi taqsimoti va jonli safar.", "Yo‘lovchi va haydovchi buyurtma jarayoni.", "Tarif, dispatch, safar holatlari va Flutter mijozini yaratdim."),
    },
    "restoran_pos": {
        "en": ("BUSINESS SOFTWARE", "Tables, orders, receipts and staff roles.", "Keep restaurant order handling in one place.", "Built waiter/admin interfaces, menu management and receipt workflows."),
        "uz": ("BIZNES DASTURI", "Stollar, buyurtmalar, cheklar va rollar.", "Restoran buyurtmalarini bir joyda boshqarish.", "Ofitsiant/admin panellari, menyu va chek jarayonlarini yaratdim."),
    },
    "karvonboshi": {
        "en": ("LOGISTICS / BACKEND", "Freight listings and company deal workflows.", "Organize freight, vehicle and company workflows.", "Implemented listing APIs, membership rules, deal transitions and audit records."),
        "uz": ("LOGISTIKA / BACKEND", "Yuk e’lonlari va kompaniya bitimlari.", "Yuk, transport va kompaniya ishlarini tartiblash.", "E’lon API’lari, a’zolik qoidalari, bitim holatlari va audit yozuvlarini yaratdim."),
    },
    "heritage_voise": {
        "en": ("MOBILE / CULTURE", "Khiva monuments, device TTS and local tours.", "Make cultural information easier to explore.", "Built a multilingual Flutter catalogue with TTS, QR navigation and local history."),
        "uz": ("MOBIL / MADANIYAT", "Xiva obidalari, TTS gid va ekskursiyalar.", "Madaniy meros ma’lumotlarini qulay ko‘rsatish.", "Ko‘p tilli Flutter katalogi, TTS, QR va lokal tarixni yaratdim."),
    },
    "portifolio": {
        "en": ("FRONTEND / PORTFOLIO", "A multilingual home for practical projects.", "Present projects and provide clear contact paths.", "Built responsive React pages, project filters and multilingual content."),
        "uz": ("FRONTEND / PORTFOLIO", "Amaliy loyihalar uchun ko‘p tilli sayt.", "Loyihalar va bog‘lanish yo‘llarini tanishtirish.", "Moslashuvchan React sahifalari, loyiha filtrlari va ko‘p tilli kontentni yaratdim."),
    },
    "wine-classifier-fastapi": {
        "en": ("FASTAPI / ML EXPERIMENT", "A typed API around a Random Forest model.", "Explore the model-training-to-inference workflow.", "Trained a wine classifier and exposed its 13-feature input through FastAPI."),
        "uz": ("FASTAPI / ML TAJRIBASI", "Random Forest modeli uchun sonli API.", "Model o‘qitishdan API bashoratigacha o‘rganish.", "Wine klassifikatorini o‘qitib, 13 belgili FastAPI endpointini yaratdim."),
    },
    "booking_system": {
        "en": ("FRONTEND / BROWSER DEMO", "Venue discovery and browser-local bookings.", "Explore a simple venue discovery interface.", "Built venue search, filters, sample menus and local demo reservation forms."),
        "uz": ("FRONTEND / BRAUZER DEMO", "Maskan qidiruvi va brauzerdagi bronlar.", "Maskan topish interfeysini sinab ko‘rish.", "Qidiruv, filtrlar, namuna menyular va lokal demo bron formasini yaratdim."),
    },
    "LMS_system": {
        "en": ("EDUCATION / BACKEND", "Students, attendance and monthly billing.", "Organize learning-center administrative records.", "Implemented role-based APIs, attendance rewards and idempotent billing logic."),
        "uz": ("TA’LIM / BACKEND", "O‘quvchilar, davomat va oylik billing.", "O‘quv markazi boshqaruv yozuvlarini tartiblash.", "Rolli API’lar, davomat mukofoti va takroriy yechimdan himoyalangan billingni yaratdim."),
    },
}


def label(x, y, value, size=12, color="#b8d5e9", weight=400):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}">{escape(value)}</text>'


def render_card(project, language):
    data = project[language]
    category, subtitle, _, _ = PROJECT_COPY[project["id"]][language]
    status = data["status"]
    titles = {
        ("wine-classifier-fastapi", "en"): "Wine Classification API",
        ("wine-classifier-fastapi", "uz"): "Wine Classification API",
        ("booking_system", "en"): "Xiva Booking / Xiva Bron",
        ("booking_system", "uz"): "Xiva Booking / Xiva Bron",
    }
    title = titles.get((project["id"], language), data["name"])
    short_status = {
        "Completed — static site": "Completed · static site",
        "Yakunlangan — statik sayt": "Yakunlangan · statik sayt",
    }.get(status, status)
    body = label(22, 31, category, 9, "#8bbbd5", 600)
    body += '<path d="M22 48H418" stroke="#26455d"/>'
    title_lines = textwrap.wrap(title, width=28)
    for index, line in enumerate(title_lines):
        body += label(22, 84 + index * 26, line, 23, "#f0f8ff", 600)
    description_y = 111 + (len(title_lines) - 1) * 26
    for index, line in enumerate(textwrap.wrap(subtitle, width=48)):
        body += label(22, description_y + index * 18, line, 12)
    body += label(22, 169, short_status, 10, "#a3def4", 600)
    stack = data["stack"].replace("Django REST Framework", "Django REST").split(", ")[:3]
    body += label(22, 199, " / ".join(stack), 10, "#9db9cf")
    body += '<path d="M395 185H412M405 178L412 185L405 192" fill="none" stroke="#9ddcf2" stroke-width="1.6"/>'
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="440" height="220" viewBox="0 0 440 220" role="img" aria-labelledby="title desc">'
        f'<title id="title">{escape(title)}</title><desc id="desc">{escape(subtitle + " " + status)}</desc>'
        '<defs><linearGradient id="surface" x2="1" y2="1"><stop stop-color="#142f47"/><stop offset="1" stop-color="#0b182b"/></linearGradient></defs>'
        '<rect x=".5" y=".5" width="439" height="219" rx="13" fill="url(#surface)" stroke="#31536d"/>'
        '<circle cx="408" cy="28" r="2" fill="#c6efff"/><circle cx="396" cy="18" r="1" fill="#8bbbd5"/>'
        '<g font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">' + body + '</g></svg>\n'
    )


def project_grid(projects, language):
    # Inline images wrap naturally: two columns on desktop, one on a phone.
    links = []
    for project in projects:
        data = project[language]
        image = f"assets/projects/{project['id']}-{language}.svg"
        alt = data["name"] + " — " + data["status"]
        links.append(f'<a href="{data["url"]}"><img width="400" src="{image}" alt="{escape(alt, quote=True)}"></a>')
    return '<p align="left">\n' + "\n".join(links) + "\n</p>"


def notes(projects, language):
    summary = "Project notes: purpose, my work and current scope" if language == "en" else "Loyiha izohlari: maqsad, qilgan ishim va joriy imkoniyatlar"
    labels = ("Purpose", "My work", "Current scope", "Technology", "Status", "Repository", "Live demo") if language == "en" else ("Maqsad", "Qilgan ishim", "Joriy imkoniyatlar", "Texnologiyalar", "Holati", "Repozitoriy", "Jonli demo")
    blocks = []
    for project in projects:
        data = project[language]
        _, _, purpose, contribution = PROJECT_COPY[project["id"]][language]
        links = f'[{labels[5]}]({data["url"]})'
        if data["demo"]:
            links += f' · [{labels[6]}]({data["demo"]})'
        blocks.append(
            f'### {data["name"]}\n\n'
            f'**{labels[0]}:** {purpose}\n\n'
            f'**{labels[1]}:** {contribution}\n\n'
            f'**{labels[2]}:** {data["scope"]}\n\n'
            f'**{labels[3]}:** {data["stack"]}. **{labels[4]}:** {data["status"]}.\n\n{links}'
        )
    return f'<details>\n<summary><strong>{summary}</strong></summary>\n\n' + "\n\n".join(blocks) + '\n\n</details>'


def main():
    projects = json.loads((ROOT / "data/projects.json").read_text(encoding="utf-8"))
    target = ROOT / "assets/projects"
    target.mkdir(exist_ok=True)
    for project in projects:
        for language in ("en", "uz"):
            (target / f"{project['id']}-{language}.svg").write_text(render_card(project, language), encoding="utf-8")
    print(f"Generated {len(projects) * 2} winter project cards; no screenshots or external images used.")


if __name__ == "__main__":
    main()
