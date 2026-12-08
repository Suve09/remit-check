"""Remit Check: Check One Transfer (English and Spanish)."""
import os
import sys
from datetime import date

# Let the app find the remitcheck folder when run from anywhere.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st

from remitcheck.cost import true_cost, annual_cost
from remitcheck.rates import get_mid_rate

CURRENCY = {"Mexico": "MXN", "India": "INR", "Philippines": "PHP"}
COUNTRY_ES = {"Mexico": "México", "India": "India", "Philippines": "Filipinas"}

# All on-screen text lives here, in both languages. Nothing is typed into the page code.
TEXT = {
    "en": {
        "title": "Remit Check",
        "intro": "Type in what your receipt says. We show what the transfer really cost.",
        "privacy": "We do not store anything you type here.",
        "country": "Which country did you send money to?",
        "date": "Date of the transfer",
        "amount": "Amount you sent, in US dollars",
        "fee": "Fee you were charged, in US dollars",
        "rate": "Exchange rate on your receipt (local currency per dollar)",
        "funding": "How did you pay?",
        "tax_line": "Did your receipt show the 1 percent federal tax as its own line?",
        "tax_amount": "Tax shown on the receipt, in US dollars",
        "freq": "How often do you send money?",
        "button": "Check this transfer",
        "funding_opts": {"cash": "Cash", "money_order": "Money order", "debit_card": "Debit card",
                         "credit_card": "Credit card", "bank_account": "Bank account"},
        "tax_opts": {"yes": "Yes", "no": "No", "unsure": "Not sure"},
        "freq_opts": {"weekly": "Every week", "twice_monthly": "Twice a month",
                      "monthly": "Every month", "few_per_year": "A few times a year"},
        "result": "This transfer cost you **\\${total:,.2f}**, or **{pct:.1f} percent** of the amount sent.",
        "breakdown": "Fee: \\${fee:,.2f}  |  Lost in the exchange rate: \\${spread:,.2f}  |  Tax: \\${tax:,.2f} ({label})",
        "label_estimated": "estimated", "label_reported": "from your receipt", "label_none": "none",
        "lost": "Compared with the mid-market rate, your family received about **{lost:,.0f} {cur}** less.",
        "annual": "At this pace, about **\\${annual:,.2f}** a year.",
        "mid_used": "Mid-market rate used: {mid} {cur} per dollar (ECB reference rate for {day}).",
        "tax_note": "Information, not advice: paying from a bank account or debit card avoids this tax.",
        "error": "We could not check this transfer: {msg}",
        "rate_error": "We could not get the exchange rate for that date. Please try again later.",
    },
    "es": {
        "title": "Remit Check",
        "intro": "Escriba lo que dice su recibo. Le mostramos lo que realmente costó el envío.",
        "privacy": "No guardamos nada de lo que escribe aquí.",
        "country": "¿A qué país envió dinero?",
        "date": "Fecha del envío",
        "amount": "Cantidad enviada, en dólares",
        "fee": "Comisión cobrada, en dólares",
        "rate": "Tipo de cambio que aparece en su recibo (moneda local por dólar)",
        "funding": "¿Cómo pagó?",
        "tax_line": "¿Aparece en su recibo el impuesto federal del 1 por ciento como una línea aparte?",
        "tax_amount": "Impuesto que aparece en el recibo, en dólares",
        "freq": "¿Con qué frecuencia envía dinero?",
        "button": "Revisar este envío",
        "funding_opts": {"cash": "Efectivo", "money_order": "Giro postal (money order)",
                         "debit_card": "Tarjeta de débito", "credit_card": "Tarjeta de crédito",
                         "bank_account": "Cuenta bancaria"},
        "tax_opts": {"yes": "Sí", "no": "No", "unsure": "No estoy seguro(a)"},
        "freq_opts": {"weekly": "Cada semana", "twice_monthly": "Dos veces al mes",
                      "monthly": "Cada mes", "few_per_year": "Algunas veces al año"},
        "result": "Este envío le costó **\\${total:,.2f}**, o **{pct:.1f} por ciento** de lo enviado.",
        "breakdown": "Comisión: \\${fee:,.2f}  |  Perdido en el tipo de cambio: \\${spread:,.2f}  |  Impuesto: \\${tax:,.2f} ({label})",
        "label_estimated": "estimado", "label_reported": "según su recibo", "label_none": "ninguno",
        "lost": "Comparado con el tipo de cambio de mercado, su familia recibió unos **{lost:,.0f} {cur}** menos.",
        "annual": "A este ritmo, unos **\\${annual:,.2f}** al año.",
        "mid_used": "Tipo de cambio de mercado usado: {mid} {cur} por dólar (tasa de referencia del BCE para {day}).",
        "tax_note": "Información, no consejo: pagar desde una cuenta bancaria o con tarjeta de débito evita este impuesto.",
        "error": "No pudimos revisar este envío: {msg}",
        "rate_error": "No pudimos obtener el tipo de cambio de esa fecha. Inténtelo más tarde.",
    },
}


