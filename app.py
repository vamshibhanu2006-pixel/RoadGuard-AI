import streamlit as st
from ultralytics import YOLO
from PIL import Image
from pathlib import Path
import sqlite3
import hashlib


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="RoadGuard-AI",
    page_icon="🛣️",
    layout="wide"
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    .main-title {
        font-size: 42px;
        font-weight: 800;
        text-align: center;
        margin-bottom: 5px;
    }

    .main-subtitle {
        text-align: center;
        font-size: 18px;
        color: #94a3b8;
        margin-bottom: 35px;
    }

    .login-title {
        text-align: center;
        font-size: 38px;
        font-weight: 800;
        margin-top: 50px;
    }

    .login-subtitle {
        text-align: center;
        color: #94a3b8;
        margin-bottom: 30px;
    }

    .footer {
        text-align: center;
        color: #64748b;
        margin-top: 45px;
        padding: 20px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# MODEL PATH
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = (
    BASE_DIR
    / "runs"
    / "detect"
    / "roadguard_final"
    / "weights"
    / "best.pt"
)



# ============================================================
# USER DATABASE
# ============================================================

DB_PATH = BASE_DIR / "roadguard_users.db"

def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def init_database():
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password_hash TEXT NOT NULL
        )
    """)
    connection.commit()
    connection.close()

def register_user(username, password):
    username = username.strip().lower()

    if not username or not password:
        return False, "Username/email and password are required."

    if len(password) < 4:
        return False, "Password must contain at least 4 characters."

    if username == "admin":
        return False, "This username is reserved."

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, hash_password(password))
        )
        connection.commit()
        return True, "Account created successfully. You can now log in."
    except sqlite3.IntegrityError:
        return False, "An account with this username/email already exists."
    finally:
        connection.close()

def verify_user(username, password):
    username = username.strip().lower()

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()
    cursor.execute(
        "SELECT password_hash FROM users WHERE username = ?",
        (username,)
    )
    row = cursor.fetchone()
    connection.close()

    if row and row[0] == hash_password(password):
        return True

    return False

def get_user_count():
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM users")
    count = cursor.fetchone()[0]
    connection.close()
    return count

def get_registered_users():
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()
    cursor.execute("SELECT username FROM users ORDER BY username")
    rows = cursor.fetchall()
    connection.close()
    return [row[0] for row in rows]

init_database()


# ============================================================
# LOAD MODEL
# ============================================================

@st.cache_resource
def load_model():

    if not MODEL_PATH.exists():
        return None

    return YOLO(str(MODEL_PATH))


model = load_model()


# ============================================================
# SESSION STATE
# ============================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "role" not in st.session_state:
    st.session_state.role = ""

if "pothole_count" not in st.session_state:
    st.session_state.pothole_count = 0

if "total_detections" not in st.session_state:
    st.session_state.total_detections = 0

if "images_checked" not in st.session_state:
    st.session_state.images_checked = 0

if "auth_mode" not in st.session_state:
    st.session_state.auth_mode = "login"
# ============================================================
# LOGIN / SIGN UP
# ============================================================

import json
import os

USERS_FILE = "users.json"


def load_users():
    """Load users from users.json."""
    default_users = {
        "admin": {
            "password": "admin123",
            "role": "admin"
        },
        "user": {
            "password": "1234",
            "role": "user"
        }
    }

    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w", encoding="utf-8") as file:
            json.dump(default_users, file, indent=4)

        return default_users

    try:
        with open(USERS_FILE, "r", encoding="utf-8") as file:
            users = json.load(file)

        # Make sure the required demo accounts always exist
        if "admin" not in users:
            users["admin"] = {
                "password": "admin123",
                "role": "admin"
            }

        if "user" not in users:
            users["user"] = {
                "password": "1234",
                "role": "user"
            }

        return users

    except (json.JSONDecodeError, OSError):
        return default_users


def save_users(users):
    """Save users to users.json."""
    with open(USERS_FILE, "w", encoding="utf-8") as file:
        json.dump(users, file, indent=4)


# Load registered users
users = load_users()


# ============================================================
# LOGIN PAGE
# ============================================================

if not st.session_state.logged_in:

    st.markdown(
        '<div class="login-title">🛣️ RoadGuard-AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="login-subtitle">'
        'AI-Powered Road Safety & Pothole Detection'
        '</div>',
        unsafe_allow_html=True
    )

    left, center, right = st.columns([1, 2, 1])

    with center:

        login_tab, signup_tab = st.tabs(
            ["🔐 Login", "📝 Sign Up"]
        )

        # ====================================================
        # LOGIN
        # ====================================================

        with login_tab:

            st.info("🔐 Sign in to RoadGuard-AI")

            login_username = st.text_input(
                "Username or Email",
                placeholder="Enter username or email",
                key="login_username"
            )

            login_password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password",
                key="login_password"
            )

            login_clicked = st.button(
                "🚀 Login",
                use_container_width=True,
                key="login_button"
            )

            if login_clicked:

                username_clean = login_username.strip().lower()

                if not username_clean:

                    st.error(
                        "❌ Please enter your username or email."
                    )

                elif not login_password:

                    st.error(
                        "❌ Please enter your password."
                    )

                elif (
                    username_clean in users
                    and
                    users[username_clean]["password"] == login_password
                ):

                    # Successful login
                    st.session_state.logged_in = True
                    st.session_state.username = username_clean
                    st.session_state.role = users[username_clean]["role"]

                    st.success("✅ Login successful!")

                    st.rerun()

                else:

                    st.error(
                        "❌ Invalid username/email or password."
                    )

        # ====================================================
        # SIGN UP
        # ====================================================

        with signup_tab:

            st.info("📝 Create your RoadGuard-AI account")

            new_username = st.text_input(
                "Username or Email",
                placeholder="Example: vamshi123 or example@gmail.com",
                key="signup_username"
            )

            new_password = st.text_input(
                "Create Password",
                type="password",
                placeholder="Enter a password",
                key="signup_password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                placeholder="Re-enter your password",
                key="signup_confirm"
            )

            signup_clicked = st.button(
                "📝 Create Account",
                use_container_width=True,
                key="signup_button"
            )

            if signup_clicked:

                username_clean = new_username.strip().lower()

                if not username_clean:

                    st.error(
                        "❌ Please enter a username or email."
                    )

                elif len(username_clean) < 3:

                    st.error(
                        "❌ Username must contain at least 3 characters."
                    )

                elif not new_password:

                    st.error(
                        "❌ Please create a password."
                    )

                elif len(new_password) < 4:

                    st.error(
                        "❌ Password must contain at least 4 characters."
                    )

                elif new_password != confirm_password:

                    st.error(
                        "❌ Passwords do not match."
                    )

                elif username_clean in users:

                    st.error(
                        "❌ This username/email already exists. "
                        "Please choose another or login."
                    )

                else:

                    users[username_clean] = {
                         "password": new_password,
                          "role": "user"
                 }

                save_users(users)

                # Automatically log the new user in
                st.session_state.logged_in = True
                st.session_state.username = username_clean
                st.session_state.role = "user"

                st.success("🎉 Account created successfully!")

                st.rerun()


    st.markdown(
        '<div class="footer">'
        'RoadGuard-AI • AI-Powered Road Safety<br>'
        'Built and developed by <strong>Vamshi</strong>'
        '</div>',
        unsafe_allow_html=True
    )

    st.stop()   
# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown("## 🛣️ RoadGuard-AI")

    st.caption("AI-Powered Road Safety")

    st.divider()

    st.markdown("### 🧭 Navigation")

    navigation = [
        "🏠 Dashboard",
        "🔎 Pothole Detection"
    ]

    if st.session_state.role == "admin":
        navigation.append("👨‍💼 Admin Dashboard")

    navigation.append("ℹ️ About")

    page = st.radio(
        "Navigation",
        navigation,
        label_visibility="collapsed"
    )

    st.divider()

    if st.session_state.role == "admin":

        st.success(
            "👨‍💼 Administrator"
        )

    else:

        st.info(
            "👤 Normal User"
        )

    st.write(
        f"**{st.session_state.username}**"
    )

    if st.button(
        "🚪 Logout",
        use_container_width=True
    ):

        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.role = ""

        st.rerun()


# ============================================================
# DASHBOARD
# ============================================================

if page == "🏠 Dashboard":

    st.markdown(
        '<div class="main-title">🛣️ RoadGuard-AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="main-subtitle">'
        'Intelligent road inspection using AI and computer vision'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    # MODEL STATUS

    if model is not None:

        model_status = "🟢 Ready"

    else:

        model_status = "🔴 Not Found"

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric(
            "🚧 Detection",
            "Pothole"
        )

    with c2:
        st.metric(
            "🤖 Model",
            "YOLO"
        )

    with c3:
        st.metric(
            "📷 Input",
            "Road Image"
        )

    with c4:
        st.metric(
            "⚙️ Model Status",
            model_status
        )

    st.divider()

    st.subheader("🚀 How RoadGuard-AI Works")

    a, b, c = st.columns(3)

    with a:

        st.success(
            """
            ### 📷 1. Upload

            Upload a road image from a camera,
            mobile phone, or inspection system.
            """
        )

    with b:

        st.info(
            """
            ### 🤖 2. Analyze

            The trained YOLO model analyzes
            the road image automatically.
            """
        )

    with c:

        st.warning(
            """
            ### 🚧 3. Detect

            Potholes are identified with
            bounding boxes and confidence scores.
            """
        )

    st.divider()

    st.info(
        "💡 Select **🔎 Pothole Detection** from the sidebar "
        "to analyze a road image."
    )


# ============================================================
# POTHOLE DETECTION
# ============================================================

elif page == "🔎 Pothole Detection":

    st.title("🔎 Pothole Detection")

    st.write(
        "Upload a road image and let RoadGuard-AI "
        "analyze it using the trained YOLO model."
    )

    st.divider()

    # MODEL CHECK

    if model is None:

        st.error(
            "❌ Trained YOLO model was not found."
        )

        st.write("Expected location:")

        st.code(
            str(MODEL_PATH)
        )

        st.stop()

    # UPLOAD

    uploaded_file = st.file_uploader(
        "📷 Upload a road image",
        type=["jpg", "jpeg", "png"]
    )

    if uploaded_file is not None:

        try:

            # OPEN IMAGE

            image = Image.open(
                uploaded_file
            ).convert("RGB")

            st.subheader(
                "📷 Uploaded Road Image"
            )

            st.image(
                image,
                caption="Original Road Image",
                width=700
            )

            st.divider()

            # DETECT BUTTON

            detect_clicked = st.button(
                "🔍 Detect Potholes",
                use_container_width=True
            )

            if detect_clicked:

                with st.spinner(
                    "🤖 AI is analyzing the road..."
                ):

                    results = model.predict(
                        source=image,
                        conf=0.25,
                        verbose=False
                    )

                result = results[0]

                result_image = result.plot()

                total_detections = len(
                    result.boxes
                )

                pothole_count = total_detections

                # CLASS DETECTION

                if total_detections > 0:

                    try:

                        class_names = result.names

                        pothole_indices = []

                        for class_id, class_name in class_names.items():

                            if "pothole" in str(
                                class_name
                            ).lower():

                                pothole_indices.append(
                                    class_id
                                )

                        if pothole_indices:

                            pothole_count = 0

                            for box_class in result.boxes.cls:

                                class_id = int(
                                    box_class.item()
                                )

                                if class_id in pothole_indices:

                                    pothole_count += 1

                    except Exception:

                        pothole_count = total_detections

                # CONFIDENCE

                highest_confidence = 0.0

                if total_detections > 0:

                    try:

                        highest_confidence = float(
                            result.boxes.conf.max().item()
                        )

                    except Exception:

                        highest_confidence = 0.0

                confidence_percentage = (
                    highest_confidence * 100
                )

                # SAVE STATISTICS

                st.session_state.pothole_count = pothole_count

                st.session_state.total_detections = (
                    total_detections
                )

                st.session_state.images_checked += 1

                # RESULT IMAGE

                st.subheader(
                    "🔎 Detection Result"
                )

                st.image(
                    result_image,
                    caption="RoadGuard-AI Detection",
                    width=700
                )

                # RESULT

                if pothole_count > 0:

                    st.error(
                        f"🚧 {pothole_count} pothole(s) detected."
                    )

                else:

                    st.success(
                        "✅ No potholes detected."
                    )

                st.divider()

                # STATISTICS

                st.subheader(
                    "📊 Detection Summary"
                )

                c1, c2, c3, c4 = st.columns(4)

                with c1:

                    st.metric(
                        "🚧 Potholes",
                        pothole_count
                    )

                with c2:

                    st.metric(
                        "🎯 Detections",
                        total_detections
                    )

                with c3:

                    st.metric(
                        "📊 Confidence",
                        f"{confidence_percentage:.1f}%"
                    )

                with c4:

                    if pothole_count == 0:

                        status = "🟢 Safe"

                    elif pothole_count <= 2:

                        status = "🟡 Attention"

                    else:

                        status = "🔴 Hazard"

                    st.metric(
                        "🛡️ Status",
                        status
                    )

                # INFORMATION

                with st.expander(
                    "🔧 Model Information"
                ):

                    st.write(
                        f"**Model:** `{MODEL_PATH.name}`"
                    )

                    st.write(
                        "**Confidence Threshold:** `0.25`"
                    )

                    st.write(
                        f"**Total Detections:** `{total_detections}`"
                    )

                    st.write(
                        f"**Potholes:** `{pothole_count}`"
                    )


        except Exception as error:

            st.error(
                "❌ Unable to process the image."
            )

            st.exception(error)

    else:

        st.info(
            "📷 Upload a JPG, JPEG, or PNG road image."
        )


# ============================================================
# ADMIN DASHBOARD
# ============================================================

elif page == "👨‍💼 Admin Dashboard":

    st.title("👨‍💼 Admin Dashboard")

    st.write(
        "RoadGuard-AI system administration and monitoring."
    )

    st.divider()

    # --------------------------------------------------------
    # ADMIN OVERVIEW
    # --------------------------------------------------------

    st.subheader(
        "📊 System Overview"
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        st.metric(
            "👥 Users",
            get_user_count() + 2
        )

    with c2:

        st.metric(
            "📷 Images Checked",
            st.session_state.images_checked
        )

    with c3:

        st.metric(
            "🚧 Last Potholes",
            st.session_state.pothole_count
        )

    with c4:

        st.metric(
            "🤖 Model",
            "Online" if model else "Offline"
        )

    st.divider()

    # --------------------------------------------------------
    # MODEL STATUS
    # --------------------------------------------------------

    st.subheader(
        "🤖 AI Model Status"
    )

    if model is not None:

        st.success(
            "🟢 YOLO model is loaded and ready."
        )

    else:

        st.error(
            "🔴 YOLO model is unavailable."
        )

    st.write(
        "**Model file:**"
    )

    st.code(
        str(MODEL_PATH)
    )

    st.divider()

    # --------------------------------------------------------
    # USERS
    # --------------------------------------------------------

    st.subheader(
        "👥 User Management"
    )

    registered_users = get_registered_users()

    usernames = ["admin", "user"] + registered_users
    roles = ["Administrator", "User"] + ["User"] * len(registered_users)
    statuses = ["🟢 Active"] * len(usernames)

    users_data = {
        "Username": usernames,
        "Role": roles,
        "Status": statuses
    }

    st.table(users_data)

    st.divider()

    # --------------------------------------------------------
    # SYSTEM INFORMATION
    # --------------------------------------------------------

    st.subheader(
        "⚙️ System Information"
    )

    info1, info2 = st.columns(2)

    with info1:

        st.info(
            """
            **Application**

            RoadGuard-AI

            **Purpose**

            AI-powered pothole detection

            **Input**

            JPG / JPEG / PNG
            """
        )

    with info2:

        st.info(
            """
            **AI Technology**

            YOLO Object Detection

            **Framework**

            Ultralytics

            **Interface**

            Streamlit
            """
        )

    st.divider()

    st.success(
        "🛡️ Administrator access is active."
    )


# ============================================================
# ABOUT
# ============================================================

elif page == "ℹ️ About":

    st.title(
        "ℹ️ About RoadGuard-AI"
    )

    st.write(
        """
        **RoadGuard-AI** is an AI-powered road safety
        application designed to detect potholes from
        road images.
        """
    )

    st.divider()

    st.subheader(
        "🤖 Technology"
    )

    st.write(
        """
        - YOLO object detection
        - Computer Vision
        - Python
        - Streamlit
        - Ultralytics
        - PIL
        """
    )

    st.subheader(
        "🚧 How It Works"
    )

    st.write(
        """
        **1. Upload**

        Upload a road image.

        **2. Analyze**

        The trained YOLO model processes the image.

        **3. Detect**

        Potholes are identified using bounding boxes.

        **4. Report**

        The application displays detection count
        and confidence information.
        """
    )

    st.success(
        "🛣️ RoadGuard-AI — AI-Powered Road Safety"
    )

    st.caption(
        "Built and developed by Vamshi"
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    '<div class="footer">'
    'RoadGuard-AI • AI-Powered Road Safety<br>'
    'Built and developed by <strong>Vamshi</strong>'
    '</div>',
    unsafe_allow_html=True
)