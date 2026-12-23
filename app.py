"""Gıda İsrafı Radarı: Streamlit arayüzü ve dinamik Gemini tarifleri."""

import os
from datetime import date, timedelta

import streamlit as st

from engine import analyze, calculate_cost, model_recipe
from gemini_tarif import yeni_tarif_uret

# Streamlit Cloud'daki Secrets değerlerini API istemcisine aktar.
try:
    for ad in ("GEMINI_API_KEY", "GEMINI_MODEL", "OPENROUTER_API_KEY", "OPENROUTER_MODEL"):
        if ad in st.secrets:
            os.environ[ad] = str(st.secrets[ad])
except FileNotFoundError:
    pass  # Yerel geliştirme ortamında secrets.toml zorunlu değildir.

st.set_page_config(page_title="Gıda İsrafı Radarı", page_icon="🥬")
st.title("🥬 Gıda İsrafı Radarı")
st.write("Alışveriş listeni analiz et, ürünlerinin tarihlerini gör ve tarif önerileri al.")
st.warning(
    "Bu araç ürünlerin gerçek bozulmasını veya güvenliğini doğrulamaz. "
    "STT/TETT, etiket ve saklama koşullarını ayrıca kontrol et; şüpheli gıdayı tüketme."
)
st.caption("Satır biçimi: ürün | YYYY-AA-GG | adet | STT/TETT")

iki_gun = (date.today() + timedelta(days=2)).isoformat()
alti_gun = (date.today() + timedelta(days=6)).isoformat()
orneklik = (
    f"muz | {iki_gun} | 2 | TETT\n"
    f"yoğurt | {iki_gun} | 1 | STT\n"
    f"kaymak | {iki_gun} | 1 | STT\n"
    f"çilek | {alti_gun} | 2 | TETT"
)

metin = st.text_area("Alışveriş listen", value=orneklik, height=175)
saglayici = st.selectbox("Tarif oluşturma yöntemi", ["Çevrimdışı", "Gemini", "OpenRouter"])

if st.button("🔍 Analiz et", type="primary"):
    try:
        veri = analyze(metin)
    except ValueError as hata:
        st.error(str(hata))
        st.stop()

    for uyari in veri["warnings"]:
        st.info(uyari)

    if not veri["items"]:
        st.error("Geçerli ürün bulunamadı.")
        st.stop()

    st.subheader("📊 Ürün durumu")
    for kayit in veri["items"]:
        urun = kayit["product"]
        with st.container(border=True):
            st.markdown(f"**{urun.name.title()}** × {urun.quantity}")
            st.write(f"**Durum:** {kayit['status']}")
            if kayit["days"] is not None:
                st.write(f"Etiket tarihine kalan gün: {kayit['days']}")
            st.caption(kayit["advice"])

    st.subheader("🍳 Tarif önerileri")
    if saglayici == "Gemini":
        try:
            with st.spinner("Gemini yeni tarifler oluşturuyor..."):
                tarifler, giris, cikis = yeni_tarif_uret(veri["items"])
            st.success("Gemini hazır listeden seçmeden yeni tarifler oluşturdu.")
            st.caption(f"Token kullanımı: {giris} giriş, {cikis} çıkış")
            for sira, tarif in enumerate(tarifler, start=1):
                with st.expander(f"🍽️ {sira}. {tarif['name']}", expanded=sira == 1):
                    st.write("**Malzemeler:** " + ", ".join(tarif["ingredients"]))
                    for numara, adim in enumerate(tarif["steps"], start=1):
                        st.write(f"{numara}. {adim}")
        except Exception as hata:
            st.error("Gemini tarif oluşturamadı. Secrets, model erişimi veya malzeme doğrulamasını kontrol et.")
            st.caption(f"Hata türü: {type(hata).__name__}")

    else:
        tarifler = veri["recipes"]
        if not tarifler:
            st.info("Hazır listede bu malzemelere uyan tarif yok. Gemini ile yeni tarif deneyebilirsin.")
        else:
            if saglayici == "OpenRouter":
                try:
                    secim, giris, cikis = model_recipe("OpenRouter", tarifler, veri["sources"])
                    tarifler = [secim] + [t for t in tarifler if t["id"] != secim["id"]]
                    st.caption(f"OpenRouter hazır tarifleri sıraladı. Token: {giris} / {cikis}")
                except Exception as hata:
                    st.warning("OpenRouter kullanılamadı. Çevrimdışı tarifler gösteriliyor.")
                    st.caption(f"Hata türü: {type(hata).__name__}")
            for sira, tarif in enumerate(tarifler, start=1):
                with st.expander(f"🍽️ {tarif['name']}", expanded=sira == 1):
                    st.write("**Malzemeler:** " + ", ".join(tarif["ingredients"]))
                    st.write(tarif["steps"])

    st.subheader("📚 Kaynaklar")
    for kaynak in veri["sources"]:
        st.markdown(f"[{kaynak['title']}]({kaynak['url']})")
        st.caption(kaynak["summary"])
    st.caption("Bu bağlantılar genel saklama kaynaklarıdır. Gemini'nin her tarifinin doğrulanmış kaynağı değildir.")

with st.expander("💰 API maliyeti örneği"):
    giris_fiyati = st.number_input("Girdi USD / 1 milyon token", min_value=0.0, value=0.0, step=0.1)
    cikis_fiyati = st.number_input("Çıktı USD / 1 milyon token", min_value=0.0, value=0.0, step=0.1)
    tek_istek = calculate_cost(500, 100, giris_fiyati, cikis_fiyati)
    st.write(f"Bir örnek istek: ${tek_istek:.6f}")
    st.write(f"1000 kullanıcı × ayda 4 istek: ${tek_istek * 4000:.4f}")
    st.caption("Örnek hesap; gerçek ücret model tarifesine ve token sayısına bağlıdır.")
