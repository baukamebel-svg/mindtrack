import json
import uuid
from datetime import datetime
import streamlit as st

DATA_FILE = "data.json"

# ---------- helpers ----------
def load_data():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def save_data(items):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)

def now_iso():
    return datetime.now().isoformat(timespec="seconds")

# ---------- UI ----------
st.set_page_config(page_title="MindTrack | Ойлау траекториясы", page_icon="🧠", layout="wide")

st.title("🧠 MindTrack — Ойлау траекториясын бағалау платформасы")
st.caption("Мақсат: дұрыс жауаптан бұрын — ойлау жолын көру. (MVP нұсқа)")

# --- MindTrack құндылықтары (Басты бет) ---
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### 🎯 Миссия")
    st.write("Оқушының ойлау қабілетін дамытып, әділ бағалау арқылы жауапты тұлға қалыптастыру.")

with col2:
    st.markdown("### 🧭 Құндылықтар")
    st.write("✅ Әділдік және жауапкершілік")
    st.write("✅ Еңбекқорлық және кәсіби біліктілік")

with col3:
    st.markdown("### 📈 Нәтиже")
    st.write("• Ойлау траекториясы көрінеді")
    st.write("• Адал еңбек бағаланады")
    st.write("• Мұғалімнің кәсіби шешімі күшейеді")

st.divider()

tab1, tab2, tab3 = st.tabs(["👨‍🎓 Оқушы", "📚 Жіберілген жұмыстар", "👩‍🏫 Мұғалім панелі"])

# Demo тапсырмалар (кейін админ арқылы қоса аласыз)
TASKS = [
    {"id": "T1", "title": "Сызықтық теңдеу", "task": "2x + 5 = 17 теңдеуін шешіп, шешу қадамдарын көрсет."},
    {"id": "T2", "title": "Процент", "task": "Баға 20% арзандады. Егер бастапқы баға 15 000 тг болса, жаңа баға қанша?"},
    {"id": "T3", "title": "Геометрия", "task": "Үшбұрыштың бұрыштары 40°, 60°, x°. x-ті тап және дәлелде."},
]

data = load_data()

# ---------- tab1: student ----------
with tab1:
    st.subheader("Оқушы тапсырманы орындап жібереді")
    colA, colB = st.columns(2)

    with colA:
        student_name = st.text_input("Оқушының аты-жөні", placeholder="Мысалы: Айару Әбілдаева")
        grade = st.selectbox("Сынып", ["5", "6", "7", "8", "9", "10", "11"])
        chosen = st.selectbox("Тапсырма", TASKS, format_func=lambda x: f"{x['id']} — {x['title']}")

        st.markdown("**Тапсырма мәтіні:**")
        st.info(chosen["task"])

    with colB:
        solution_steps = st.text_area(
            "Шешу жолы (қадам-қадамымен)",
            placeholder="1-қадам... 2-қадам... Неліктен солай жасадың?",
            height=180,
        )
        final_answer = st.text_input("Соңғы жауап", placeholder="Мысалы: x = 6")
        reflection = st.text_area(
            "Рефлексия: Мен қалай ойладым? Қай жерде қиналдым? Нені үйрендім?",
            placeholder="Қиын болған жері... Келесіде қалай жақсартамын...",
            height=140,
        )

    rubric = st.expander("🧾 Өзін-өзі бағалау (оқушыға арналған)")
    with rubric:
        st.write("Төмендегіні өзіңізге белгілеп жіберіңіз (1–10):")
        self_logic = st.slider("Логика және дәлел", 1, 10, 7)
        self_clarity = st.slider("Түсіндіру айқындығы", 1, 10, 7)
        self_effort = st.slider("Еңбек және ұқыптылық", 1, 10, 8)

    if st.button("✅ Жіберу", use_container_width=True):
        if not student_name.strip():
            st.error("Оқушының аты-жөнін енгізіңіз.")
        elif not solution_steps.strip():
            st.error("Шешу жолын жазыңыз (қадамдар міндетті).")
        else:
            item = {
                "uid": str(uuid.uuid4()),
                "created_at": now_iso(),
                "student_name": student_name.strip(),
                "grade": grade,
                "task_id": chosen["id"],
                "task_title": chosen["title"],
                "task_text": chosen["task"],
                "solution_steps": solution_steps.strip(),
                "final_answer": final_answer.strip(),
                "reflection": reflection.strip(),
                "self_scores": {
                    "logic": self_logic,
                    "clarity": self_clarity,
                    "effort": self_effort
                },
                "teacher_feedback": "",
                "teacher_scores": {
                    "mastery": None,
                    "artistry": None,
                    "culture": None,
                    "reflection": None,
                    "result": None,
                    "average": None
                },
            }
            data.append(item)
            save_data(data)
            st.success("Жұмысыңыз сақталды! 🎉")

