import streamlit as st

st.set_page_config(
    page_title="Pass / Fail System",
    page_icon="🎓",
    layout="centered"
)

st.title("🎓 Pass / Fail System")
st.subheader("نظام تحديد النجاح والرسوب")
st.write("أدخل درجة الطالب من 0 إلى 100 لتحديد النتيجة (درجة النجاح من 50 فأكثر).")

score = st.number_input("Enter student score (0 - 100):", min_value=-1000.0, max_value=1000.0, value=70.0, step=1.0)

if st.button("Check Result"):
    if score < 0 or score > 100:
        st.warning("⚠️ الدرجة غير صحيحة. أدخل رقماً بين (0 إلى 100).")
    elif score >= 50:
        st.success("✅ النتيجة: ناجح (Pass)")
    else:
        st.error("❌ النتيجة: راسب (Fail)")
      
