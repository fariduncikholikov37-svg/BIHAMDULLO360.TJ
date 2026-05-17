import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime, timedelta

# --- 1. ТАНЗИМОТИ СИСТЕМА ВА ДИЗАЙНИ КАСБӢ ---
st.set_page_config(page_title="Рӯзномаи Рақамӣ", layout="wide", page_icon="🎓")

# Папка барои сабти видеоҳо
if not os.path.exists("videos"):
    os.makedirs("videos")

# Дизайни касбӣ ва ислоҳи шрифтҳо + ДИЗАЙНИ WHATSAPP (CSS)
st.markdown("""
    <style>
    /* Маҷбур кардани ранги сафед барои пасманзар ва сиёҳ барои матн */
    .stApp { 
        background-color: #f4f7f6 !important; 
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif !important;
        color: #000000 !important;
    }
    
    input, select, textarea, div[data-baseweb="input"], div[data-baseweb="select"] {
        background-color: #ffffff !important;
        color: #000000 !important;
        border: 1px solid #94a3b8 !important;
        border-radius: 8px !important;
    }
    
    [data-testid="stSidebar"] {
        background-color: #ffffff !important;
        border-right: 2px solid #e2e8f0;
    }
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] span, [data-testid="stSidebar"] label {
        color: #0f172a !important;
        font-weight: 500 !important;
        font-size: 16px !important;
    }

    h1 { color: #1d4ed8 !important; text-align: center; font-weight: 800 !important; text-shadow: 1px 1px 2px rgba(0,0,0,0.1); }
    h2, h3 { color: #0f172a !important; font-weight: 700 !important; }

    .stButton>button { 
        background-color: #2563eb !important; color: #ffffff !important; border-radius: 8px !important; 
        font-weight: bold !important; border: none !important; padding: 10px 20px !important; width: 100%; transition: 0.3s;
    }
    .stButton>button:hover { background-color: #1e40af !important; transform: scale(1.02); }

    [data-testid="stDataFrame"] { background-color: #ffffff !important; }
    div[data-testid="stDataFrame"] td, div[data-testid="stDataFrame"] th { color: #000000 !important; }

    /* --- СТИЛИ ЧАТИ WHATSAPP --- */
    .wa-chat-box {
        background-image: url('https://user-images.githubusercontent.com/15075759/28719144-86dc0f70-73b1-11e7-911d-60d70fcded21.png');
        background-color: #e5ddd5;
        padding: 20px; border-radius: 10px; height: 400px; overflow-y: auto;
        display: flex; flex-direction: column; gap: 10px; border: 1px solid #ccc; margin-bottom: 15px;
    }
    .wa-msg { max-width: 75%; padding: 8px 12px; border-radius: 10px; font-size: 15px; position: relative; box-shadow: 0 1px 1px rgba(0,0,0,0.1); color: #000; }
    .wa-sent { background-color: #dcf8c6; align-self: flex-end; border-top-right-radius: 0; }
    .wa-received { background-color: #ffffff; align-self: flex-start; border-top-left-radius: 0; }
    .wa-time { font-size: 10px; color: #888; text-align: right; margin-top: 4px; display: block; }
    
    .wa-contact {
        display: flex; align-items: center; padding: 10px; border-bottom: 1px solid #f2f2f2; background: white; border-radius: 10px; margin-bottom: 5px;
    }
    .wa-avatar { width: 40px; height: 40px; background-color: #25d366; color: white; border-radius: 50%; display: flex; justify-content: center; align-items: center; font-weight: bold; margin-right: 15px; }
    </style>
""", unsafe_allow_html=True)


# --- 2. БАЗАИ МАЪЛУМОТ (БАРОИ ГУМ НАШУДАНИ 100% МАЪЛУМОТ) ---
DB_FILE = "database.json"

def load_data():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
                if "messages" not in data: data["messages"] = []
                if "chats" not in data: data["chats"] = []
                if "contacts" not in data: data["contacts"] = {}
                return data
            except: pass
    return {"users": {}, "journals": {}, "videos": [], "student_diaries": {}, "messages": [], "chats": [], "contacts": {}}

def save_data():
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(st.session_state.db, f, ensure_ascii=False, indent=4)

if 'db' not in st.session_state: st.session_state.db = load_data()
if 'current_user' not in st.session_state: st.session_state.current_user = None

