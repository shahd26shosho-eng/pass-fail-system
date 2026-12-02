import io
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="AetherHome | نظام التكييف والمنزل الذكي",
    page_icon="❄️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# إخفاء القائمة الجانبية بالكامل وضبط RTL والواجهة الغامقة للموبايل والكمبيوتر
st.markdown(
    """
    <style>
        [data-testid="stSidebar"], [data-testid="collapsedControl"] {
            display: none !important;
        }
        .stApp {
            direction: rtl;
            text-align: right;
            background-color: #0b0f17;
            color: #f1f5f9;
        }
        h1, h2, h3, label, p, span, div {
            direction: rtl;
            text-align: right;
            word-break: normal !important;
            overflow-wrap: normal !important;
        }
        .hero-box {
            background: linear-gradient(135deg, #111827 0%, #172554 100%);
            border: 1px solid #1e3a8a;
            border-radius: 16px;
            padding: 20px;
            margin-bottom: 18px;
        }
        .card-box {
            background-color: #111827;
            border: 1px solid #1f2937;
            border-radius: 14px;
            padding: 16px;
            margin-bottom: 14px;
        }
        .badge-mode {
            display: inline-block;
            background-color: #1d4ed8;
            color: #ffffff;
            padding: 6px 14px;
            border-radius: 999px;
            font-weight: bold;
            margin: 6px 0;
        }
        .small-note {
            color: #94a3b8;
            font-size: 0.88rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# تهيئة السجل في الجلسة
if "history" not in st.session_state:
  st.session_state.history = []


def calc_effective_temp(
    room_temp: float, humidity: int, people: int, sun: str
) -> tuple[float, dict]:
  # تأثير الرطوبة: زيادة تدريجية عند تجاوز 50%
  humidity_impact = round(max(0.0, (humidity - 50) * 0.04), 2)
  # تأثير الأشخاص: كل شخص يضيف +0.45°
  people_impact = round(people * 0.45, 2)
  # تأثير الشمس: متوسطة +1.2° ، مباشرة وقوية +2.8°
  sun_map = {"منخفض": 0.0, "متوسط": 1.2, "قوي": 2.8}
  sun_impact = sun_map.get(sun, 0.0)

  effective_temp = round(
      room_temp + humidity_impact + people_impact + sun_impact, 1
  )
  breakdown = {
      "humidity": humidity_impact,
      "people": people_impact,
      "sun": sun_impact,
  }
  return effective_temp, breakdown


def decide_mode_and_target(
    effective_temp: float, humidity: int, people: int, goal: str, room_type: str
) -> tuple[str, float, str]:
  # إيقاف التكييف عند خلو الغرفة إذا لم تكن الحرارة مرتفعة جداً
  if people == 0 and effective_temp < 30.0:
    return (
        "إيقاف التكييف",
        effective_temp,
        "الغرفة فارغة والحرارة غير مرتفعة جداً، لذا يُفضل إيقاف التكييف لتوفير الطاقة.",
    )

  # إزالة الرطوبة عند ارتفاع الرطوبة مع اعتدال الحرارة
  if humidity >= 75 and effective_temp < 28.0:
    return (
        "إزالة الرطوبة",
        25.0,
        "الرطوبة مرتفعة بينما الحرارة معتدلة، فوضع إزالة الرطوبة يحسّن الإحساس دون تبريد مفرط.",
    )

  # المروحة فقط عندما تكون الحرارة مريحة والرطوبة ليست مرتفعة
  if 23.0 <= effective_temp <= 25.5 and humidity < 70:
    return (
        "المروحة فقط",
        24.5,
        "الظروف مريحة ومعتدلة؛ تشغيل المروحة يكفي لتجديد الهواء وتقليل الاستهلاك.",
    )

  # حسب هدف المستخدم
  if goal == "تبريد سريع":
    target = 21.0 if room_type != "أطفال" else 22.5
    return (
        "التبريد السريع",
        target,
        "تم اختيار تبريد أسرع للوصول لراحة فورية في ظل ارتفاع الحرارة الفعلية.",
    )
  if goal == "نوم":
    target = 24.5 if room_type != "أطفال" else 25.0
    return (
        "النوم الهادئ",
        target,
        "إعداد هادئ ومستقر مناسب للنوم وتجنب البرودة الزائدة أثناء الليل.",
    )
  if goal == "توفير":
    return (
        "الاقتصادي Eco",
        26.0,
        "يركز على تقليل استهلاك الكهرباء بهدف حرارة مستهدفة حول 26°C.",
    )

  # الوضع الافتراضي: راحة
  default_target = 24.0 if room_type != "أطفال" else 24.5
  return (
      "راحة ذكية",
      default_target,
      "موازنة ذكية بين الراحة الحرارية وتقليل استهلاك الطاقة بناءً على ظروف الغرفة.",
  )


def calc_energy_and_cost(
    mode: str,
    effective_temp: float,
    target_temp: float,
    ac_kw: float,
    kwh_price: float,
) -> dict:
  if mode == "إيقاف التكييف":
    duty_cycle = 0.05
  elif mode == "المروحة فقط":
    duty_cycle = 0.15
  elif mode == "إزالة الرطوبة":
    duty_cycle = 0.45
  elif mode == "الاقتصادي Eco":
    duty_cycle = 0.55
  elif mode == "النوم الهادئ":
    duty_cycle = 0.60
  else:
    diff = max(0.0, effective_temp - target_temp)
    duty_cycle = min(1.0, max(0.35, 0.50 + diff * 0.04))

  operating_kw = round(ac_kw * duty_cycle, 2)
  cost_1h = round(operating_kw * kwh_price, 2)
  cost_8h = round(cost_1h * 8, 2)

  # تقدير الكفاءة والتوفير الشهري مقارنة بتشغيل مستمر بكامل القدرة (100%)
  baseline_8h = ac_kw * 1.0 * 8 * kwh_price
  saved_8h = max(0.0, baseline_8h - cost_8h)
  monthly_saving = round(saved_8h * 30, 2)
  efficiency_score = int(round((1.0 - duty_cycle * 0.7) * 100))
  efficiency_score = max(30, min(98, efficiency_score))

  return {
      "duty_pct": int(round(duty_cycle * 100)),
      "operating_kw": operating_kw,
      "cost_1h": cost_1h,
      "cost_8h": cost_8h,
      "monthly_saving": monthly_saving,
      "efficiency_score": efficiency_score,
  }


def render_room_panel(key_prefix: str, default_name: str, default_temp: float):
  st.markdown(f"<div class='card-box'><h3>🏠 {default_name}</h3>", unsafe_allow_html=True)

  c1, c2 = st.columns(2)
  with c1:
    room_type = st.selectbox(
        "نوع الغرفة",
        ["معيشة", "نوم", "مكتب", "أطفال"],
        key=f"{key_prefix}_type",
    )
    goal = st.selectbox(
        "هدف المستخدم",
        ["راحة", "توفير", "نوم", "تبريد سريع"],
        key=f"{key_prefix}_goal",
    )
    sun = st.selectbox(
        "التعرض لأشعة الشمس",
        ["منخفض", "متوسط", "قوي"],
        key=f"{key_prefix}_sun",
    )

  with c2:
    room_temp = st.slider(
        "درجة حرارة الغرفة (°C)",
        16.0,
        48.0,
        default_temp,
        step=0.5,
        key=f"{key_prefix}_temp",
    )
    humidity = st.slider(
        "نسبة الرطوبة (%)", 15, 95, 55, key=f"{key_prefix}_hum"
    )
    people = st.slider(
        "عدد الأشخاص", 0, 12, 2, key=f"{key_prefix}_ppl"
    )

  eff_temp, breakdown = calc_effective_temp(room_temp, humidity, people, sun)
  mode, target_temp, reason = decide_mode_and_target(
      eff_temp, humidity, people, goal, room_type
  )
  metrics = calc_energy_and_cost(
      mode, eff_temp, target_temp, ac_kw, kwh_price
  )

  st.markdown(f"<span class='badge-mode'>الوضع المقترح: {mode}</span>", unsafe_allow_html=True)
  st.write(reason)

  m1, m2, m3, m4 = st.columns(4)
  m1.metric("الحرارة الفعلية", f"{eff_temp:.1f}°C")
  m2.metric("الحرارة المستهدفة", f"{target_temp:.1f}°C")
  m3.metric("تكلفة ساعة", f"{metrics['cost_1h']:.2f}")
  m4.metric("تكلفة 8 ساعات", f"{metrics['cost_8h']:.2f}")

  n1, n2, n3 = st.columns(3)
  n1.metric("القدرة التقديرية", f"{metrics['operating_kw']:.2f} kW")
  n2.metric("كفاءة التشغيل", f"{metrics['efficiency_score']}%")
  n3.metric("توفير شهري تقديري", f"{metrics['monthly_saving']:.2f}")

  st.caption(
      f"تفصيل الحرارة الفعلية: أساسية {room_temp:.1f}° + شمس +{breakdown['sun']:.1f}° "
      f"+ أشخاص +{breakdown['people']:.2f}° + رطوبة +{breakdown['humidity']:.2f}° | "
      f"نسبة التشغيل: {metrics['duty_pct']}%"
  )

  if st.button(f"💾 حفظ القرار ({default_name})", key=f"{key_prefix}_save"):
    st.session_state.history.append({
        "الغرفة": default_name,
        "النوع": room_type,
        "الهدف": goal,
        "حرارة الغرفة": room_temp,
        "الرطوبة %": humidity,
        "الأشخاص": people,
        "الشمس": sun,
        "الحرارة الفعلية": eff_temp,
        "الوضع": mode,
        "المستهدفة": target_temp,
        "تكلفة 1س": metrics["cost_1h"],
        "تكلفة 8س": metrics["cost_8h"],
    })
    st.success("تم حفظ القرار في السجل.")

  st.markdown("</div>", unsafe_allow_html=True)
  return {
      "name": default_name,
      "eff_temp": eff_temp,
      "mode": mode,
      "target_temp": target_temp,
      "cost_1h": metrics["cost_1h"],
      "cost_8h": metrics["cost_8h"],
      "operating_kw": metrics["operating_kw"],
  }


# العنوان الرئيسي
st.markdown(
    """
    <div class="hero-box">
        <h1 style="margin:0;">❄️ AetherHome — نظام التكييف والمنزل الذكي</h1>
        <p style="margin:6px 0 0 0; color:#cbd5e1;">
            قرار أذكى لراحة أفضل... واستهلاك طاقة أقل | إعداد وتنفيذ: شهد طارق إبراهيم — شهد مصطفى عويس
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# إعدادات التكييف والتسعير في شريط علوي واضح (بدون Sidebar)
with st.container():
  st.markdown("<div class='card-box'><h4>⚡ إعدادات التكييف والتكلفة</h4>", unsafe_allow_html=True)
  s1, s2, s3 = st.columns([2, 2, 1])
  with s1:
    ac_kw = st.slider("قدرة التكييف (kW)", 0.5, 6.0, 2.2, step=0.1)
  with s2:
    kwh_price = st.number_input(
        "سعر الكيلووات (حسب العملة المختارة)",
        min_value=0.0,
        value=2.5,
        step=0.1,
    )
  with s3:
    st.write("")
    st.write("")
    if st.button("🗑️ مسح السجل"):
      st.session_state.history = []
      st.rerun()
  st.markdown("</div>", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs([
    "🏠 التحكم والمقارنة",
    "🕒 فترات اليوم",
    "📋 السجل و CSV",
    "📖 شرح القواعد",
])

with tab1:
  col_r1, col_r2 = st.columns(2)
  with col_r1:
    r1 = render_room_panel("r1", "الغرفة الأولى", 30.0)
  with col_r2:
    r2 = render_room_panel("r2", "الغرفة الثانية", 33.0)

  st.markdown("<div class='card-box'><h4>⚖️ مقارنة سريعة بين الغرفتين</h4>", unsafe_allow_html=True)
  comp_df = pd.DataFrame([
      {
          "الغرفة": r1["name"],
          "الحرارة الفعلية": f"{r1['eff_temp']:.1f}°C",
          "الوضع المقترح": r1["mode"],
          "المستهدفة": f"{r1['target_temp']:.1f}°C",
          "تكلفة 1س": r1["cost_1h"],
          "تكلفة 8س": r1["cost_8h"],
      },
      {
          "الغرفة": r2["name"],
          "الحرارة الفعلية": f"{r2['eff_temp']:.1f}°C",
          "الوضع المقترح": r2["mode"],
          "المستهدفة": f"{r2['target_temp']:.1f}°C",
          "تكلفة 1س": r2["cost_1h"],
          "تكلفة 8س": r2["cost_8h"],
      },
  ])
  st.dataframe(comp_df, use_container_width=True, hide_index=True)
  st.markdown("</div>", unsafe_allow_html=True)

with tab2:
  st.markdown("<div class='card-box'><h4>🕒 محاكاة فترات اليوم للغرفة الأولى</h4>", unsafe_allow_html=True)
  periods = [
      ("الصباح", -2.0, "متوسط"),
      ("الظهيرة", +3.5, "قوي"),
      ("المساء", +1.0, "متوسط"),
      ("الليل", -3.0, "منخفض"),
  ]
  rows = []
  base_t = st.session_state["r1_temp"]
  base_h = st.session_state["r1_hum"]
  base_p = st.session_state["r1_ppl"]
  base_type = st.session_state["r1_type"]
  base_goal = st.session_state["r1_goal"]

  for p_name, delta_t, p_sun in periods:
    sim_t = max(16.0, min(48.0, base_t + delta_t))
    eff, _ = calc_effective_temp(sim_t, base_h, base_p, p_sun)
    m, tgt, _ = decide_mode_and_target(eff, base_h, base_p, base_goal, base_type)
    met = calc_energy_and_cost(m, eff, tgt, ac_kw, kwh_price)
    rows.append({
        "الفترة": p_name,
        "الشمس": p_sun,
        "الحرارة الفعلية": f"{eff:.1f}°C",
        "الوضع": m,
        "المستهدفة": f"{tgt:.1f}°C",
        "تكلفة 1س": met["cost_1h"],
        "تكلفة 8س": met["cost_8h"],
    })
  st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
  st.markdown("</div>", unsafe_allow_html=True)

with tab3:
  st.markdown("<div class='card-box'><h4>📋 سجل القرارات وتصدير CSV</h4>", unsafe_allow_html=True)
  if st.session_state.history:
    hist_df = pd.DataFrame(st.session_state.history)
    st.dataframe(hist_df, use_container_width=True, hide_index=True)
    csv_buf = io.StringIO()
    hist_df.to_csv(csv_buf, index=False, encoding="utf-8-sig")
    st.download_button(
        "⬇️ تحميل السجل بصيغة CSV",
        data=csv_buf.getvalue().encode("utf-8-sig"),
        file_name="aetherhome_decisions.csv",
        mime="text/csv",
    )
  else:
    st.info("لم يتم حفظ أي قرارات بعد. اضغط على «حفظ القرار» من تبويب التحكم والمقارنة.")
  st.markdown("</div>", unsafe_allow_html=True)

with tab4:
  st.markdown(
      """
      <div class='card-box'>
          <h4>📖 كيف يعمل نظام AetherHome؟ (Rule-Based System)</h4>
          <p><b>الحرارة الفعلية</b> = حرارة الغرفة + تأثير الشمس + تأثير الأشخاص + تأثير الرطوبة</p>
          <ul>
              <li><b>تأثير الرطوبة:</b> يُضاف تدريجياً عندما تتجاوز الرطوبة 50%.</li>
              <li><b>تأثير الأشخاص:</b> كل شخص يضيف <b>+0.45°</b> إلى الحساب.</li>
              <li><b>تأثير الشمس:</b> الشمس المتوسطة تضيف <b>+1.2°</b> والمباشرة القوية تضيف <b>+2.8°</b>.</li>
          </ul>
          <p class='small-note'>
              ملاحظة: النتائج تقديرية مبنية على قواعد شرطية واضحة وقابلة للتعديل، وتعتمد على المدخلات والافتراضات وليست فاتورة فعلية.
          </p>
      </div>
      """,
      unsafe_allow_html=True,
    )
                          
