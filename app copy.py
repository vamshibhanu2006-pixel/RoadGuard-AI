import streamlit as st
from ultralytics import YOLO
from PIL import Image
from pathlib import Path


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

    /* Main page */
    .main {
        background-color: #0b1120;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #111827;
    }

    /* Main title */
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

    /* Login */
    .login-title {
        text-align: center;
        font-size: 36px;
        font-weight: 800;
        margin-top: 50px;
    }

    .login-subtitle {
        text-align: center;
        color: #94a3b8;
        margin-bottom: 30px;
    }

    /* Footer */
    .footer {
        text-align: center;
        color: #64748b;
        margin-top: 40px;
        padding: 20px;
    }

    /* Information boxes */
    .info-box {
        padding: 20px;
        border-radius: 15px;
        background: linear-gradient(
            135deg,
            #172554,
            #0f766e
        );
        color: white;
        margin-bottom: 20px;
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
# LOAD YOLO MODEL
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

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"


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

    # Center login box
    left, center, right = st.columns([1, 2, 1])

    with center:

        st.info("🔐 Sign in to access RoadGuard-AI")

        username = st.text_input(
            "Username or Email",
            placeholder="Enter username or email"
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter password"
        )

        login_clicked = st.button(
            "🚀 Login",
            use_container_width=True
        )

        if login_clicked:

            if username.strip() and password.strip():

                st.session_state.logged_in = True
                st.session_state.username = username

                st.rerun()

            else:

                st.error(
                    "⚠️ Please enter both username and password."
                )

    st.markdown(
        '<div class="footer">'
        'RoadGuard-AI • AI-Powered Road Safety<br>'
        'Built and developed by Vamshi'
        '</div>',
        unsafe_allow_html=True
    )

    st.stop()


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        "## 🛣️ RoadGuard-AI"
    )

    st.caption(
        "AI-Powered Road Safety"
    )

    st.divider()

    st.markdown("### 🧭 Navigation")

    page = st.radio(
        "Go to",
        [
            "🏠 Dashboard",
            "🔎 Pothole Detection",
            "ℹ️ About"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.write("👤 **" + st.session_state.get("username", "User") + "**")

    if st.button(
        "🚪 Logout",
        use_container_width=True
    ):

        st.session_state.logged_in = False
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
        'Intelligent road inspection using computer vision '
        'and YOLO-based pothole detection.'
        '</div>',
        unsafe_allow_html=True
    )

    # --------------------------------------------------------
    # MODEL STATUS
    # --------------------------------------------------------

    if model is not None:

        model_status = "🟢 Ready"
        model_message = "Trained YOLO model loaded successfully."

    else:

        model_status = "🔴 Not Found"
        model_message = "Trained model could not be found."

    # --------------------------------------------------------
    # TOP INFORMATION
    # --------------------------------------------------------

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "🚧 Detection Type",
            "Pothole"
        )

    with col2:
        st.metric(
            "🎯 AI Model",
            "YOLO"
        )

    with col3:
        st.metric(
            "📷 Input",
            "Image"
        )

    with col4:
        st.metric(
            "🛡️ Purpose",
            "Road Safety"
        )

    st.divider()

    # --------------------------------------------------------
    # WELCOME MESSAGE
    # --------------------------------------------------------

    st.subheader("🚀 What RoadGuard-AI Does")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.success(
            """
            ### 📷 1. Upload

            Upload a road image captured from:

            - Camera
            - Mobile phone
            - Road inspection system
            """
        )

    with col2:

        st.info(
            """
            ### 🤖 2. Analyze

            The trained YOLO computer-vision model
            analyzes the image for potholes.
            """
        )

    with col3:

        st.warning(
            """
            ### 🚧 3. Detect

            Detected potholes are highlighted with
            bounding boxes and confidence scores.
            """
        )

    st.divider()

    # --------------------------------------------------------
    # MODEL STATUS
    # --------------------------------------------------------

    st.subheader("⚙️ System Status")

    if model is not None:

        st.success(
            f"🟢 Model Ready — `{MODEL_PATH.name}`"
        )

    else:

        st.error(
            "🔴 Model Not Found"
        )

        st.write(
            "Expected model location:"
        )

        st.code(
            str(MODEL_PATH)
        )

    # --------------------------------------------------------
    # START DETECTION
    # --------------------------------------------------------

    st.info(
        "💡 Select **🔎 Pothole Detection** from the sidebar "
        "to upload an image and detect potholes."
    )

    st.markdown(
        '<div class="footer">'
        'RoadGuard-AI • AI-Powered Road Safety<br>'
        'Built and developed by Vamshi'
        '</div>',
        unsafe_allow_html=True
    )


# ============================================================
# POTHOLE DETECTION PAGE
# ============================================================