st.session_state.users = st.session_state.db["users"]

# --- ФУНКСИЯИ НАВИ ЧАТ (WHATSAPP) ---
def messenger_ui():
    st.header("💬 WhatsApp Чат")
    me = st.session_state.current_user
    if me not in st.session_state.db["contacts"]:
        st.session_state.db["contacts"][me] = []

    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("Контактҳо")
        with st.expander("➕ Иловаи контакт"):
            new_c = st.text_input("Логини шахс:")
            if st.button("Илова кардан"):
                if new_c in st.session_state.db["users"] and new_c != me:
                    if new_c not in st.session_state.db["contacts"][me]:
                        st.session_state.db["contacts"][me].append(new_c)
                        save_data()
                        st.rerun()
                else: st.error("Логин ёфт нашуд!")

        # Рӯйхати контактҳо
        contacts = st.session_state.db["contacts"][me]
        chat_with = None
        if contacts:
            # Ислоҳи KeyError
            chat_with = st.selectbox("Шахс барои суҳбат:", contacts, format_func=lambda x: st.session_state.db["users"].get(x, {}).get("name", x))
            
            for c in contacts:
                # Ислоҳи IndexError ва KeyError
                c_name = st.session_state.db["users"].get(c, {}).get("name", str(c))
                avatar_letter = c_name[0].upper() if c_name else "?"
                st.markdown(f'<div class="wa-contact"><div class="wa-avatar">{avatar_letter}</div><b>{c_name}</b></div>', unsafe_allow_html=True)
        else:
            st.info("Контакт надоред.")

    with col2:
        if chat_with:
            # Ислоҳи KeyError
            target_name = st.session_state.db["users"].get(chat_with, {}).get("name", chat_with)
            st.write(f"#### 👤 Суҳбат бо: {target_name}")
            
            # Намоиши паёмҳо
            chat_html = '<div class="wa-chat-box">'
            for m in st.session_state.db.get("chats", []):
                if (m["from"] == me and m["to"] == chat_with) or (m["from"] == chat_with and m["to"] == me):
                    css_class = "wa-sent" if m["from"] == me else "wa-received"
                    chat_html += f'<div class="wa-msg {css_class}">{m["text"]}<span class="wa-time">{m["time"]}</span></div>'
            chat_html += '</div>'
            st.markdown(chat_html, unsafe_allow_html=True)
            
            # Фиристодан
            c_input, c_btn = st.columns([4, 1])
            with c_input:
                new_m = st.text_input("Сообщение...", key="m_input", label_visibility="collapsed")
            with c_btn:
                if st.button("➤", use_container_width=True):
                    if new_m:
                        st.session_state.db["chats"].append({
                            "from": me, "to": chat_with, 
                            "text": new_m, "time": datetime.now().strftime("%H:%M")
                        })
                        save_data()
                        st.rerun()


