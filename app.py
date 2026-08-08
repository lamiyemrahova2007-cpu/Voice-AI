import streamlit as st
import requests

# Səhifənin başlığı və dizaynı
st.set_page_config(page_title="Voice AI", page_icon="💡", layout="centered")

st.title("💡 Voice AI - Səs Xülasə Sistemi")
st.write("Səs faylınızı yükləyin, süni intellekt onu mətnə çevirib xülasə etsin.")

# Səs faylı yükləmək üçün qutu
uploaded_file = st.file_uploader("Səs faylını seçin (mp3, wav, m4a)", type=["mp3", "wav", "m4a", "ogg"])

if uploaded_file is not None:
    if st.button("Səsi Emal Et və Xülasə Al"):
        with st.spinner("Səs emal olunur, zəhmət olmasa gözləyin..."):
            try:
                # Faylı FastAPI backend-inə göndəririk
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                response = requests.post("http://127.0.0.1:8000/upload-audio/", files=files)
                result = response.json()
                
                if result.get("status") == "success":
                    st.success("Məlumatlar uğurla emal olundu!")
                    
                    st.subheader("📝 Orijinal Mətn (Transcript):")
                    st.write(result.get("transcript"))
                    
                    st.subheader("📌 Süni İntellekt Xülasəsi:")
                    st.write(result.get("summary"))
                else:
                    st.error(f"Xəta baş verdi: {result.get('message')}")
            except Exception as e:
                st.error(f"Serverlə əlaqə qurmaq mümkün olmadı: {e}")