# ---------- tab2: submissions ----------
with tab2:
    st.subheader("Жіберілген жұмыстар тізімі")
    if not data:
        st.warning("Әзірге жіберілген жұмыс жоқ.")
    else:
        c1, c2, c3 = st.columns(3)
        with c1:
            f_grade = st.selectbox("Сынып бойынша сүзгі", ["Барлығы"] + sorted({d["grade"] for d in data}))
        with c2:
            f_task = st.selectbox("Тапсырма бойынша сүзгі", ["Барлығы"] + sorted({d["task_id"] for d in data}))
        with c3:
            q = st.text_input("Іздеу (аты)", placeholder="Оқушы аты")

        filtered = data
        if f_grade != "Барлығы":
            filtered = [d for d in filtered if d["grade"] == f_grade]
        if f_task != "Барлығы":
            filtered = [d for d in filtered if d["task_id"] == f_task]
        if q.strip():
            filtered = [d for d in filtered if q.lower() in d["student_name"].lower()]

        st.write(f"Нәтиже: **{len(filtered)}** жұмыс")
        for d in reversed(filtered):
            avg = d.get("teacher_scores", {}).get("average", None)
            avg_txt = f" | Орташа: {avg}/10" if avg is not None else ""
            with st.expander(f"{d['created_at']} | {d['grade']}-сынып | {d['student_name']} | {d['task_id']} — {d['task_title']}{avg_txt}"):
                st.markdown("**Тапсырма:**")
                st.write(d["task_text"])
                st.markdown("**Шешу жолы:**")
                st.code(d["solution_steps"])
                st.markdown("**Соңғы жауап:**")
                st.write(d["final_answer"] if d["final_answer"] else "—")
                st.markdown("**Рефлексия:**")
                st.write(d["reflection"] if d["reflection"] else "—")
                st.markdown("**Өзін-өзі бағалау:**")
                st.json(d["self_scores"], expanded=False)
                if d.get("teacher_feedback"):
                    st.markdown("**Мұғалім пікірі:**")
                    st.success(d["teacher_feedback"])

# ---------- tab3: teacher panel ----------
with tab3:
    st.subheader("Мұғалім панелі (кері байланыс + бағалау)")
    st.caption("MVP-де құпиясөз қойылмаған. Қаласаңыз, пароль/логин қосып берем.")

    if not data:
        st.warning("Әзірге мәлімет жоқ.")
    else:
        # choose submission
        options = [(d["uid"], f"{d['created_at']} | {d['grade']}-сынып | {d['student_name']} | {d['task_id']}") for d in data]
        uid = st.selectbox("Жұмысты таңдаңыз", options, format_func=lambda x: x[1])[0]
        item = next(d for d in data if d["uid"] == uid)

        left, right = st.columns([1.2, 1])

        with left:
            st.markdown("### Жұмыс мазмұны")
            st.write(f"**Оқушы:** {item['student_name']}  |  **Сынып:** {item['grade']}")
            st.write(f"**Тапсырма:** {item['task_id']} — {item['task_title']}")
            st.info(item["task_text"])
            st.markdown("**Шешу жолы:**")
            st.code(item["solution_steps"])
            st.markdown("**Соңғы жауап:**")
            st.write(item["final_answer"] if item["final_answer"] else "—")
            st.markdown("**Рефлексия:**")
            st.write(item["reflection"] if item["reflection"] else "—")

        with right:
            st.markdown("### Бағалау (1–10)")
            mastery = st.slider("Педагогикалық шеберлік (нәтиже/ойлау сапасы)", 1, 10, 8)
            artistry = st.slider("Әртістілік (ұсынуы/айқындығы)", 1, 10, 7)
            culture = st.slider("Жалпы мәдениет (эрудиция/байланыс)", 1, 10, 7)
            refl = st.slider("Рефлексивтілік (өз ұстанымы/дәлелі)", 1, 10, 8)
            result = st.slider("Нәтижелілік (прогресс/мақсат)", 1, 10, 8)

            # --- Орташа баллды автомат есептеу ---
            avg_score = round((mastery + artistry + culture + refl + result) / 5, 2)

            st.markdown("### 📊 Жалпы нәтиже")
            st.metric(
                label="Орташа балл",
                value=f"{avg_score} / 10",
                help="5 критерий бойынша автомат есептелген орташа көрсеткіш"
            )

            feedback = st.text_area(
                "Қысқа кері байланыс",
                placeholder="Мықты тұсы: ... Дамытатын тұсы: ... Келесі қадам: ...",
                height=140
            )

            if st.button("💾 Сақтау", use_container_width=True):
                item["teacher_feedback"] = feedback.strip()
                item["teacher_scores"] = {
                    "mastery": mastery,
                    "artistry": artistry,
                    "culture": culture,
                    "reflection": refl,
                    "result": result,
                    "average": avg_score
                }
                save_data(data)
                st.success("Сақталды ✅")

st.divider()
st.caption("© MindTrack MVP — 2-кезең демонстрациясына арналған прототип")