# --- 3. КАБИНЕТИ ОМӮЗГОР ---
def teacher_cabinet():
    st.sidebar.title("👨‍🏫 Кабинети Омӯзгор")
    # Саҳифаи "Баҳомонӣ ва Ирсол" гирифта шуд
    teacher_page = st.sidebar.radio("Амалҳо:", ["📊 Журнали Синф", "📹 Видео ба Волидайн", "💬 Чат"])

    if teacher_page == "📊 Журнали Синф":
        st.header("📊 Идоракунии Журнали Синф")
        
        col1, col2 = st.columns([3, 1])
        with col1:
            new_subject = st.text_input("📚 Илова кардани фанни нав (масалан: Физика):")
        with col2:
            st.write(" ")
            st.write(" ")
            if st.button("➕ Фан сохтан"):
                if new_subject and new_subject not in st.session_state.db["journals"]:
                    dates = [(datetime.now() + timedelta(days=i)).strftime("%d.%m") for i in range(10)]
                    st.session_state.db["journals"][new_subject] = {
                        "columns": ["Логин", "Ному Насаб"] + dates,
                        "data": []
                    }
                    save_data()
                    st.success(f"Фанни {new_subject} илова шуд!")
                elif new_subject in st.session_state.db["journals"]:
                    st.warning("Ин фан аллакай вуҷуд дорад.")

        subjects_list = list(st.session_state.db["journals"].keys())
        if not subjects_list:
            st.info("Ҳоло ягон фан вуҷуд надорад. Лутфан фан илова кунед.")
            return

        st.markdown("---")
        selected_sub = st.selectbox("📌 Фанро интихоб кунед:", subjects_list)
        
        col_s1, col_s2 = st.columns([3, 1])
        with col_s1:
            student_login = st.text_input("👤 Логини хонанда барои дохил кардан:")
        with col_s2:
            st.write(" ")
            st.write(" ")
            if st.button("➕ Хонандаро илова кардан"):
                if student_login in st.session_state.db["users"] and st.session_state.db["users"][student_login]["role"] == "Хонанда":
                    student_name = st.session_state.db["users"][student_login]["name"]
                    existing_logins = [row[0] for row in st.session_state.db["journals"][selected_sub]["data"]]
                    if student_login not in existing_logins:
                        empty_row = [student_login, student_name] + [""] * 10
                        st.session_state.db["journals"][selected_sub]["data"].append(empty_row)
                        save_data()
                        st.success(f"{student_name} дохил карда шуд!")
                    else: st.warning("Ин хонанда аллакай ҳаст.")
                else: st.error("Хонанда ёфт нашуд!")

        # Ислоҳи хатогии ValueError (баробар кардани сутунҳо ва сатрҳо)
        columns = st.session_state.db["journals"][selected_sub]["columns"]
        raw_data = st.session_state.db["journals"][selected_sub]["data"]
        fixed_data = []
        for row in raw_data:
            if len(row) < len(columns): row.extend([""] * (len(columns) - len(row)))
            elif len(row) > len(columns): row = row[:len(columns)]
            fixed_data.append(row)
        
        st.session_state.db["journals"][selected_sub]["data"] = fixed_data

        st.write(f"### Журнали фанни: {selected_sub}")
        df_journal = pd.DataFrame(fixed_data, columns=columns)
        edited_df = st.data_editor(df_journal, key=f"jour_{selected_sub}", use_container_width=True, hide_index=True) # hide_index илова шуд
        
        if st.button("💾 Захира кардани баҳоҳои Журнал"):
            st.session_state.db["journals"][selected_sub]["data"] = edited_df.values.tolist()
            save_data()
            st.success("Баҳоҳо 100% сабт шуданд!")

        st.markdown("---")
        # ИРСОЛИ БАҲОҲО МУСТАҚИМАН АЗ ЖУРНАЛ
        st.write("### 📤 Ирсоли баҳоҳо ба Волидайн аз Журнал")
        existing_students = [row[0] for row in fixed_data]
        if existing_students:
            c_send1, c_send2 = st.columns(2)
            with c_send1:
                # Ислоҳи KeyError
                sel_student_log = st.selectbox("Хонандаро интихоб кунед:", existing_students, format_func=lambda x: st.session_state.db["users"].get(x, {}).get("name", x))
            with c_send2:
                parent_log_input = st.text_input("Логини Волидайнро нависед:")
                
            if st.button("🚀 Ба волидайн равон кардан"):
                if parent_log_input in st.session_state.db["users"] and st.session_state.db["users"][parent_log_input]["role"] == "Волидайн":
                    # Ҷустуҷӯи баҳоҳои хонанда аз журнал (Ислоҳи KeyError)
                    s_name = st.session_state.db["users"].get(sel_student_log, {}).get("name", sel_student_log)
                    grades_to_send = []
                    
                    for row in st.session_state.db["journals"][selected_sub]["data"]:
                        if row[0] == sel_student_log:
                            dates = columns[2:]
                            grades = row[2:]
                            for d, g in zip(dates, grades):
                                if str(g).strip(): # агар баҳо дошта бошад
                                    grades_to_send.append({"Сана": d, "Фан": selected_sub, "Баҳо": g})
                            break
                            
                    if not grades_to_send:
                        grades_to_send = [{"Хабар": "Дар ин фан то ҳол ягон баҳо надорад."}]

                    message = {
                        "date": datetime.now().strftime("%d.%m.%Y %H:%M"),
                        "from_teacher": st.session_state.db["users"][st.session_state.current_user]["name"],
                        "to_parent": parent_log_input,
                        "student_name": s_name,
                        "grades": grades_to_send
                    }
                    st.session_state.db["messages"].append(message)
                    save_data()
                    st.success("Баҳоҳо бомуваффақият мустақиман ба аккаунти волидайн равон карда шуданд!")
                else:
                    st.error("Логини волидайн нодуруст аст!")

    elif teacher_page == "📹 Видео ба Волидайн":
        st.header("📹 Сабти видео ва ирсол ба волидайн")
        student_target = st.text_input("Логини волидайн барои фиристодан:")
        video_file = st.file_uploader("Видеоро интихоб кунед (mp4, mov, avi):", type=['mp4', 'mov', 'avi'])
        
        if st.button("🚀 Равон кардан"):
            if student_target in st.session_state.db["users"] and video_file is not None:
                # САБТИ ФАЙЛ ДАР ПАПКА БАРОИ КУШОДА ШУДАН
                file_path = os.path.join("videos", video_file.name)
                with open(file_path, "wb") as f:
                    f.write(video_file.getbuffer())

                st.session_state.db["videos"].append({
                    "target": student_target,
                    "date": datetime.now().strftime("%d.%m.%Y %H:%M"),
                    "teacher": st.session_state.db["users"][st.session_state.current_user]["name"],
                    "filename": video_file.name,
                    "filepath": file_path # Роҳи файл сабт мешавад
                })
                save_data()
                st.success(f"Видеои '{video_file.name}' ба кабинети волидайн фиристода шуд!")
            elif video_file is None:
                st.warning("Лутфан аввал видеоро бор кунед!")
            else:
                st.error("Логини волидайн ёфт нашуд!")
    
    elif teacher_page == "💬 Чат":
        messenger_ui()

