"""Gıda İsrafı Radarı: Streamlit arayüzü ve dinamik Gemini tarifleri."""
import streamlit as st
from engine import analyze, model_recipe, calculate_cost
from datetime import date, timedelta

st.set_page_config(
    page_title="Gıda İsrafı Radarı",
    page_icon="🥬"
)

st.title("🥬 Gıda İsrafı Radarı")

st.write(
    "Alışveriş listeni analiz et, öncelikli ürünleri gör "
    "ve tarif önerisi al."
)

st.warning(
    "Bu sistem gerçek bozulmayı veya gıda güvenliğini "
    "kesin olarak belirlemez. Tarih ve saklama koşullarını "
    "kontrol edin."
)

st.caption(
    "Örnek biçim: ürün | YYYY-AA-GG | adet | STT/TETT"
)

near = (date.today() + timedelta(days=2)).isoformat()
later = (date.today() + timedelta(days=6)).isoformat()

example = (
    f"muz | {near} | 2 | TETT\n"
    f"yoğurt | {near} | 1 | STT\n"
    f"domates | {later} | 3 | TETT\n"
    f"yumurta | {later} | 6 | STT"
)

text = st.text_area(
    "Alışveriş listen",
    value=example,
    height=175
)

provider = st.selectbox(
    "Tarif seçici",
    ["Çevrimdışı", "Gemini", "OpenRouter"]
)

if st.button("🔍 Analiz et", type="primary"):

    try:
        data = analyze(text)

    except ValueError as e:
        st.error(str(e))
        st.stop()

    for warn in data["warnings"]:
        st.info(warn)

    if not data["items"]:
        st.error("Tanınan ürün bulunamadı.")
        st.stop()

    st.subheader("📊 Ürün durumu")

    for item in data["items"]:
        product = item["product"]

        with st.container(border=True):
            st.markdown(
                f"**{product.name.title()}** × {product.quantity}"
            )

            st.write(f"**Durum:** {item['status']}")

            if item["days"] is not None:
                st.write(
                    f"Etiket tarihine kalan gün: {item['days']}"
                )

            st.caption(item["advice"])

    st.subheader("🍳 Tarif önerileri")

    recipes = data["recipes"]

    if not recipes:
        st.info(
            "Tarih bilgisi uygun olan ürünlerle "
            "eşleşen tarif yok."
        )

    else:
        chosen = recipes[0]

        if provider != "Çevrimdışı":

            try:
                chosen, input_tokens, output_tokens = model_recipe(
                    provider,
                    recipes,
                    data["sources"]
                )

                st.success("Yapay zekâ bir tarif seçti.")

                st.caption(
                    f"Token kullanımı: {input_tokens} giriş, "
                    f"{output_tokens} çıkış"
                )

            except Exception:
                st.warning(
                    "Model kullanılamadı. "
                    "Çevrimdışı öneri gösteriliyor."
                )

        st.markdown(f"**{chosen['name']}**")

        st.write(
            "Malzemeler: " +
            ", ".join(chosen["ingredients"])
        )

        st.write(chosen["steps"])

        if len(recipes) > 1:
            st.write(
                "Diğer tarifler: " +
                ", ".join(
                    r["name"]
                    for r in recipes
                    if r["id"] != chosen["id"]
                )
            )

    st.subheader("📚 Kaynaklar")

    for source in data["sources"]:
        st.markdown(
            f"[{source['title']}]({source['url']})"
        )

        st.caption(source["summary"])


with st.expander("💰 API maliyeti örneği"):

    in_rate = st.number_input(
        "Girdi USD / 1 milyon token",
        min_value=0.0,
        value=0.0,
        step=0.1
    )

    out_rate = st.number_input(
        "Çıktı USD / 1 milyon token",
        min_value=0.0,
        value=0.0,
        step=0.1
    )

    one = calculate_cost(
        500, 100, in_rate, out_rate
    )

    st.write(f"Bir istek: ${one:.6f}")

    st.write(
        f"1000 kullanıcı × ayda 4 istek: ${one * 4000:.4f}"
    )