elif page == "🔎 Pothole Detection":

    st.title("🔎 Pothole Detection")

    st.write(
        "Upload a road image and let RoadGuard-AI "
        "analyze it using your trained YOLO model."
    )

    st.divider()

    # --------------------------------------------------------
    # CHECK MODEL
    # --------------------------------------------------------

    if model is None:

        st.error(
            "❌ Trained YOLO model was not found."
        )

        st.write(
            "Expected location:"
        )

        st.code(
            str(MODEL_PATH)
        )

        st.stop()

    # --------------------------------------------------------
    # FILE UPLOAD
    # --------------------------------------------------------

    uploaded_file = st.file_uploader(
        "📷 Upload a road image",
        type=["jpg", "jpeg", "png"]
    )

    if uploaded_file is not None:

        try:

            # ------------------------------------------------
            # OPEN IMAGE
            # ------------------------------------------------

            image = Image.open(
                uploaded_file
            ).convert("RGB")

            # ------------------------------------------------
            # SHOW ORIGINAL
            # ------------------------------------------------

            st.subheader("📷 Uploaded Image")

            st.image(
                image,
                caption="Original Road Image",
                width=550
            )

            st.divider()

            # ------------------------------------------------
            # DETECTION BUTTON
            # ------------------------------------------------

            detect_clicked = st.button(
                "🔍 Detect Potholes",
                use_container_width=True
            )

            if detect_clicked:

                # ------------------------------------------------
                # RUN YOLO
                # ------------------------------------------------

                with st.spinner(
                    "🤖 AI is analyzing the road image..."
                ):

                    results = model.predict(
                        source=image,
                        conf=0.25,
                        verbose=False
                    )

                result = results[0]

                # ------------------------------------------------
                # RESULT IMAGE
                # ------------------------------------------------

                result_image = result.plot()

                st.subheader(
                    "🔎 Detection Result"
                )

                st.image(
                    result_image,
                    caption="RoadGuard-AI Detection",
                    width=550
                )

                # ------------------------------------------------
                # DETECTION COUNT
                # ------------------------------------------------

                total_detections = len(
                    result.boxes
                )

                pothole_count = total_detections

                # ------------------------------------------------
                # FIND POTHOLE CLASSES
                # ------------------------------------------------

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

                # ------------------------------------------------
                # CONFIDENCE
                # ------------------------------------------------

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

                # ------------------------------------------------
                # SAFETY STATUS
                # ------------------------------------------------

                if pothole_count == 0:

                    safety_status = "🟢 Safe"

                elif pothole_count <= 2:

                    safety_status = "🟡 Attention"

                else:

                    safety_status = "🔴 Hazard"

                # ------------------------------------------------
                # RESULTS CARDS
                # ------------------------------------------------

                st.subheader(
                    "📊 Detection Summary"
                )

                col1, col2, col3, col4 = st.columns(4)

                with col1:

                    st.metric(
                        "🚧 Potholes Detected",
                        pothole_count
                    )

                with col2:

                    st.metric(
                        "🎯 Highest Confidence",
                        f"{confidence_percentage:.0f}%"
                    )

                with col3:

                    st.metric(
                        "🤖 AI Model",
                        "YOLO"
                    )

                with col4:

                    st.metric(
                        "🛡️ Safety Status",
                        safety_status
                    )

                # ------------------------------------------------
                # RESULT MESSAGE
                # ------------------------------------------------

                if pothole_count > 0:

                    st.error(
                        f"🚧 Warning: {pothole_count} "
                        f"pothole(s) detected."
                    )

                    st.write(
                        "Please inspect the detected "
                        "road areas carefully."
                    )

                else:

                    st.success(
                        "✅ No potholes detected in this image."
                    )

                # ------------------------------------------------
                # DETECTION INFORMATION
                # ------------------------------------------------

                with st.expander(
                    "🔧 Detection Information"
                ):

                    st.write(
                        f"**Model:** {MODEL_PATH.name}"
                    )

                    st.write(
                        "**Confidence Threshold:** 0.25"
                    )

                    st.write(
                        f"**Total Detections:** "
                        f"{total_detections}"
                    )

                    st.write(
                        f"**Pothole Detections:** "
                        f"{pothole_count}"
                    )

                    st.write(
                        f"**Highest Confidence:** "
                        f"{confidence_percentage:.2f}%"
                    )

        except Exception as error:

            st.error(
                "❌ Unable to process the uploaded image."
            )

            st.exception(error)

    else:

        st.info(
            "📷 Please upload a JPG, JPEG, or PNG road image."
        )


# ============================================================
# ABOUT PAGE
# ============================================================

elif page == "ℹ️ About":

    st.title("ℹ️ About RoadGuard-AI")

    st.markdown(
        """
        ## 🛣️ RoadGuard-AI

        **RoadGuard-AI** is an AI-powered road safety
        application designed to detect potholes from
        road images.

        ### 🤖 Technology

        - YOLO object detection
        - Computer Vision
        - Python
        - Streamlit
        - Ultralytics
        - PIL

        ### 🚧 How It Works

        **1. Upload**

        Upload a road image.

        **2. Analyze**

        The trained YOLO model processes the image.

        **3. Detect**

        The model identifies potholes and places
        bounding boxes around detected areas.

        **4. Safety Assessment**

        RoadGuard-AI provides the number of detected
        potholes and the highest detection confidence.

        ### 🎯 Goal

        The goal of RoadGuard-AI is to support faster
        road inspection and improve road safety.

        ---
        """
    )

    st.success(
        "🛣️ RoadGuard-AI — AI-Powered Road Safety"
    )

    st.caption(
        "Built and developed by Vamshi"
    )