# --- 4. КАБИНЕТИ ВОЛИДАЙН ---
def parent_cabinet():
    user_id = st.session_state.current_user
    user_data = st.session_state.db["users"][user_id]
    st.sidebar.title(f"👨‍👩‍👧 Волидайн: {user_data['name']}")
    p_page = st.sidebar.radio("Меню:", ["📩 Баҳоҳо ва Паёмҳо", "🎬 Видео-назорат", "💬 Чат"])

    if p_page == "📩 Баҳоҳо ва Паёмҳо":
        st.header("📩 Баҳоҳои равонкардаи Омӯзгорон")
        my_messages = [m for m in st.session_state.db.get("messages", []) if m.get("to_parent") == user_id]
        
        if my_messages:
            for idx, msg in enumerate(reversed(my_messages)):
                with st.expander(f"📅 {msg['date']} - Баҳоҳои {msg['student_name']} (аз {msg['from_teacher']})", expanded=(idx==0)):
                    st.table(msg['grades'])
        else:
            st.info("То ҳол ягон баҳо ё паём аз омӯзгорон наомадааст.")

    elif p_page == "🎬 Видео-назорат":
        st.header("🎬 Видеоҳои фиристодаи Омӯзгор")
        my_videos = [v for v in st.session_state.db.get("videos", []) if v["target"] == user_id]
        if my_videos:
            for v in reversed(my_videos):
                st.success(f"📅 Сана: {v['date']} | 👨‍🏫 Омӯзгор: {v['teacher']} | 📁 {v['filename']}")
                # КУШОДАНИ ВИДЕО
                if "filepath" in v and os.path.exists(v["filepath"]):
                    st.video(v["filepath"])
                else:
                    st.warning("Мутаассифона, файли ин видео дар сервер ёфт нашуд.")
        else:
            st.info("Ҳоло ягон видео наомадааст.")
            
    elif p_page == "💬 Чат":
        messenger_ui()

