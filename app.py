import streamlit as st

st.set_page_config(
    page_title="Pass / Fail System",
    page_icon="🎓",
    layout="centered"
)

st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #fff1eb 0%, #ace0f9 100%);
        color: #1e293b;
    }
    .main-card {
        background: rgba(255, 255, 255, 0.92);
        padding: 24px;
        border-radius: 20px;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.08);
        border: 2px solid #ffffff;
        margin-bottom: 18px;
    }
    .grad-title {
        font-size: 2.1rem;
        font-weight: 800;
        text-align: center;
        background: linear-gradient(90deg, #6d28d9, #db2777, #ea580c);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 6px;
    }
    .sub-badge {
        text-align: center;
        font-size: 1.05rem;
        font-weight: 600;
        color: #4f46e5;
        background: #eef2ff;
        padding: 8px 14px;
        border-radius: 999px;
        display: inline-block;
    }
    .center-wrap {
        text-align: center;
        margin-bottom: 12px;
    }
    .desc-text {
        text-align: center;
        color: #334155;
        font-size: 1rem;
        margin-top: 8px;
    }
    div.stButton > button {
        width: 100%;
        background: linear-gradient(90deg, #7c3aed, #ec4899) !important;
        color: white !important;
        font-weight: 700 !important;
        font-size: 1.05rem !important;
        border: none !important;
        border-radius: 14px !important;
        padding: 12px 20px !important;
        box-shadow: 0 6px 16px rgba(124, 58, 237, 0.3) !important;
    }
    .result-pass {
        background: linear-gradient(135deg, #dcfce7, #bbf7d0);
        color: #14532d;
        border-left: 6px solid #16a34a;
        padding: 18px;
        border-radius: 16px;
        font-size: 1.15rem;
        font-weight: 700;
        margin-top: 14px;
        box-shadow: 0 6px 16px rgba(22, 163, 74, 0.15);
    }
    .result-fail {
        background: linear-gradient(135deg, #ffe4e6, #fecdd3);
        color: #881337;
        border-left: 6px solid #e11d48;
        padding: 18px;
        border-radius: 16px;
        font-size: 1.15rem;
        font-weight: 700;
        margin-top: 14px;
        box-shadow: 0 6px 16px rgba(225, 29, 72, 0.15);
    }
    .result-warn {
        background: linear-gradient(135deg, #fef3c7, #fde68a);
        color: #78350f;
        border-left: 6px solid #d97706;
        padding: 18px;
        border-radius: 16px;
        font-size: 1.1rem;
        font-weight: 700;
        margin-top: 14px;
        box-shadow: 0 6px 16px rgba(217, 119, 6, 0.15);
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="main-card">
    <div class="grad-title">🎓 Pass / Fail System</div>
    <div class="center-wrap">
        <span class="sub-badge">✨ نظام تحديد النجاح والرسوب الذكي ✨</span>
    </div>
    <div class="desc-text">
        أدخل درجة الطالب من <b>0</b> إلى <b>100</b> لتحديد النتيجة (درجة النجاح من <b>50</b> فأكثر).
    </div>
</div>
""", unsafe_allow_html=True)

score = st.number_input(
    "Enter student score (0 - 100):",
    min_value=-1000.0,
    max_value=1000.0,
    value=89.0,
    step=1.0
)

if st.button("🚀 Check Result"):
    if score < 0 or score > 100:
        st.markdown(
            '<div class="result-warn">⚠️ الدرجة غير صحيحة. أدخل رقماً بين (0 إلى 100).</div>',
            unsafe_allow_html=True
        )
    elif score >= 50:
        st.markdown(
            f'<div class="result-pass">🎉 النتيجة: ناجح (Pass) — الدرجة: {score:g}</div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            f'<div class="result-fail">❌ النتيجة: راسب (Fail) — الدرجة: {score:g}</div>',
            unsafe_allow_html=True
        )
