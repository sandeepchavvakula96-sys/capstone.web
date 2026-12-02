import streamlit as st
from supabase import create_client
from transformers import pipeline
import torch
import html
import re

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="SloganMaker AI",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# SUPABASE CONNECTION
# --------------------------------------------------

@st.cache_resource
def connect_supabase():
    return create_client(
        st.secrets["supabase"]["url"],
        st.secrets["supabase"]["anon_key"]
    )


def get_supabase():
    try:
        return connect_supabase()
    except Exception as error:
        st.error(
            "Supabase connection is not configured. "
            "Check the Secrets settings in Streamlit."
        )
        st.caption(f"Connection detail: {error}")
        return None


# --------------------------------------------------
# AI MODEL
# --------------------------------------------------

@st.cache_resource
def load_model():
    device = 0 if torch.cuda.is_available() else -1

    return pipeline(
        "text2text-generation",
        model="google/flan-t5-base",
        device=device
    )


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "user" not in st.session_state:
    st.session_state.user = None

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "refresh_token" not in st.session_state:
    st.session_state.refresh_token = None

if "generated_slogans" not in st.session_state:
    st.session_state.generated_slogans = []

if "last_brand" not in st.session_state:
    st.session_state.last_brand = ""

if "last_category" not in st.session_state:
    st.session_state.last_category = ""

if "last_description" not in st.session_state:
    st.session_state.last_description = ""

if "last_tone" not in st.session_state:
    st.session_state.last_tone = ""


# --------------------------------------------------
# RESTORE AUTH SESSION
# --------------------------------------------------

supabase = get_supabase()

if (
    supabase
    and st.session_state.user
    and st.session_state.access_token
    and st.session_state.refresh_token
):
    try:
        supabase.auth.set_session(
            st.session_state.access_token,
            st.session_state.refresh_token
        )
    except Exception:
        st.session_state.user = None
        st.session_state.access_token = None
        st.session_state.refresh_token = None


# --------------------------------------------------
# AUTHENTICATION HELPERS
# --------------------------------------------------

def set_auth_session(response):
    user = getattr(response, "user", None)
    session = getattr(response, "session", None)

    if not user:
        return False

    st.session_state.user = user

    if session:
        st.session_state.access_token = session.access_token
        st.session_state.refresh_token = session.refresh_token

        try:
            supabase.auth.set_session(
                session.access_token,
                session.refresh_token
            )
        except Exception:
            pass

        return True

    return False


def logout():
    try:
        if supabase:
            supabase.auth.sign_out()
    except Exception:
        pass

    st.session_state.user = None
    st.session_state.access_token = None
    st.session_state.refresh_token = None
    st.session_state.generated_slogans = []


# --------------------------------------------------
# SLOGAN GENERATION
# --------------------------------------------------

def clean_slogan(text):
    text = re.sub(r"^\s*[\d\.\-\)\:]+\s*", "", text)
    text = text.replace('"', "").replace("'", "")
    text = re.sub(r"\s+", " ", text)
    return text.strip(" .,:;-")


def generate_slogans(brand, category, description, tone, count):
    prompt = (
        f"Write {count} short, memorable, meaningful marketing slogans "
        f"for the brand {brand}. "
        f"Business category: {category}. "
        f"Product or service: {description}. "
        f"Tone: {tone}. "
        f"Each slogan must clearly relate to the product or service. "
        f"Use simple natural English. "
        f"Do not include explanations or numbering. "
        f"Write one slogan per line."
    )

    try:
        model = load_model()

        result = model(
            prompt,
            max_new_tokens=160,
            do_sample=True,
            temperature=0.85,
            top_p=0.92
        )

        output = result[0]["generated_text"]

        lines = [
            clean_slogan(line)
            for line in output.splitlines()
            if clean_slogan(line)
        ]

        slogans = []
        for line in lines:
            line = re.sub(r"^\d+[\.\)]\s*", "", line).strip()
            if line and line.lower() not in [s.lower() for s in slogans]:
                slogans.append(line)

        if slogans:
            return slogans[:count]

    except Exception as error:
        st.warning(
            "The AI model could not load. Showing relevant template-based "
            "slogan ideas instead."
        )
        st.caption(f"Model detail: {error}")

    templates = [
        f"{brand}: {description}, made better.",
        f"Discover a better way with {brand}.",
        f"{brand} — designed around what matters.",
        f"Make every moment better with {brand}.",
        f"{brand}: quality you can feel, value you can trust."
    ]

    return templates[:count]


