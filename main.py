import time
import pyautogui
import streamlit as st
import pandas as pd
import pywhatkit as kit

# Page setup
st.set_page_config(page_title="WhatsApp Automation System")

st.title("📱 WhatsApp Automation System")

# 🔽 Task selection
task = st.selectbox("Select Task", [
    "Announcements & Notifications",
    "Attendance Alerts",
    "Homework & Assignments",
    "Results & Progress Reports",
    "Fee Reminders"
])

# File upload
upload = st.file_uploader("Upload Excel or CSV file", type=["xlsx", "csv"])

# Common inputs
portfolio = st.text_input("Enter Link (optional)", "")
delay = st.number_input("Delay between messages (seconds)", min_value=5, value=15)
school_name = st.text_input("School Name", "Mayfield School")

# 🧠 Custom message only for selected tasks
customMessage = ""

if task in [
    "Announcements & Notifications",
    "Attendance Alerts",
    "Homework & Assignments"
]:
    customMessage = st.text_area(
        "✏️ Enter Custom Message",
        "Type your message here..."
    )

# 🧠 Message generator function
def generate_message(row, task):
    name = str(row.get("Name", "Student"))
    marks = row.get("Marks", "N/A")

    footer = f"\n\nRegards,\n{school_name}"

    # Custom message tasks
    if task in [
        "Announcements & Notifications",
        "Attendance Alerts",
        "Homework & Assignments"
    ]:
        return f"{customMessage}\n{portfolio}{footer}"

    # Auto-generated messages
    elif task == "Results & Progress Reports":
        return f"Dear Parent,\n{name} scored {marks}% in recent test.{footer}"

    elif task == "Fee Reminders":
        return f"Dear Parent,\nFee payment is due. Kindly pay before deadline.{footer}"

    else:
        return f"Message not defined{footer}"


# 📂 File processing
if upload is not None:

    # Read file
    if upload.name.endswith(".csv"):
        df = pd.read_csv(upload)
    else:
        df = pd.read_excel(upload)

    st.success("✅ Contacts uploaded successfully")

    # Ensure Send column exists
    df["Send"] = df.get("Send", False)

    # Editable table with checkbox
    edited_df = st.data_editor(df, use_container_width=True)

    # 🚀 Send button
    if st.button("🚀 Send Messages"):

        progress = st.progress(0)
        total = len(edited_df)
        sent_count = 0

        for index, row in edited_df.iterrows():
            try:
                # ✅ Checkbox validation
                if not row["Send"]:
                    continue

                phone = str(row.get("Phone", "")).strip()
                if not phone:
                    continue

                phoneNumber = f"+92{phone}"

                # 🧠 Generate message
                message = generate_message(row, task)

                # 📤 Send WhatsApp message
                kit.sendwhatmsg_instantly(
                    phoneNumber,
                    message,
                    wait_time=20,
                    tab_close=True
                )

                time.sleep(5)
                pyautogui.press("enter")

                st.write(f"✅ Sent to {phoneNumber}")
                sent_count += 1

                time.sleep(delay)
                progress.progress((index + 1) / total)

            except Exception as e:
                st.error(f"❌ Failed for {row.get('Phone', 'Unknown')}: {e}")

        st.success(f"🎉 Done! Messages sent to {sent_count} students.")