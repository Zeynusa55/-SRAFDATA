"""İsraf Radarı · mor radar + Gemini / OpenRouter tarif üretimi.

Mevcut engine.py, gemini_tarif.py ve openrouter_tarif.py ile çalışır.
Kurulum: streamlit run app.py
"""

import hashlib
import html
import math
import os
from datetime import date, timedelta

import streamlit as st

from engine import analyze, calculate_cost, parse_products, known_name
from fis_ocr import fisten_urunleri_oku, listeye_cevir
from gemini_tarif import yeni_tarif_uret
from openrouter_tarif import openrouter_tarif_uret
from rag_retrieval import ilgili_kaynaklar


# Anahtarlar yalnızca sunucu tarafında okunur. GitHub'a eklemeyin.
try:
    for _key in ("GEMINI_API_KEY", "GEMINI_MODEL", "OPENROUTER_API_KEY", "OPENROUTER_MODEL"):
        if _key in st.secrets:
            os.environ[_key] = str(st.secrets[_key])
except (FileNotFoundError, RuntimeError):
    pass

st.set_page_config(page_title="İsraf Radarı", page_icon="🥬", layout="centered")

THEME = """
<style>
:root { color-scheme: dark; }
html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
  background: #100920 !important;
}
[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stAppViewContainer"] > .main { background: #100920; }
[data-testid="stMainBlockContainer"], .block-container {
  max-width: 610px !important;
  padding: 28px 23px 70px !important;
  background: #1a1035 !important;
  border: 5px solid #4c348d;
  border-radius: 32px;
  margin-top: 20px;
  margin-bottom: 20px;
}
@media (max-width: 640px) {
  [data-testid="stMainBlockContainer"], .block-container {
    padding: 16px 13px 40px !important;
    border: 3px solid #4c348d;
    border-radius: 22px;
    margin-top: 8px;
  }
}
h1, h2, h3, p, label, small, span { color: #f8f2ff; }
.hero-title {
  font-family: 'Arial Black', 'Trebuchet MS', sans-serif;
  color: #fff7ff; font-size: clamp(2rem, 7.5vw, 3.2rem);
  font-weight: 900; line-height: 1.05; letter-spacing: -.08rem;
  margin: 0 0 5px; text-shadow: 2px 2px #6e4fa6;
}
.hero-sub { color: #bfb0de; font-size: .95rem; line-height: 1.5; margin: 0 0 15px; }
.section-title { font-size: 1.65rem; color: #fff7ff; font-weight: 900; margin-top: 12px; }
.orange { color: #ff8324; font-weight: 900; font-size: 1.1rem; }
[data-testid="stRadio"] [role="radiogroup"] { display: flex; gap: 6px; width: 100%; }
[data-testid="stRadio"] [role="radiogroup"] label {
  background: #1b1038; border: 2px solid #4b3384; padding: 9px 12px;
  border-radius: 13px; justify-content: center; flex: 1; min-width: 0;
}
[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) {
  background: #ff811d !important; border-color: #ff811d !important;
}
[data-testid="stRadio"] [role="radiogroup"] label p { font-weight: 700; }
[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) p { color: #200c2d !important; }
[data-testid="stRadio"] [role="radiogroup"] label > div:first-child { display: none; }
[data-testid="stSlider"] [data-baseweb="slider"] { padding: 10px 0; }
[data-testid="stSlider"] [role="slider"] { background-color: #ff811d !important; }
[data-testid="stVerticalBlockBorderWrapper"]:has(.product-mini) {
  border-color: #37215f !important; background: #291747;
  border-radius: 15px;
}
.stButton > button { border-radius: 16px !important; font-weight: 750; }
.stButton > button[kind="primary"] { background: #ff811d !important; color: #1b0d25 !important; border: 0 !important; }
.stButton > button[kind="secondary"] { border-color: #6f559d !important; }
[data-testid="stTextArea"] textarea, [data-testid="stSelectbox"] > div > div {
  background: #23163f !important; color: #fff5ff !important;
  border-radius: 12px !important;
}
.radar-space { display: flex; justify-content: center; margin: 9px auto 13px; }
.radar-dial {
  width: min(100%, 450px); aspect-ratio: 1 / 1;
  position: relative; border-radius: 50%; overflow: hidden;
  background:
     radial-gradient(circle at 50% 50%, rgba(255,85,102,.22) 0%, transparent 28%),
     radial-gradient(circle at 48% 47%, #322055 0%, #281847 72%, #22153f 100%);
}
.radar-dial:before, .radar-dial:after {
  content: ''; position: absolute; border: 1px dashed rgba(208,190,242,.2);
  border-radius: 50%; top: 50%; left: 50%; transform: translate(-50%, -50%); pointer-events: none;
}
.radar-dial:before { width: 66%; height: 66%; }
.radar-dial:after { width: 34%; height: 34%; }
.radar-sweep {
  position:absolute; inset:0; border-radius:50%;
  background: conic-gradient(from 192deg, transparent 0deg, rgba(75,252,207,.19) 37deg, transparent 75deg, transparent 360deg);
  animation: sweep 15s linear infinite; pointer-events:none;
}
@keyframes sweep {to { transform: rotate(360deg); }}
.radar-center { position:absolute; left:50%; top:50%; transform:translate(-50%,-50%); width:7px; height:7px; background:#ff8121; border-radius:50%; }
.radar-circle-label {position:absolute; font-size:.73rem; color:#b7a1d4; font-weight:700;}
.radar-dot {
  position: absolute; transform:translate(-50%,-50%); width:41px; height:41px;
  border-radius: 50%; display:flex; align-items:center; justify-content:center;
  background:#23113b; border:3px solid var(--ring); font-size:1.35rem;
  box-shadow:0 3px 0 #110923, 0 0 11px rgba(0,0,0,.12);
}
.radar-dot[title] {cursor:help;}
.mini-meta { color:#bca9df; font-size:.83rem; }
.product-mini { color:#fff3ff; font-weight:800; }
.info-panel { padding: 11px 14px; background:#2a194a; border-radius:14px; color:#cdbde5; font-size:.9rem; }

/* OCR uyarıları her cihazda aynı okunabilir koyu zeminle gösterilir. */
.ocr-notice {
  background: #22304d; border: 1px solid #557298; border-left: 4px solid #69d5ef;
  color: #fff8ff !important; padding: 13px 14px; margin: 10px 0;
  border-radius: 12px; line-height: 1.55; font-size: .94rem;
  overflow-wrap: anywhere; word-break: normal;
}
.ocr-notice--warn {
  background: #33261b; border-color: #927048; border-left-color: #ffbd65;
}
.ocr-notice--warn, .ocr-notice--info {color: #fff8ff !important;}
@media (max-width: 640px) {
  .ocr-notice {font-size: .96rem; padding: 14px 13px; line-height: 1.65;}
}

hr {border-color:#4a3470 !important;}
</style>
"""
st.markdown(THEME, unsafe_allow_html=True)