# --------------------------------------------------
# SAVE SLOGAN TO SUPABASE
# --------------------------------------------------

def save_slogan(slogan):
    if not supabase:
        st.error("Supabase is not connected.")
        return

    if not st.session_state.user:
        st.error("Please log in before saving a slogan.")
        return

    user_id = st.session_state.user.id

    row = {
        "user_id": user_id,
        "brand_name": st.session_state.last_brand,
        "category": st.session_state.last_category,
        "product_description": st.session_state.last_description,
        "tone": st.session_state.last_tone,
        "slogan_text": slogan
    }

    try:
        supabase.table("slogans").insert(row).execute()
        st.success("Slogan saved to Supabase.")
    except Exception as error:
        st.error("Could not save the slogan to Supabase.")
        st.caption(f"Database detail: {error}")


# --------------------------------------------------
# LOAD SAVED SLOGANS
# --------------------------------------------------

def load_saved_slogans():
    if not supabase or not st.session_state.user:
        return []

    try:
        response = (
            supabase.table("slogans")
            .select("*")
            .eq("user_id", st.session_state.user.id)
            .order("created_at", desc=True)
            .execute()
        )
        return response.data or []
    except Exception as error:
        st.error("Could not load saved slogans.")
        st.caption(f"Database detail: {error}")
        return []


# --------------------------------------------------
# DELETE SAVED SLOGAN
# --------------------------------------------------

def delete_slogan(slogan_id):
    if not supabase or not st.session_state.user:
        return

    try:
        (
            supabase.table("slogans")
            .delete()
            .eq("id", slogan_id)
            .eq("user_id", st.session_state.user.id)
            .execute()
        )
        st.success("Slogan deleted.")
        st.rerun()
    except Exception as error:
        st.error("Could not delete the slogan.")
        st.caption(f"Database detail: {error}")


# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #07111f, #111b35);
        color: #f8fafc;
    }

    h1, h2, h3 {
        color: #f8fafc;
    }

    .slogan-card {
        background: rgba(255,255,255,0.08);
        border: 1px solid rgba(255,255,255,0.12);
        border-radius: 14px;
        padding: 18px;
        margin-bottom: 12px;
    }

    .slogan-text {
        color: #ffffff;
        font-size: 18px;
        font-weight: 600;
    }

    .subtitle {
        color: #a9b7cc;
        font-size: 16px;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# --------------------------------------------------
# SIDEBAR: ACCOUNT
# --------------------------------------------------

with st.sidebar:
    st.title("👤 Account")

    if st.session_state.user:
        st.success("You are logged in.")
        st.write(st.session_state.user.email)

        if st.button("Logout", use_container_width=True):
            logout()
            st.rerun()

    else:
        st.write("Choose account option")

        auth_choice = st.radio(
            "Account option",
            ["Login", "Register"],
            label_visibility="collapsed"
        )

        email = st.text_input(
            "Email address",
            key="auth_email"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="auth_password"
        )

        if auth_choice == "Register":
            if st.button("Register", use_container_width=True):
                if not supabase:
                    st.error("Supabase is not configured.")
                elif not email or not password:
                    st.error("Enter your email and password.")
                elif len(password) < 6:
                    st.error("Password must contain at least 6 characters.")
                else:
                    try:
                        response = supabase.auth.sign_up({
                            "email": email,
                            "password": password
                        })

                        if set_auth_session(response):
                            st.success("Registration successful.")
                            st.rerun()
                        else:
                            st.info(
                                "Registration request completed. "
                                "If email confirmation is enabled in Supabase, "
                                "check your inbox and confirm your account, "
                                "then log in."
                            )

                    except Exception as error:
                        st.error("Registration failed.")
                        st.caption(str(error))

        else:
            if st.button("Login", use_container_width=True):
                if not supabase:
                    st.error("Supabase is not configured.")
                elif not email or not password:
                    st.error("Enter your email and password.")
                else:
                    try:
                        response = supabase.auth.sign_in_with_password({
                            "email": email,
                            "password": password
                        })

                        if set_auth_session(response):
                            st.success("Login successful.")
                            st.rerun()
                        else:
                            st.error(
                                "Login did not return a session. "
                                "Check your email confirmation settings."
                            )

                    except Exception as error:
                        st.error("Login failed.")
                        st.caption(str(error))

    st.divider()
    st.caption("AI Model: google/flan-t5-base")


# --------------------------------------------------
# MAIN PAGE
# --------------------------------------------------

st.title("✨ SloganMaker AI")
st.markdown(
    '<p class="subtitle">Create catchy and meaningful slogans for your brand.</p>',
    unsafe_allow_html=True
)

if not supabase:
    st.warning(
        "Supabase connection not configured. "
        "Check your Streamlit Secrets."
    )

left_col, right_col = st.columns([1.15, 1])

# --------------------------------------------------
# CREATE SLOGANS
# --------------------------------------------------

with left_col:
    st.header("Create your slogans")

    with st.form("slogan_form"):
        brand = st.text_input(
            "Brand name",
            placeholder="Example: Nova"
        )

        category = st.selectbox(
            "Business category",
            [
                "Fashion & Lifestyle",
                "Food & Beverage",
                "Technology",
                "Education",
                "Health & Wellness",
                "Beauty & Personal Care",
                "Travel & Tourism",
                "Environment",
                "Sports & Fitness",
                "Other"
            ]
        )

        description = st.text_area(
            "Product or service description",
            placeholder="Describe your product and its features..."
        )

        tone = st.selectbox(
            "Slogan tone",
            [
                "Creative",
                "Professional",
                "Friendly",
                "Funny",
                "Inspirational",
                "Luxury",
                "Bold"
            ]
        )

        count = st.slider(
            "Number of slogans",
            min_value=1,
            max_value=5,
            value=3
        )

        generate_button = st.form_submit_button(
            "✨ Generate Slogans",
            use_container_width=True
        )

    if generate_button:
        if not brand.strip():
            st.error("Please enter your brand name.")
        elif not description.strip():
            st.error("Please describe your product or service.")
        else:
            with st.spinner("Creating slogan ideas..."):
                slogans = generate_slogans(
                    brand.strip(),
                    category,
                    description.strip(),
                    tone,
                    count
                )

            st.session_state.generated_slogans = slogans
            st.session_state.last_brand = brand.strip()
            st.session_state.last_category = category
            st.session_state.last_description = description.strip()
            st.session_state.last_tone = tone


# --------------------------------------------------
# DISPLAY GENERATED SLOGANS
# --------------------------------------------------

with right_col:
    st.header("Your slogan ideas")

    if st.session_state.generated_slogans:
        for index, slogan in enumerate(
            st.session_state.generated_slogans
        ):
            st.markdown(
                f"""
                <div class="slogan-card">
                    <div class="slogan-text">
                        {html.escape(slogan)}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            if st.session_state.user:
                if st.button(
                    f"💾 Save slogan {index + 1}",
                    key=f"save_{index}",
                    use_container_width=True
                ):
                    save_slogan(slogan)
            else:
                st.caption("Log in to save your slogan ideas.")

    else:
        st.info("Enter your brand details and generate slogans.")


# --------------------------------------------------
# SAVED SLOGANS
# --------------------------------------------------

st.divider()
st.header("📚 Your saved slogans")

if st.session_state.user:
    if st.button("Refresh saved slogans"):
        st.rerun()

    saved_slogans = load_saved_slogans()

    if saved_slogans:
        for item in saved_slogans:
            st.markdown(
                f"""
                <div class="slogan-card">
                    <div class="slogan-text">
                        {html.escape(item.get("slogan_text", ""))}
                    </div>
                    <div class="subtitle">
                        Brand: {html.escape(item.get("brand_name", ""))}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            if st.button(
                "Delete this slogan",
                key=f"delete_{item.get('id')}"
            ):
                delete_slogan(item.get("id"))
    else:
        st.info("You have not saved any slogans yet.")

else:
    st.info("Log in to view your saved slogans.")