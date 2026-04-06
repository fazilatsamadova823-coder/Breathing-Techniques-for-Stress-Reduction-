import json
import re
from datetime import datetime
import streamlit as st

# -------- REQUIRED VARIABLE TYPES --------
version_float = 1.2                     # float
allowed_ext = frozenset({".json"})      # frozenset
used_files = set()                      # set
student_record = {}                     # dict
app_title = "Breathing-Based Relaxation and Stress Control Survey"  # str
question_range = range(1, 16)           # range
is_running = True                       # bool

# -------- QUESTIONS --------
questions = [
    {
        "q": "How often do you use breathing techniques when you feel stressed?",
        "opts": [("Always", 0), ("Often", 1), ("Sometimes", 2), ("Rarely", 3), ("Never", 4)]
    },
    {
        "q": "How regularly do you practise breathing exercises?",
        "opts": [("Daily", 0), ("Several times a week", 1), ("Once a week", 2), ("Rarely", 3), ("Never", 4)]
    },
    {
        "q": "How easily can you slow down your breathing when needed?",
        "opts": [("Very easily", 0), ("Easily", 1), ("Sometimes", 2), ("With difficulty", 3), ("Not at all", 4)]
    },
    {
        "q": "How often do you focus on slow and deep breathing?",
        "opts": [("Always", 0), ("Often", 1), ("Sometimes", 2), ("Rarely", 3), ("Never", 4)]
    },
    {
        "q": "How quickly do breathing exercises help you feel calmer?",
        "opts": [("Very quickly", 0), ("Quickly", 1), ("Moderately", 2), ("Slowly", 3), ("Not at all", 4)]
    },
    {
        "q": "How often do you feel overwhelmed by stress?",
        "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]
    },
    {
        "q": "How often do you experience rapid or shallow breathing when stressed?",
        "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]
    },
    {
        "q": "How well can you control your breathing rhythm?",
        "opts": [("Very well", 0), ("Well", 1), ("Moderately", 2), ("Poorly", 3), ("Very poorly", 4)]
    },
    {
        "q": "How often do you use breathing techniques before sleep?",
        "opts": [("Always", 0), ("Often", 1), ("Sometimes", 2), ("Rarely", 3), ("Never", 4)]
    },
    {
        "q": "How effective are breathing exercises in reducing your stress?",
        "opts": [("Very effective", 0), ("Effective", 1), ("Moderately effective", 2), ("Slightly effective", 3), ("Not effective", 4)]
    },
    {
        "q": "How often do you forget to use breathing techniques in stressful situations?",
        "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]
    },
    {
        "q": "How often do you feel calm after practising breathing exercises?",
        "opts": [("Always", 0), ("Often", 1), ("Sometimes", 2), ("Rarely", 3), ("Never", 4)]
    },
    {
        "q": "Have you learned breathing techniques from a reliable source?",
        "opts": [("Yes, professionally", 0), ("Yes, through self-learning", 1), ("Not really", 2), ("No", 4)]
    },
    {
        "q": "How long do you usually practise breathing exercises?",
        "opts": [("More than 10 minutes", 0), ("5-10 minutes", 1), ("2-5 minutes", 2), ("Less than 2 minutes", 3), ("I do not practise", 4)]
    },
    {
        "q": "How consistent are you in practising breathing exercises over time?",
        "opts": [("Very consistent", 0), ("Consistent", 1), ("Sometimes consistent", 2), ("Rarely consistent", 3), ("Not consistent at all", 4)]
    }
]

psych_states = {
    "Excellent breathing control — very effective stress management": (0, 12),
    "Good breathing practice — generally effective": (13, 24),
    "Moderate use — improvement needed": (25, 36),
    "Low breathing skills — weak stress management": (37, 48),
    "Very poor breathing control — high stress risk": (49, 60)
}

# -------- VALIDATION FUNCTIONS --------
def validate_name(name: str) -> bool:
    if name.strip() == "":
        return False
    pattern = r"^[A-Za-z\s\-']+$"
    if not re.fullmatch(pattern, name.strip()):
        return False
    for char in name:
        if char.isdigit():
            return False
    return True