def ocr_notice(message: str, *, warning: bool = False):
    """OCR bilgilendirmelerini mobilde erişilebilir koyu kutuda göster."""
    kind = "ocr-notice--warn" if warning else "ocr-notice--info"
    st.markdown(
        f'<div class="ocr-notice {kind}" role="status">{html.escape(message)}</div>',
        unsafe_allow_html=True,
    )


def approved_food_names() -> set[str]:
    # Her kullanıcı/oturum için ayrı; global sözlüğü değiştirme.
    return set(st.session_state.get("approved_receipt_foods", []))


ICONS = {
    "tavuk": "🍗", "çilek": "🍓", "süt": "🥛", "yoğurt": "🥣",
    "muz": "🍌", "kaymak": "🥛", "domates": "🍅", "yumurta": "🥚",
    "brokoli": "🥦", "ekmek": "🍞", "elma": "🍎", "havuç": "🥕",
    "peynir": "🧀", "patates": "🥔", "mantar": "🍄", "ıspanak": "🥬",
    "salatalık": "🥒", "kıyma": "🥩", "portakal": "🍊", "limon": "🍋",
}


def icon_of(name):
    return ICONS.get(name.casefold(), "🥗")


def sample_list():
    d = date.today()
    return "\n".join([
        f"tavuk | {(d + timedelta(days=1)).isoformat()} | 1 | STT",
        f"çilek | {(d + timedelta(days=1)).isoformat()} | 2 | TETT",
        f"süt | {(d + timedelta(days=2)).isoformat()} | 1 | STT",
        f"brokoli | {(d + timedelta(days=3)).isoformat()} | 1 | TETT",
        f"muz | {(d + timedelta(days=4)).isoformat()} | 2 | TETT",
        f"yoğurt | {(d + timedelta(days=5)).isoformat()} | 1 | STT",
    ])