# --- 5. САҲИФАИ РЕГИСТРАТСИЯ ВА ВУРУД ---
def auth_page():
    st.markdown("<h1>🚀 Системаи Идоракунии Мактаб</h1>", unsafe_allow_html=True)
    
    col_menu1, col_menu2, col_menu3 = st.columns([1,2,1])
    with col_menu2:
        choice = st.selectbox("Амалро интихоб кунед:", ["Вуруд ба система", "Регистратсия"])

        if choice == "Регистратсия":
            st.subheader("📝 Сабти номи нав")
            name = st.text_input("👤 Ному Насаб:")
            user = st.text_input("🔑 Логин (як чизи осон нависед, мас: ali123):")
            pin = st.text_input("🔒 Рамз (Password):", type="password")
            role = st.selectbox("🎭 Нақши шумо дар система:", ["Хонанда", "Омӯзгор", "Волидайн"])
            
            if st.button("✅ Сабт шудан"):
                if user in st.session_state.db["users"]:
                    st.error("Чунин логин аллакай вуҷуд дорад! Дигар логин интихоб кунед.")
                elif name and user and pin:
                    st.session_state.db["users"][user] = {
                        "name": name, "role": role, "pin": pin, "diary_data": {} 
                    }
                    save_data()
                    st.success("Шумо муваффақона сабт шудед! Акнун аз қисмати 'Вуруд' ба система дароед.")
                else:
                    st.warning("Лутфан ҳамаи майдонҳоро пур кунед!")
        else:
            st.subheader("🚪 Даромад ба Кабинет")
            u_in = st.text_input("🔑 Логин:")
            p_in = st.text_input("🔒 Рамз:", type="password")
            if st.button("🚀 Даромадан"):
                if u_in in st.session_state.db["users"] and st.session_state.db["users"][u_in]['pin'] == p_in:
                    st.session_state.current_user = u_in
                    st.rerun()
                else:
                    st.error("❌ Логин ё рамз нодуруст аст!")

# --- 6. КАБИНЕТИ ХОНАНДА (РЎЗНОМАИ ШАХСӢ) ---
def main_app():
    user_id = st.session_state.current_user
    user_data = st.session_state.db["users"][user_id]
    
    if user_data['role'] == "Омӯзгор": teacher_cabinet()
    elif user_data['role'] == "Волидайн": parent_cabinet()
    else:
        st.sidebar.title(f"🎓 Хонанда: {user_data['name']}")
        page = st.sidebar.radio("Менюи Рӯзнома:", ["🏠 Муқова", "📚 Фанҳо ва Омӯзгорон", "📅 Ҷадвали Дарсҳо", "💬 Чат"])

        if "diary_data" not in user_data: user_data["diary_data"] = {}

        if page == "🏠 Муқова":
            st.header("🏠 Муқоваи Рӯзнома")
            school = st.text_input("🏫 Мактаб:", user_data.get('school', ''))
            grade = st.text_input("🔢 Синф:", user_data.get('grade', ''))
            if st.button("💾 Сабти Муқова"):
                user_data['school'] = school
                user_data['grade'] = grade
                save_data()
                st.success("Маълумоти муқова сабт шуд!")

        elif page == "📚 Фанҳо ва Омӯзгорон":
            st.header("📚 Рӯйхати фанҳо ва омӯзгорон")
            default_subjects = [{"Номи фан": "", "Насаб": "", "Телефон": ""} for _ in range(5)]
            current_subjects = user_data["diary_data"].get("subjects", default_subjects)
            
            df_subjects = pd.DataFrame(current_subjects)
            # hide_index илова шуд
            edited_sub = st.data_editor(df_subjects, num_rows="dynamic", key="sub_table", use_container_width=True, hide_index=True)
            
            if st.button("💾 Сабти Фанҳо"):
                user_data["diary_data"]["subjects"] = edited_sub.to_dict('records')
                save_data()
                st.success("Рӯйхати фанҳо сабт шуд!")

        elif page == "📅 Ҷадвали Дарсҳо":
            st.header("📅 Пур кардани Ҷадвали дарсӣ")
            days = ["Душанбе", "Сешанбе", "Чоршанбе", "Панҷшанбе", "Ҷумъа", "Шанбе"]
            
            selected_day = st.selectbox("Рӯзро интихоб кунед:", days)
            
            default_day = [{"№": i+1, "Фан": "", "Вазифаи хонагӣ": ""} for i in range(7)]
            current_day_data = user_data["diary_data"].get(selected_day, default_day)
            
            df_day = pd.DataFrame(current_day_data)
            # hide_index илова шуд - рақамгузории дубора нест мешавад
            edited_day = st.data_editor(df_day, key=f"edit_{selected_day}", use_container_width=True, hide_index=True)
            
            if st.button(f"💾 Сабти дарсҳои {selected_day}"):
                user_data["diary_data"][selected_day] = edited_day.to_dict('records')
                save_data()
                st.success(f"Ҷадвали рӯзи {selected_day} сабт шуд!")
                
        elif page == "💬 Чат":
            messenger_ui()

    st.sidebar.markdown("---")
    if st.sidebar.button("🚪 Баромадан аз аккаунт"):
        st.session_state.current_user = None
        st.rerun()

if st.session_state.current_user is None:
    auth_page()
else:
    main_app()
