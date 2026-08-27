import streamlit as st
import pandas as pd
from datetime import datetime, date

# =============================================================================
# 1. การตั้งค่าหน้าเว็บ
# =============================================================================
st.set_page_config(
    page_title="EduSmart - ระบบบันทึกการบ้าน & คอร์สเรียน",
    page_icon="📚",
    layout="wide"
)

# =============================================================================
# 2. ฐานข้อมูลจำลอง (Session State)
# =============================================================================
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user' not in st.session_state:
    st.session_state.user = ""

# รายการบ้าน (เริ่มต้นเป็นลิสต์ว่าง ไม่มีข้อมูลตัวอย่าง)
if 'homeworks' not in st.session_state:
    st.session_state.homeworks = []

# ข้อมูลคะแนนแบบทดสอบรายวิชา
if 'quiz_scores' not in st.session_state:
    st.session_state.quiz_scores = {}

# ข้อมูลการแชท
if 'messages' not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "สวัสดีครับ มีข้อสงสัยเรื่องการบ้านหรือเนื้อหาวิชาไหน สอบถามพี่ติวเตอร์แอดมินได้เลยนะครับ!"}
    ]

# =============================================================================
# 3. หน้าเข้าสู่ระบบ (Login Page)
# =============================================================================
def login_page():
    st.markdown("<h1 style='text-align: center;'>🔒 เข้าสู่ระบบ EduSmart</h1>", unsafe_allow_html=True)
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.form("login_form"):
            username = st.text_input("ชื่อผู้ใช้งาน (Username)")
            password = st.text_input("รหัสผ่าน (Password)", type="password")
            submit_button = st.form_submit_button("เข้าสู่ระบบ")
            
            if submit_button:
                if username == "student" and password == "1234":
                    st.session_state.logged_in = True
                    st.session_state.user = username
                    st.success("เข้าสู่ระบบสำเร็จ!")
                    st.rerun()
                else:
                    st.error("ชื่อผู้ใช้งานหรือรหัสผ่านไม่ถูกต้อง! (ใช้ student / 1234)")