if "grocery_text" not in st.session_state:
    st.session_state.grocery_text = sample_list()
if "grocery_editor" not in st.session_state:
    st.session_state.grocery_editor = st.session_state.grocery_text
if "approved_receipt_foods" not in st.session_state:
    st.session_state.approved_receipt_foods = []


def get_data(on_date):
    try:
        return analyze(st.session_state.grocery_text, today=on_date, approved_names=approved_food_names())
    except (ValueError, TypeError) as exc:
        st.error(f"Liste okunamadı: {exc}")
        return {"items": [], "recipes": [], "sources": [], "warnings": []}


def ring_color(record):
    status = record["status"]
    days = record["days"]
    if "geçmiş" in status.casefold():
        return "#ff526f"
    if days is None:
        return "#a28abc"
    if days <= 1:
        return "#ff5979"
    if days <= 3:
        return "#ffc83e"
    return "#43e0b5"


def radar_html(records):
    pieces = []
    total = min(len(records), 16)
    for i, record in enumerate(records[:total]):
        p = record["product"]
        days = record["days"]
        # Tarihi yakın olanlar radarın merkezine daha yakın.
        days_radius = .21 if days is None else (.20 + min(max(days, 0), 8) * .037)
        rad = (i * 360 / max(total, 1) - 90 + (i % 2) * 14) * math.pi / 180
        x = 50 + 100 * days_radius * math.cos(rad)
        y = 50 + 100 * days_radius * math.sin(rad)
        days_text = "tarih yok" if days is None else (f"{days} gün" if days >= 0 else "tarih geçmiş")
        label = html.escape(f"{p.name}: {days_text}", quote=True)
        icon = html.escape(icon_of(p.name))
        pieces.append(
            f'<div class="radar-dot" title="{label}" '
            f'style="left:{x:.2f}%;top:{y:.2f}%;--ring:{ring_color(record)}">{icon}</div>'
        )
    return (
        '<div class="radar-space"><div class="radar-dial">'
        '<div class="radar-sweep"></div>'
        '<div class="radar-circle-label" style="left:69%;top:34%">7g</div>'
        '<div class="radar-circle-label" style="left:60%;top:46%">3g</div>'
        '<div class="radar-center"></div>' + "".join(pieces) +
        '</div></div>'
    )


st.markdown('<div class="hero-title">israf Radarı</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-sub">Merkeze yaklaşan ürünün etiket tarihi yaklaşıyor. '
    'Karar her zaman sizin. Veriler örnektir veya sizin girdiklerinizdir.</div>',
    unsafe_allow_html=True,
)

# Üst navigasyon: radar, fiş, etki.
page = st.radio("Bölüm", ["Radar", "Fiş", "Etki"], horizontal=True, label_visibility="collapsed")

