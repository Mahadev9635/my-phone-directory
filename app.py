import streamlit as st
import pandas as pd
import requests

# Page Configuration
st.set_page_config(page_title="Permanent Directory", page_icon="📞", layout="centered")
st.title("📞 Permanent Phone Directory App")
st.markdown("Yeh data seedhe aapki Google Sheet me permanently save ho raha hai.")

# 💻 Aapka live Google Script URL
API_URL = "https://script.google.com/macros/s/AKfycbz7-gBguw9uHJxyb7k2PqZqLyF7tPirGVxcCpV1yOlcv_S8tUmpEZP3Y7woEc9o_3HuRA/exec"

# Function: Backend se data recall (read) karne ke liye
def load_data_from_sheets():
    try:
        response = requests.get(API_URL)
        data = response.json() # List of lists (rows)
        if len(data) > 1:
            return pd.DataFrame(data[1:], columns=data[0])
        else:
            return pd.DataFrame(columns=["Name", "Phone Number", "City", "Profession"])
    except Exception as e:
        st.error(f"Backend se connect nahi ho paya: {e}")
        return pd.DataFrame(columns=["Name", "Phone Number", "City", "Profession"])

# Data load karo
df = load_data_from_sheets()

# Frontend Tabs
tab1, tab2 = st.tabs(["➕ Add New Data", "🔍 Search Details"])

# --- TAB 1: DATA ADD KARNE KE LIYE ---
with tab1:
    st.subheader("Enter Person Details")
    with st.form("user_form", clear_on_submit=True):
        name = st.text_input("Full Name:")
        phone = st.text_input("Phone Number:")
        city = st.text_input("City/Address:")
        profession = st.text_input("Work/Profession:")
        
        # ✅ Yahan galti theek ho gayi hai
        submit_btn = st.form_submit_button("Save to Cloud Database")
        
        if submit_btn:
            if name and phone:
                payload = {"name": name, "phone": str(phone), "city": city, "profession": profession}
                with st.spinner("Saving to cloud..."):
                    res = requests.post(API_URL, json=payload)
                
                if res.status_code == 200:
                    st.success(f"🎉 Success! {name} ka data Google Sheet me permanently save ho gaya.")
                    st.rerun()
                else:
                    st.error("❌ Data save karne me koi dikkat aayi.")
            else:
                st.error("⚠️ Name aur Phone Number zaroori hain!")

# --- TAB 2: DATA SEARCH/RECALL KARNE KE LIYE ---
with tab2:
    st.subheader("Recall Person Details by Number")
    search_query = st.text_input("Enter Phone Number to Search:")
    search_btn = st.button("Search Now")
    
    if search_btn:
        if search_query:
            if not df.empty:
                df["Phone Number"] = df["Phone Number"].astype(str)
                result = df[df["Phone Number"] == str(search_query).strip()]
                
                if not result.empty:
                    st.success("🎯 Detail Mil Gayi!")
                    for index, row in result.iterrows():
                        st.write(f"👤 **Name:** {row['Name']}")
                        st.write(f"📱 **Phone:** {row['Phone Number']}")
                        st.write(f"📍 **City:** {row['City']}")
                        st.write(f"💼 **Profession:** {row['Profession']}")
                        st.markdown("---")
                else:
                    st.warning("❌ Is number ka koi data cloud me nahi mila.")
            else:
                st.warning("📂 Database abhi khali hai.")
        else:
            st.error("⚠️ Please enter a number to search.")