METHODOLOGY_URL = "https://github.com/Suve09/remit-check/blob/main/docs/methodology.md"
DASHBOARD_URL = "https://public.tableau.com/app/profile/suvekshya.neupane/viz/Book1_17640007747120/RemitCheckCommunityCorridorPriceIndex"
REPO_URL = "https://github.com/Suve09/remit-check"

# Text for the About and Methodology page. No dollar signs here (Streamlit would read them as math).
ABOUT = {
    "en": {
        "page_check": "Check one transfer",
        "page_about": "About and methodology",
        "page_label": "Page",
        "title": "About Remit Check",
        "what_h": "What Remit Check does",
        "what": "Remit Check is a free tool from the Chicago Education Advocacy Cooperative (ChiEAC). You type in what your receipt already shows, and it reports what the transfer really cost.",
        "how_h": "How the cost is calculated",
        "how": (
            "- **Fee:** the fee on your receipt.\n"
            "- **Exchange-rate gap:** the difference between the rate you were given and the mid-market rate on the day of the transfer.\n"
            "- **Tax:** since January 1, 2026, a 1 percent federal tax applies to transfers paid with cash, a money order, or a cashier's check. Payments from a bank account, debit card, or credit card do not carry it. If your receipt does not show the tax, we estimate it and say so.\n"
            "- **Total cost** = fee + exchange-rate gap + tax, shown in dollars and as a percent of the amount sent."
        ),
        "rates_h": "Where the exchange rates come from",
        "rates": "Mid-market rates are the European Central Bank daily reference rates, from the Frankfurter service. On weekends and holidays we use the most recent business day. These are reference rates, not live quotes.",
        "privacy_h": "Privacy",
        "privacy": "This page does not store anything you type. Nothing is saved, and no account is needed. The neighborhood index is built only from anonymous survey answers, and any neighborhood with fewer than 5 entries is hidden.",
        "limits_h": "What this tool is not",
        "limits": "Remit Check gives information, not financial advice, and it does not recommend or rank providers. The neighborhood index is preliminary and currently uses a labeled synthetic demonstration dataset until enough real entries are collected.",
        "links_h": "Learn more",
        "link_method": "Read the full methodology",
        "link_dash": "See the dashboard (synthetic demonstration data)",
        "link_repo": "See the open-source code",
    },
    "es": {
        "page_check": "Revisar un envío",
        "page_about": "Acerca de y metodología",
        "page_label": "Página",
        "title": "Acerca de Remit Check",
        "what_h": "Qué hace Remit Check",
        "what": "Remit Check es una herramienta gratuita de la Chicago Education Advocacy Cooperative (ChiEAC). Usted escribe lo que ya muestra su recibo y la herramienta le dice cuánto costó realmente el envío.",
        "how_h": "Cómo se calcula el costo",
        "how": (
            "- **Comisión:** la comisión que aparece en su recibo.\n"
            "- **Diferencia en el tipo de cambio:** la diferencia entre el tipo de cambio que le dieron y el tipo de cambio de mercado del día del envío.\n"
            "- **Impuesto:** desde el 1 de enero de 2026, se aplica un impuesto federal del 1 por ciento a los envíos pagados en efectivo, con giro postal o con cheque de caja. Los pagos desde una cuenta bancaria, tarjeta de débito o tarjeta de crédito no lo tienen. Si su recibo no muestra el impuesto, lo estimamos y lo indicamos.\n"
            "- **Costo total** = comisión + diferencia en el tipo de cambio + impuesto, en dólares y como porcentaje de lo enviado."
        ),
        "rates_h": "De dónde vienen los tipos de cambio",
        "rates": "Los tipos de cambio de mercado son las tasas de referencia diarias del Banco Central Europeo, del servicio Frankfurter. En fines de semana y días festivos usamos el último día hábil. Son tasas de referencia, no cotizaciones en vivo.",
        "privacy_h": "Privacidad",
        "privacy": "Esta página no guarda nada de lo que usted escribe. No se guarda nada y no necesita una cuenta. El índice por vecindario se construye solo con respuestas anónimas de la encuesta, y se oculta cualquier vecindario con menos de 5 respuestas.",
        "limits_h": "Lo que esta herramienta no es",
        "limits": "Remit Check ofrece información, no asesoría financiera, y no recomienda ni clasifica proveedores. El índice por vecindario es preliminar y por ahora usa un conjunto de datos sintéticos de demostración, claramente identificado, hasta reunir suficientes respuestas reales.",
        "links_h": "Más información",
        "link_method": "Leer la metodología completa",
        "link_dash": "Ver el panel (datos sintéticos de demostración)",
        "link_repo": "Ver el código abierto",
    },
}