if page == "Fiş":
    st.markdown('<div class="section-title">🧾 Fiş / alışveriş listesi</div>', unsafe_allow_html=True)
    st.caption("Her satır: ürün | YYYY-AA-GG | adet | STT/TETT. Yalnız ürün adını da yazabilirsiniz.")
    giris_turu = st.radio("Ürün girişi", ["Elle yaz", "Fotoğraftan fiş okut"], horizontal=True)

    if giris_turu == "Fotoğraftan fiş okut":
        ocr_notice(
            "Fotoğraf yalnızca 'Fişi oku' butonuna bastığında Gemini'ye gönderilir. "
            "Fiş üzerindeki kart numarası, telefon ve diğer kişisel bilgileri mümkünse kapat. "
            "Görüntü uygulamanın dosyalarına kaydedilmez, ancak Gemini sağlayıcısı tarafından işlenir."
        )
        foto = st.file_uploader("Fiş fotoğrafını yükle (JPG / PNG, en fazla 8 MB)",
                                type=["jpg", "jpeg", "png"], key="receipt_photo")
        if foto is not None:
            foto_data = foto.getvalue()
            current_photo_id = hashlib.sha256(foto_data).hexdigest()
            if st.session_state.get("receipt_photo_id") != current_photo_id:
                st.session_state["receipt_photo_id"] = current_photo_id
                st.session_state.pop("receipt_review", None)
                st.session_state.pop("receipt_unknown", None)
                st.session_state.pop("receipt_nonfood", None)
                st.session_state.pop("receipt_unknown_quantities", None)
            st.image(foto, caption="Okutulacak fiş (yalnızca bu oturumda)", width=270)
            if st.button("📸 Fişi Gemini ile oku", type="primary"):
                try:
                    with st.spinner("Fişteki gıda ürünleri okunuyor..."):
                        sonuc = fisten_urunleri_oku(foto_data)
                        satirlar, bilinmeyen = listeye_cevir(sonuc)
                    st.session_state["receipt_review"] = satirlar
                    st.session_state["receipt_unknown"] = bilinmeyen
                    st.session_state["receipt_nonfood"] = sonuc.excluded_nonfood
                    st.session_state["receipt_unknown_quantities"] = {u.name: u.quantity for u in sonuc.items if u.name in bilinmeyen}
                    if not satirlar:
                        ocr_notice(
                            "Katalogdaki gıdalarla eşleşme yok. Okunan ürünleri aşağıda inceleyip "
                            "gerçekten gıda olanları ayrıca onaylayabilirsin.", warning=True
                        )
                except ValueError as exc:
                    st.error(str(exc))
                except Exception as exc:
                    st.error(f"Fiş okunamadı ({type(exc).__name__}). API veya ağ bağlantısını kontrol et.")

            if st.session_state.get("receipt_nonfood"):
                ocr_notice(
                    "Gıda dışı veya hizmet kalemleri (radara aktarılmaz): "
                    + ", ".join(st.session_state["receipt_nonfood"])
                )

            pending = st.session_state.get("receipt_unknown", [])
            if pending:
                ocr_notice(
                    "Gemini gıda/içecek olarak okudu fakat kataloğun tanımadığı ürünler: "
                    + ", ".join(pending)
                    + ". Gerçekten gıda olanları aşağıdan sen onaylayabilirsin.", warning=True
                )
                # Sadece modelin gıda olarak sınıflandırdığı, kataloğun tanımadığı adaylar.
                # Modelin gıda dışı kabul ettikleri burada seçenek olmaz.
                key = "approve_" + hashlib.sha1("\n".join(pending).encode("utf-8")).hexdigest()[:10]
                selected = st.multiselect(
                    "Radara eklemek istediğin gerçek gıda/içecekleri seç",
                    options=pending, default=[], key=key,
                    help="Ürünü gözle kontrol et. Kuver, maytap ve hizmet kalemlerini onaylama."
                )
                if st.button("✅ Seçtiğim gıdaları onayla", disabled=not selected):
                    allowed = approved_food_names()
                    existing = st.session_state.get("receipt_review", "").splitlines()
                    quantities = st.session_state.get("receipt_unknown_quantities", {})
                    for name in selected:
                        # Şüpheli metin ve komut parçalarını asla katalog onayı ile aşma.
                        if known_name(name, approved_names={name}) != name:
                            continue
                        allowed.add(name)
                        qty = quantities.get(name, 1)
                        new_line = f"{name} | | {qty} | BELİRSİZ"
                        if new_line not in existing:
                            existing.append(new_line)
                    st.session_state["approved_receipt_foods"] = sorted(allowed)
                    st.session_state["receipt_review"] = "\n".join(existing)
                    st.session_state["receipt_unknown"] = [x for x in pending if x not in allowed]
                    st.rerun()

            if "receipt_review" in st.session_state and st.session_state["receipt_review"].strip():
                st.text_area(
                    "Gemini'nin okuduğu ürünler: kontrol et, gerekiyorsa tarihleri ve miktarları düzelt",
                    key="receipt_review", height=175,
                )
                st.caption("Fişte genellikle STT/TETT yoktur. Tarih boş kalır; restoran yemeklerinin güvenli saklama süresi fişten hesaplanamaz.")
                if st.button("✅ Kontrol ettim, listeye aktar"):
                    try:
                        urunler, uyarilar = parse_products(
                            st.session_state["receipt_review"], approved_names=approved_food_names()
                        )
                        if not urunler or uyarilar:
                            st.error("Liste aktarılamadı. Tanınmayan veya hatalı satırları düzelt: "
                                     + "; ".join(uyarilar))
                        else:
                            st.session_state["grocery_text"] = st.session_state["receipt_review"]
                            st.session_state["grocery_editor"] = st.session_state["receipt_review"]
                            st.success("Ürünler listeye aktarıldı. Üstten Radar sekmesine geç.")
                    except ValueError as exc:
                        st.error(f"Aktarım yapılamadı: {exc}")

    st.text_area("Ürünleri buraya yaz / düzenle", height=240, key="grocery_editor")
    if st.button("Listeyi radarda görmek için kaydet", type="primary"):
        try:
            _, uyarilar = parse_products(
                st.session_state["grocery_editor"], approved_names=approved_food_names()
            )
            st.session_state["grocery_text"] = st.session_state["grocery_editor"]
            if uyarilar:
                st.warning("Bazı ürünler tanınmadı: " + "; ".join(uyarilar))
            st.success("Liste kaydedildi. Üstten Radar bölümüne geçebilirsin.")
        except ValueError as exc:
            st.error(f"Liste kaydedilemedi: {exc}")
    st.caption("Liste bu oturumda saklanır. Alışveriş tarihi bozulma tarihi değildir.")

