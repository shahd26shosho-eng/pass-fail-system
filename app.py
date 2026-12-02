import streamlit as st

st.set_page_config(
    page_title="محاكي التكييف والتكلفة",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        .stApp, [data-testid="stSidebar"], [data-testid="stSidebarContent"] {
            direction: rtl;
            text-align: right;
            word-break: normal !important;
            overflow-wrap: normal !important;
        }
        @media (max-width: 768px) {
            [data-testid="stSidebar"] {
                min-width: 82vw !important;
                max-width: 82vw !important;
            }
        }
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] div {
            white-space: normal !important;
            writing-mode: horizontal-tb !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def calculate_8h_cost(
    temp_c: float,
    humidity: int,
    people: int,
    sun: str,
    ac_power_kw: float,
    price_per_kwh: float,
    hours: int = 8,
) -> float:
  load_factor = 0.65
  if temp_c > 26:
    load_factor += (temp_c - 26) * 0.02
  if humidity > 60:
    load_factor += (humidity - 60) * 0.003
  load_factor += max(0, people - 1) * 0.03
  if "مباشرة" in sun or "قوية" in sun:
    load_factor += 0.15

  load_factor = max(0.3, min(load_factor, 1.0))
  energy_kwh = ac_power_kw * load_factor * hours
  return round(energy_kwh * price_per_kwh, 2)


with st.sidebar:
  st.header("⚙️ الإعدادات")
  base_room = st.selectbox(
      "الغرفة الأساسية", ["غرفة المعيشة", "غرفة أطفال"]
  )
  goal = st.selectbox("الهدف", ["راحة مثالية", "توفير الطاقة"])
  ac_kw = st.slider("قدرة التكييف (kW)", 0.5, 5.0, 2.20, step=0.10)
  kwh_price = st.number_input(
      "سعر الكيلووات", min_value=0.0, value=2.50, step=0.10
  )
  if st.button("🗑️ مسح السجل"):
    st.session_state.clear()
    st.rerun()

st.title("❄️ محاكي التكييف والتكلفة")

col1, col2 = st.columns(2)

with col1:
  st.subheader("غرفة المعيشة")
  temp_1 = st.slider("حرارة الغرفة 1 (°C)", 15.0, 55.0, 32.7, step=0.1)
  hum_1 = st.slider("رطوبة الغرفة 1 (%)", 10, 100, 50)
  ppl_1 = st.slider("أشخاص الغرفة 1", 1, 15, 2)
  sun_1 = st.selectbox(
      "شمس الغرفة 1", ["خفيفة / ظل", "متوسطة", "مباشرة وقوية"]
  )
  cost_1 = calculate_8h_cost(temp_1, hum_1, ppl_1, sun_1, ac_kw, kwh_price)
  st.info(
      f"غرفة المعيشة: {goal} | فعلية: {temp_1:.1f}°C | تكلفة 8س: {cost_1:.2f}"
  )

with col2:
  st.subheader("غرفة أطفال")
  temp_2 = st.slider("حرارة الغرفة 2 (°C)", 15.0, 55.0, 43.5, step=0.1)
  hum_2 = st.slider("رطوبة الغرفة 2 (%)", 10, 100, 88)
  ppl_2 = st.slider("أشخاص الغرفة 2", 1, 15, 8)
  sun_2 = st.selectbox(
      "شمس الغرفة 2", ["مباشرة وقوية", "متوسطة", "خفيفة / ظل"]
  )
  cost_2 = calculate_8h_cost(temp_2, hum_2, ppl_2, sun_2, ac_kw, kwh_price)
  st.info(
      f"غرفة أطفال: {goal} | فعلية: {temp_2:.1f}°C | تكلفة 8س: {cost_2:.2f}"
  )
  