@st.cache_data(show_spinner=False)
def mid_rate(currency, day):
    """Look up the public mid-market rate. save=False: the app never writes a file."""
    return get_mid_rate(currency, day, save=False)


lang_name = st.sidebar.radio("Language / Idioma", ["English", "Español"])
t = TEXT["en" if lang_name == "English" else "es"]
is_es = lang_name == "Español"

a = ABOUT["es" if is_es else "en"]
page = st.sidebar.radio(a["page_label"], ["check", "about"], key="page",
                        format_func=lambda k: a["page_check"] if k == "check" else a["page_about"])

if page == "about":
    st.title(a["title"])
    for key in ("what", "how", "rates", "privacy", "limits"):
        st.subheader(a[key + "_h"])
        st.markdown(a[key])
    st.subheader(a["links_h"])
    st.markdown(f"- [{a['link_method']}]({METHODOLOGY_URL})\n- [{a['link_dash']}]({DASHBOARD_URL})\n- [{a['link_repo']}]({REPO_URL})")
    st.stop()

st.title(t["title"])
st.write(t["intro"])
st.caption(t["privacy"])

country = st.selectbox(t["country"], list(CURRENCY), format_func=lambda c: COUNTRY_ES[c] if is_es else c)
day = st.date_input(t["date"], value=date.today(), max_value=date.today())
amount = st.number_input(t["amount"], min_value=1.0, value=300.0, step=10.0)
fee = st.number_input(t["fee"], min_value=0.0, value=4.99, step=0.5)
offered = st.number_input(t["rate"], min_value=0.0001, value=17.20, format="%.4f")
funding = st.selectbox(t["funding"], list(t["funding_opts"]), format_func=lambda k: t["funding_opts"][k])
tax_line = st.selectbox(t["tax_line"], list(t["tax_opts"]), index=1, format_func=lambda k: t["tax_opts"][k])
tax_usd = None
if tax_line == "yes":
    tax_usd = st.number_input(t["tax_amount"], min_value=0.0, value=0.0, step=0.5)
freq = st.selectbox(t["freq"], list(t["freq_opts"]), index=1, format_func=lambda k: t["freq_opts"][k])

if st.button(t["button"]):
    cur = CURRENCY[country]
    try:
        mid = mid_rate(cur, day.isoformat())
    except Exception:
        st.error(t["rate_error"])
    else:
        try:
            r = true_cost(amount, fee, offered, mid, funding, tax_line, tax_usd)
        except ValueError as e:
            st.error(t["error"].format(msg=e))
        else:
            st.success(t["result"].format(total=r["total_cost_usd"], pct=r["total_cost_pct"] * 100))
            st.write(t["breakdown"].format(fee=fee, spread=r["spread_usd"], tax=r["excise_tax_usd"],
                                           label=t["label_" + r["tax_label"]]))
            st.write(t["lost"].format(lost=r["lost_local"], cur=cur))
            st.write(t["annual"].format(annual=annual_cost(r["total_cost_usd"], freq)))
            if r["tax_label"] == "estimated":
                st.info(t["tax_note"])
            st.caption(t["mid_used"].format(mid=mid, cur=cur, day=day.isoformat()))