# =============================================================================
# 4. หน้าแอปพลิเคชันหลัก
# =============================================================================
def main_app():
    st.sidebar.title(f"👤 สวัสดี, {st.session_state.user}")
    
    if st.sidebar.button("🚪 ออกจากระบบ"):
        st.session_state.logged_in = False
        st.session_state.user = ""
        st.rerun()
        
    st.sidebar.markdown("---")
    st.sidebar.title("📌 เมนูหลัก")
    menu = st.sidebar.radio(
        "เลือกหน้าต่างที่ต้องการ:",
        [
            "🏠 หน้าแรก & แจ้งเตือน", 
            "📝 บันทึกการบ้าน", 
            "📖 คอร์สเรียนเสริม & สรุป", 
            "💬 ถามพี่ติวเตอร์ (Admin)", 
            "✏️ แบบฝึกหัด & วิเคราะห์จุดอ่อน"
        ]
    )

    # --- 1. หน้าแรก & แจ้งเตือน ---
    if menu == "🏠 หน้าแรก & แจ้งเตือน":
        st.title("🏠 แดชบอร์ดภาพรวม & แจ้งเตือนกำหนดส่ง")
        st.markdown("---")
        
        today = date.today()
        urgent_tasks = [hw for hw in st.session_state.homeworks if (hw['due_date'] - today).days <= 3 and hw['status'] != "เสร็จแล้ว"]
        
        col1, col2, col3 = st.columns(3)
        col1.metric("การบ้านทั้งหมด", len(st.session_state.homeworks))
        col2.metric("งานเร่งด่วน (ส่งใน 3 วัน)", len(urgent_tasks))
        col3.metric("สถานะระบบ", "พร้อมใช้งาน 🟢")
        
        st.subheader("🔔 แจ้งเตือนกำหนดส่งการบ้าน")
        if urgent_tasks:
            for task in urgent_tasks:
                days_left = (task['due_date'] - today).days
                if days_left < 0:
                    st.error(f"🚨 **{task['subject']}**: {task['title']} (เลยกำหนดส่งมา {abs(days_left)} วันแล้ว!)")
                else:
                    st.warning(f"⏰ **{task['subject']}**: {task['title']} (เหลือเวลาอีก {days_left} วัน - กำหนดส่ง {task['due_date']})")
        else:
            st.success("🎉 ไม่มีรายการบ้านค้างส่งในขณะนี้!")

    # --- 2. บันทึกการบ้าน (ไม่มีตัวอย่าง) ---
    elif menu == "📝 บันทึกการบ้าน":
        st.title("📝 บันทึกและจัดการการบ้าน")
        
        with st.form("add_hw_form", clear_on_submit=True):
            st.subheader("➕ เพิ่มการบ้านใหม่")
            col_a, col_b = st.columns(2)
            subject = col_a.text_input("ชื่อวิชา")
            title = col_b.text_input("รายละเอียดการบ้าน/งาน")
            due_date = st.date_input("กำหนดส่ง", min_value=date.today())
            submit = st.form_submit_button("บันทึกการบ้าน")
            
            if submit:
                if subject and title:
                    st.session_state.homeworks.append({
                        "subject": subject,
                        "title": title,
                        "due_date": due_date,
                        "status": "ยังไม่เสร็จ"
                    })
                    st.success("บันทึกการบ้านเรียบร้อยแล้ว!")
                    st.rerun()
                else:
                    st.warning("กรุณากรอกชื่อวิชาและรายละเอียดการบ้านให้ครบถ้วน")

        st.subheader("📋 รายการการบ้านของคุณ")
        if st.session_state.homeworks:
            df_hw = pd.DataFrame(st.session_state.homeworks)
            st.dataframe(df_hw, use_container_width=True)
        else:
            st.info("ยังไม่มีข้อมูลการบ้าน กดเพิ่มการบ้านด้านบนได้เลย!")

    # --- 3. คอร์สเรียนเสริม (คลิป เซต และ ตรรกศาสตร์ ม.4) ---
    elif menu == "📖 คอร์สเรียนเสริม & สรุป":
        st.title("📖 คอร์สเรียนเสริม คณิตศาสตร์ ม.4")
        
        tab1, tab2 = st.tabs(["🎥 คอร์สเรียนวิดีโอ", "📄 เอกสารสรุปเนื้อหา"])
        
        with tab1:
            col_v1, col_v2 = st.columns(2)
            with col_v1:
                st.markdown("### 📐 คณิตศาสตร์ ม.4: เรื่อง เซต")
                st.video("https://www.youtube.com/watch?v=coD-mI_FffY")
                st.caption("คลิปติวสรุปเนื้อหาเรื่อง เซต ม.4")
            with col_v2:
                st.markdown("### 🧠 คณิตศาสตร์ ม.4: เรื่อง ตรรกศาสตร์")
                st.video("https://www.youtube.com/watch?v=34d-H2u_Skg")
                st.caption("คลิปติวสรุปเนื้อหาเรื่อง ตรรกศาสตร์ ม.4")
                
        with tab2:
            st.subheader("สรุปเนื้อหาสำคัญ")
            st.download_button(
                label="📥 ดาวน์โหลดสรุปสูตรคณิตศาสตร์ ม.4 (PDF)",
                data="ไฟล์สรุปสูตร เซต และ ตรรกศาสตร์ ม.4...",
                file_name="math_m4_summary.txt"
            )

    # --- 4. ถามพี่ติวเตอร์ ---
    elif menu == "💬 ถามพี่ติวเตอร์ (Admin)":
        st.title("💬 แชทสอบถามพี่ติวเตอร์ประจำการ")
        
        for msg in st.session_state.messages:
            st.chat_message(msg["role"]).write(msg["content"])

        if user_input := st.chat_input("พิมพ์คำถามของคุณที่นี่..."):
            st.session_state.messages.append({"role": "user", "content": user_input})
            st.chat_message("user").write(user_input)
            
            reply = f"พี่ติวเตอร์ได้รับคำถามเรื่อง '{user_input}' แล้วครับ! จะรีบมาตรวจและตอบกลับให้นะครับ"
            st.session_state.messages.append({"role": "assistant", "content": reply})
            st.chat_message("assistant").write(reply)

    # --- 5. แบบฝึกหัด 7 วิชา & วิเคราะห์จุดอ่อน ---
    elif menu == "✏️ แบบฝึกหัด & วิเคราะห์จุดอ่อน":
        st.title("✏️ แบบฝึกหัด 7 วิชาหลัก")
        
        selected_subject = st.selectbox(
            "📌 เลือกวิชาที่ต้องการทำแบบทดสอบ:",
            ["คณิตศาสตร์", "ภาษาอังกฤษ", "ภาษาไทย", "สังคมศึกษา", "เคมี", "ชีววิทยา", "ฟิสิกส์"]
        )
        
        st.markdown("---")
        st.subheader(f"🧪 แบบทดสอบวิชา: {selected_subject} (2 ข้อ)")
        
        # คลังข้อสอบ 7 วิชา (แก้ไขจุดที่ผิดแล้ว)
        quizzes = {
            "คณิตศาสตร์": [
                {"q": "ข้อ 1: เซตของจำนวนเต็มบวกที่น้อยกว่า 5 คือข้อใด?", "opts": ["{1, 2, 3, 4}", "{0, 1, 2, 3, 4}", "{1, 2, 3, 4, 5}"], "ans": "{1, 2, 3, 4}"},
                {"q": "ข้อ 2: ประพจน์ '2 เป็นจำนวนคู่ และ 3 เป็นจำนวนคี่' มีค่าความจริงเป็นอย่างไร?", "opts": ["จริง", "เท็จ"], "ans": "จริง"}
            ],
            "ภาษาอังกฤษ": [
                {"q": "ข้อ 1: She ___ to school every day.", "opts": ["go", "goes", "gone"], "ans": "goes"},
                {"q": "ข้อ 2: Which word is a noun?", "opts": ["Quickly", "Happiness", "Beautiful"], "ans": "Happiness"}
            ],
            "ภาษาไทย": [
                {"q": "ข้อ 1: คำว่า 'ครู' จัดเป็นคำชนิดใด?", "opts": ["คำนาม", "คำสรรพนาม", "คำกริยา"], "ans": "คำนาม"},
                {"q": "ข้อ 2: ข้อใดเป็นคำลักษณนามของ 'ช้างบ้าน'?", "opts": ["ตัว", "เชือก", "ช้าง"], "ans": "เชือก"}
            ],
            "สังคมศึกษา": [
                {"q": "ข้อ 1: แม่น้ำสายที่ยาวที่สุดในประเทศไทยคือแม่น้ำใด?", "opts": ["แม่น้ำเจ้าพระยา", "แม่น้ำชี", "แม่น้ำมูล"], "ans": "แม่น้ำชี"},
                {"q": "ข้อ 2: หลักธรรมที่เป็นหัวใจของพระพุทธศาสนาคืออะไร?", "opts": ["โอวาทปาติโมกข์", "อริยสัจ 4", "อิทธิบาท 4"], "ans": "โอวาทปาติโมกข์"}
            ],
            "เคมี": [
                {"q": "ข้อ 1: สัญลักษณ์ทางเคมีของทองคำคืออะไร?", "opts": ["Ag", "Au", "Fe"], "ans": "Au"},
                {"q": "ข้อ 2: น้ำ (H2O) มีพันธะเคมีแบบใด?", "opts": ["พันธะโคเวเลนต์", "พันธะไอออนิก", "พันธะโลหะ"], "ans": "พันธะโคเวเลนต์"}
            ],
            "ชีววิทยา": [
                {"q": "ข้อ 1: ออร์แกเนลล์ใดทำหน้าที่เปรียบเสมือนโรงงานไฟฟ้าของเซลล์?", "opts": ["ไมโทคอนเดรีย", "ไรโบโซม", "กอลจิบอดี"], "ans": "ไมโทคอนเดรีย"},
                {"q": "ข้อ 2: ข้อใดคือสารกระตุ้นการเจริญเติบโตของพืช?", "opts": ["ออกซิน", "อินซูลิน", "ฮีโมโกลบิน"], "ans": "ออกซิน"}
            ],
            "ฟิสิกส์": [
                {"q": "ข้อ 1: หน่วยของแรงตามระบบ SI คืออะไร?", "opts": ["นิวตัน (N)", "จูล (J)", "วัตต์ (W)"], "ans": "นิวตัน (N)"},
                # ได้แก้ไขโดยเพิ่ม "opts": หน้า List ของคำตอบเรียบร้อยแล้ว
                {"q": "ข้อ 2: สูตรการหาความเร็ว (v) คือข้อใด?", "opts": ["v = s / t", "v = s * t", "v = m * a"], "ans": "v = s / t"}
            ]
        }

        # ฟอร์มทำแบบฝึกหัด
        with st.form(key=f"quiz_form_{selected_subject}"):
            current_quiz = quizzes[selected_subject]
            user_ans1 = st.radio(current_quiz[0]["q"], current_quiz[0]["opts"])
            user_ans2 = st.radio(current_quiz[1]["q"], current_quiz[1]["opts"])
            
            submit_quiz = st.form_submit_button("ส่งคำตอบและเช็กคะแนน")
            
            if submit_quiz:
                score = 0
                if user_ans1 == current_quiz[0]["ans"]: score += 1
                if user_ans2 == current_quiz[1]["ans"]: score += 1
                
                # แปลงคะแนนเป็นเปอร์เซ็นต์และบันทึก
                pct_score = (score / 2) * 100
                st.session_state.quiz_scores[selected_subject] = pct_score
                st.success(f"คุณทำแบบฝึกหัดวิชา {selected_subject} ได้ {score}/2 คะแนน ({pct_score:.0f}%)")

        # --- แสดงกราฟวิเคราะห์จุดอ่อน (แสดงผลเมื่อมีการส่งทำข้อสอบแล้วเท่านั้น) ---
        if st.session_state.quiz_scores:
            st.markdown("---")
            st.subheader("📊 ระบบวิเคราะห์จุดอ่อนรายวิชา (ประมวลผลจากแบบฝึกหัดที่คุณทำ)")
            
            df_score = pd.DataFrame(list(st.session_state.quiz_scores.items()), columns=['วิชา', 'คะแนน (%)'])
            st.bar_chart(df_score.set_index("วิชา"))
            
            weakest = df_score.loc[df_score['คะแนน (%)'].idxmin()]
            st.warning(f"⚠️ **บทวิเคราะห์:** วิชาที่คุณได้คะแนนน้อยที่สุดในขณะนี้คือ **{weakest['วิชา']}** ({weakest['คะแนน (%)']:.0f}%) แนะนำให้กลับไปทบทวนเนื้อหาเพิ่มเติมครับ")
        else:
            st.info("💡 กราฟและบทวิเคราะห์จุดอ่อนจะแสดงขึ้นมาหลังจากที่คุณกดส่งคำตอบทำแบบทดสอบอย่างน้อย 1 วิชาเรียบร้อยแล้วครับ")

# =============================================================================
# 5. ตัวสลับหน้าเข้าใช้งาน
# =============================================================================
if not st.session_state.logged_in:
    login_page()
else:
    main_app()