elif page == "Radar":
    offset = st.slider("📅 Bugünden kaç gün sonrasına bakılsın?", min_value=0, max_value=7, value=0, step=1)
    focus = date.today() + timedelta(days=offset)
    st.markdown(
        f'<span class="orange">{"Bugün" if offset == 0 else "+" + str(offset) + " gün"}</span>'
        f' <span class="mini-meta">· {focus.strftime("%d.%m.%Y")}</span>',
        unsafe_allow_html=True,
    )
    data = get_data(focus)
    records = data["items"]
    if records:
        st.markdown(radar_html(records), unsafe_allow_html=True)
        st.caption("🔴 Acil/tarihi geçmiş  ·  🟡 Yakın  ·  🟢 Daha uzak  ·  ⚪ Tarih bilinmiyor")
        st.caption("Dairelerin uzaklığı yalnızca girdiğiniz etiket tarihine göre hesaplanır, bozulmayı ölçmez.")

        st.markdown('<div class="section-title">Önce bunlar</div>', unsafe_allow_html=True)
        prioritized = sorted(
            records,
            key=lambda r: (r["days"] is None, r["days"] if r["days"] is not None else 9999),
        )
        for idx, rec in enumerate(prioritized):
            p = rec["product"]
            days = rec["days"]
            if days is None:
                subtitle = "Etiket tarihi bilinmiyor"
            elif days < 0:
                subtitle = "Etiket tarihi geçti"
            elif days == 0:
                subtitle = "Etiket tarihi bugün"
            else:
                subtitle = f"{days} gün kaldı"
            with st.container(border=True):
                left, cook, freeze = st.columns([3.1, 1.05, 1.15], vertical_alignment="center")
                with left:
                    st.markdown(
                        f'<div class="product-mini">{html.escape(icon_of(p.name))} &nbsp;'
                        f'{html.escape(p.name.title())} × {p.quantity}</div>'
                        f'<span class="mini-meta">{html.escape(subtitle)} · {html.escape(p.date_type)}</span>',
                        unsafe_allow_html=True,
                    )
                disabled = rec["status"] not in {"Tarih yaklaşıyor", "Tarih var"}
                with cook:
                    if st.button("🍳 Pişir", key=f"cook-{idx}", disabled=disabled, use_container_width=True):
                        st.session_state["action_message"] = (
                            f"{p.name.title()} için aşağıdaki tarif bölümünü inceleyebilirsin. "
                            "Etiket ve saklama koşulları uygun değilse tüketme."
                        )
                with freeze:
                    if st.button("❄️ Dondur", key=f"freeze-{idx}", disabled=disabled, use_container_width=True):
                        st.session_state["action_message"] = (
                            f"{p.name.title()} için dondurma uygunluğu ürünün türüne, ambalajına ve "
                            "saklanma geçmişine bağlıdır. Ürün zaten bozulmuşsa dondurmak güvenli yapmaz."
                        )
                if disabled:
                    st.caption("Tarihi geçmiş veya belirsiz ürün için pişirme/dondurma önerisi verilmez.")
        if st.session_state.get("action_message"):
            st.info(st.session_state["action_message"])

        st.markdown('<div class="section-title">🍳 Tarif önerileri</div>', unsafe_allow_html=True)
        st.caption("Gemini veya OpenRouter eldeki malzemelerle yeni tarif üretir; Çevrimdışı seçenek hazır tarifleri gösterir.")
        method = st.selectbox("Tarif yöntemi", ["Gemini", "OpenRouter", "Çevrimdışı"], index=0)
        today_data = get_data(date.today())  # Gelecek gün simülasyonu güvenlik onayı vermez.
        input_id = hashlib.sha256(st.session_state.grocery_text.encode("utf-8")).hexdigest()
        recipe_key = f"{input_id}:{method}"
        if st.session_state.get("recipe_input_id") != recipe_key:
            st.session_state.pop("generated_recipes", None)
            st.session_state.pop("generated_tokens", None)

        if method in ("Gemini", "OpenRouter"):
            if st.button(f"✨ {method} ile yeni tarifler üret", type="primary"):
                try:
                    st.session_state.pop("generated_recipes", None)
                    st.session_state.pop("generated_tokens", None)
                    with st.spinner(f"{method} tarif hazırlıyor..."):
                        if method == "Gemini":
                            recipes, n_in, n_out = yeni_tarif_uret(today_data["items"])
                            used_model = os.getenv("GEMINI_MODEL", "Gemini")
                        else:
                            recipes, n_in, n_out, used_model = openrouter_tarif_uret(today_data["items"])
                    st.session_state["generated_recipes"] = recipes
                    st.session_state["generated_tokens"] = (n_in, n_out)
                    st.session_state["generated_provider"] = method
                    st.session_state["generated_model"] = used_model
                    st.session_state["recipe_input_id"] = recipe_key
                except Exception as exc:
                    st.error(
                        f"{method} tarif oluşturamadı. Secrets, model erişimi veya "
                        f"ücretsiz model kullanım sınırını kontrol et. "
                        f"Hata türü: {type(exc).__name__}: {exc}"
                    )
            for j, recipe in enumerate(st.session_state.get("generated_recipes", []), 1):
                with st.expander(f"🍽️ {j}. {recipe['name']}", expanded=j == 1):
                    st.write("**Malzemeler:** " + ", ".join(recipe["ingredients"]))
                    for num, step in enumerate(recipe["steps"], 1):
                        st.write(f"{num}. {step}")
            if st.session_state.get("generated_tokens"):
                ni, no = st.session_state["generated_tokens"]
                st.caption(f"{method} API kullanımı: {ni} giriş + {no} çıkış token")
                st.caption(f"Model: {st.session_state.get('generated_model', 'belirtilmedi')}")
        else:
            if not today_data["recipes"]:
                st.info("Hazır tariflerde eşleşme bulunamadı. Gemini veya OpenRouter ile yeni tarif deneyebilirsin.")
            for recipe in today_data["recipes"]:
                with st.expander("🍽️ " + recipe["name"]):
                    st.write("**Malzemeler:** " + ", ".join(recipe["ingredients"]))
                    st.write(recipe["steps"])

        with st.expander("📚 RAG kaynakları ve güvenlik notu"):
            st.caption("Türkçe kaynak derleminden ilgili parçalar ürün adına göre seçilir. Bu anlık internet araması değildir.")
            rag_kaynaklari = ilgili_kaynaklar(today_data["items"])
            if not rag_kaynaklari:
                st.info("Bu ürünler için derlemde eşleşen kaynak bulunamadı.")
            for src in rag_kaynaklari:
                st.markdown(f"**[{src['id']}] {src['title']}**")
                st.write(src["text"])
                st.markdown(f"[Kaynağın orijinal sayfası]({src['url']})")
            st.warning("Bu kaynaklar genel bilgi verir. STT, saklama geçmişi ve gerçek ürün durumu bilinmeden güvenli tüketim onayı verilmez.")
    else:
        st.info("Henüz analiz edilecek ürün yok. Fiş sekmesinden ürün ekle.")