def validate_dob(dob: str) -> bool:
    try:
        datetime.strptime(dob, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def interpret_score(score: int) -> str:
    for state, score_range in psych_states.items():
        low, high = score_range
        if low <= score <= high:
            return state
    return "Unknown"


def format_result_text(data: dict) -> str:
    lines = []
    lines.append("Breathing-Based Relaxation and Stress Control Survey")
    lines.append("=" * 60)
    lines.append(f"Given Name:    {data.get('given_name', '')}")
    lines.append(f"Surname:       {data.get('surname', '')}")
    lines.append(f"Date of Birth: {data.get('date_of_birth', '')}")
    lines.append(f"Student ID:    {data.get('student_id', '')}")
    lines.append(f"Version:       {data.get('version', '')}")
    lines.append(f"Total Score:   {data.get('total_score', '')}")
    lines.append(f"Result:        {data.get('result', '')}")
    lines.append("")
    lines.append("Answers:")
    lines.append("-" * 60)
    for i, ans in enumerate(data.get("answers", []), start=1):
        lines.append(f"{i}. {ans.get('question', '')}")
        lines.append(f"   Selected: {ans.get('selected_option', '')}")
        lines.append(f"   Score:    {ans.get('score', '')}")
        lines.append("")
    return "\n".join(lines)


# -------- SESSION STATE INIT --------
def init_state():
    defaults = {
        "page": "menu",
        "selected_questions": questions,
        "record": {},
        "current_q_index": 0,
        "total_score": 0,
        "answers": [],
        "given_name": "",
        "surname": "",
        "dob": "",
        "sid": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# -------- PAGES --------
def page_menu():
    st.title(app_title)
    st.markdown("---")

    if st.button("1. Load existing result file", use_container_width=True):
        st.session_state.page = "load_result"
        st.rerun()

    if st.button("2. Start new questionnaire", use_container_width=True):
        st.session_state.selected_questions = questions
        st.session_state.page = "user_form"
        st.rerun()

    if st.button("3. Start questionnaire (load questions from file)", use_container_width=True):
        st.session_state.page = "load_questions"
        st.rerun()

    if st.button("4. Save survey questions + psychological states", use_container_width=True):
        data = {"questions": questions, "psychological_states": psych_states}
        filename = "breathing_survey_questions_and_states.json"
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        used_files.add(filename)
        st.success(f"Saved to: {filename}")


def page_load_result():
    st.title("Load Existing Result")
    uploaded = st.file_uploader("Choose a JSON result file", type=["json"])

    if uploaded:
        try:
            data = json.load(uploaded)
            used_files.add(uploaded.name)
            st.text(format_result_text(data))
        except Exception:
            st.error("Could not read the selected JSON file.")

    if st.button("Back to Menu"):
        st.session_state.page = "menu"
        st.rerun()


def page_load_questions():
    st.title("Load Questions from File")
    uploaded = st.file_uploader("Choose a JSON questions file", type=["json"])

    if uploaded:
        try:
            loaded = json.load(uploaded)
            if isinstance(loaded, dict) and "questions" in loaded:
                st.session_state.selected_questions = loaded["questions"]
            elif isinstance(loaded, list):
                st.session_state.selected_questions = loaded
            else:
                st.error("Question file format is not supported.")
                return

            used_files.add(uploaded.name)
            st.success("Questions loaded successfully.")

            if st.button("Proceed to Survey"):
                st.session_state.page = "user_form"
                st.rerun()
        except Exception:
            st.error("Could not read the selected JSON file.")

    if st.button("Back to Menu"):
        st.session_state.page = "menu"
        st.rerun()


def page_user_form():
    st.title("Enter Student Details")

    given_name = st.text_input("Given Name", value=st.session_state.given_name)
    surname = st.text_input("Surname", value=st.session_state.surname)
    dob = st.text_input("Date of Birth (YYYY-MM-DD)", value=st.session_state.dob)
    sid = st.text_input("Student ID (digits only)", value=st.session_state.sid)

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Start Survey"):
            valid = False
            while not valid:
                if not validate_name(given_name):
                    st.error("Invalid given name. Use only letters, spaces, hyphens, or apostrophes.")
                    break
                if not validate_name(surname):
                    st.error("Invalid surname. Use only letters, spaces, hyphens, or apostrophes.")
                    break
                if not validate_dob(dob):
                    st.error("Invalid date of birth. Use format YYYY-MM-DD.")
                    break
                if not sid.isdigit():
                    st.error("Student ID must contain digits only.")
                    break
                valid = True

            if valid:
                st.session_state.given_name = given_name
                st.session_state.surname = surname
                st.session_state.dob = dob
                st.session_state.sid = sid
                st.session_state.record = {
                    "given_name": given_name,
                    "surname": surname,
                    "date_of_birth": dob,
                    "student_id": sid,
                    "version": version_float
                }
                st.session_state.current_q_index = 0
                st.session_state.total_score = 0
                st.session_state.answers = []
                st.session_state.page = "question"
                st.rerun()

    with col2:
        if st.button("Back to Menu"):
            st.session_state.page = "menu"
            st.rerun()


def page_question():
    idx = st.session_state.current_q_index
    selected_questions = st.session_state.selected_questions
    total = len(selected_questions)

    if idx >= total:
        st.session_state.page = "results"
        st.rerun()
        return

    current_question = selected_questions[idx]

    st.title(f"Question {idx + 1} of {total}")
    st.markdown(f"**{current_question['q']}**")

    option_labels = [opt[0] for opt in current_question["opts"]]
    choice = st.radio("Select your answer:", option_labels, index=None, key=f"q_{idx}")

    if st.button("Next"):
        if choice is None:
            st.error("You must select one answer.")
        else:
            option_score = dict(current_question["opts"])[choice]
            st.session_state.total_score += option_score
            st.session_state.answers.append({
                "question": current_question["q"],
                "selected_option": choice,
                "score": option_score
            })
            st.session_state.current_q_index += 1

            if st.session_state.current_q_index >= total:
                result_text = interpret_score(st.session_state.total_score)
                st.session_state.record["total_score"] = st.session_state.total_score
                st.session_state.record["result"] = result_text
                st.session_state.record["answers"] = st.session_state.answers
                st.session_state.page = "results"

            st.rerun()


def page_results():
    record = st.session_state.record

    st.title("Survey Completed")
    st.markdown(f"**Total Score:** {record.get('total_score', '')}")
    st.markdown(f"**Interpretation:** {record.get('result', '')}")
    st.markdown("---")

    with st.expander("View Full Result"):
        st.text(format_result_text(record))

    result_json = json.dumps(record, indent=4, ensure_ascii=False)
    st.download_button(
        label="Download Result as JSON",
        data=result_json,
        file_name="survey_result.json",
        mime="application/json"
    )

    if st.button("Back to Menu"):
        st.session_state.page = "menu"
        st.rerun()


# -------- MAIN --------
init_state()

page = st.session_state.page

if page == "menu":
    page_menu()
elif page == "load_result":
    page_load_result()
elif page == "load_questions":
    page_load_questions()
elif page == "user_form":
    page_user_form()
elif page == "question":
    page_question()
elif page == "results":
    page_results()
