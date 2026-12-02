With st.sidebar:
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


def calculate_8h_cost(
    temp_c: float,
    humidity: int,
    people: int,
    sun: str,
    ac_power_kw: float,
    price_per_kwh: float,
    hours: int = 8,
) -> float:
  # معامل حمل إضافي بناءً على الحرارة والرطوبة وعدد الأشخاص والشمس
  load_factor = 0.65  # نسبة تشغيل أساسية
  if temp_c > 26:
    load_factor += (temp_c - 26) * 0.02
  if humidity > 60:
    load_factor += (humidity - 60) * 0.003
  load_factor += max(0, people - 1) * 0.03
  if "مباشرة" in sun or "قوية" in sun:
    load_factor += 0.15

  # تقييد نسبة التشغيل بين 30% و 100%
  load_factor = max(0.3, min(load_factor, 1.0))

  # استهلاك الطاقة بالكيلووات ساعة خلال عدد الساعات ثم ضربه في السعر
  energy_kwh = ac_power_kw * load_factor * hours
  return round(energy_kwh * price_per_kwh, 2)