else:  # Etki
    data = get_data(date.today())
    records = data["items"]
    st.markdown('<div class="section-title">🌍 Etki özeti</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.metric("Ürün", len(records))
    c2.metric("≤ 2 gün", sum(1 for r in records if r["days"] is not None and 0 <= r["days"] <= 2))
    c3.metric("Hazır tarif", len(data["recipes"]))
    st.markdown('<div class="info-panel">Bu değerler liste takibini gösterir. Kurtarılan gıda miktarı, CO₂ tasarrufu veya gerçek israf azaltımı ölçülmemektedir.</div>', unsafe_allow_html=True)
    st.markdown("#### 💰 API maliyeti")
    ni, no = st.session_state.get("generated_tokens", (207, 240))
    if "generated_tokens" not in st.session_state:
        st.caption("Aşağıdaki token sayıları örnektir; gerçek API ölçümü için Gemini veya OpenRouter ile tarif oluştur.")
    else:
        st.caption("Görünen token sayıları bu oturumdaki son " + st.session_state.get("generated_provider", "model") + " isteğinden alınmıştır.")
    rin = st.number_input("Model girdi fiyatı (USD / 1 milyon token)", min_value=0.0, value=0.0, step=0.1)
    rout = st.number_input("Model çıktı fiyatı (USD / 1 milyon token)", min_value=0.0, value=0.0, step=0.1)
    cost = calculate_cost(ni, no, rin, rout)
    st.write(f"İstek: **${cost:.6f}**")
    st.write(f"1.000 kullanıcı × ayda 4 istek: **${cost * 4000:.4f}**")
    st.caption("Güncel fiyatları model sağlayıcının tarifesinden girmen gerekir. Varsayılan 0, ücretsiz kullanım kanıtı değildir.")

st.caption("Deneysel öğrenci projesi · Son karar kullanıcıya aittir · Gıda güvenliği garantisi verilmez.")
