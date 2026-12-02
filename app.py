import streamlit as st
import re
import html
from supabase import create_client
from transformers import pipeline

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="SloganMaker AI",
    page_icon="✨",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM DESIGN
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #080d1b, #111a31, #101d2b);
    color: #f3f6ff;
}

section[data-testid="stSidebar"] {
    background: #0b1222;
}

h1, h2, h3 {
    color: #f5f7ff !important;
}

.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(90deg, #19c6c1, #4b83ff);
    color: white;
    border: none;
    border-radius: 12px;
    font-weight: bold;
}

.slogan-card {
    background: rgba(20, 32, 56, 0.9);
    border: 1px solid rgba(91, 214, 220, 0.35);
    border-radius: 14px;
    padding: 16px;
    margin: 10px 0;
    color: #f8fbff;
    font-size: 17px;
}
</style>
""", unsafe_allow_html=True)

st.title("✨ SloganMaker AI")
st.caption("Create catchy and meaningful slogans for your brand.")

# --------------------------------------------------
# SUPABASE CONNECTION
# --------------------------------------------------

@st.cache_resource
def connect_supabase():
    return create_client(
        st.secrets["supabase"]["url"],
        st.secrets["supabase"]["anon_key"]
    )

try:
    supabase = connect_supabase()
    supabase_connected = True
except Exception:
    supabase = None
    supabase_connected = False

# --------------------------------------------------
# AI MODEL
# --------------------------------------------------

MODEL_NAME = "google/flan-t5-base"

@st.cache_resource(show_spinner="Loading AI model...")
def load_model():
    return pipeline(
        "text2text-generation",
        model=MODEL_NAME,
        tokenizer=MODEL_NAME,
        device=-1
    )

# --------------------------------------------------
# SLOGAN CLEANING
# --------------------------------------------------

def clean_slogans(text, count):
    text = text.replace("•", "\n")
    lines = re.split(r"\n|(?<=[.!?])\s+(?=[A-Z])", text)

    slogans = []
    seen = set()

    for line in lines:
        line = re.sub(
            r"^\s*(?:\d+[\).:-]|[-*])\s*",
            "",
            line
        )

        line = line.strip(' "\'`')
        line = re.sub(
            r"^(slogan|tagline)\s*:\s*",
            "",
            line,
            flags=re.IGNORECASE
        )

        line = re.sub(r"\s+", " ", line).strip()

        if len(line) < 8 or len(line) > 120:
            continue

        if len(line.split()) > 15:
            continue

        key = line.lower().rstrip(".!")

        if key not in seen:
            seen.add(key)
            slogans.append(line.rstrip(".!"))

        if len(slogans) >= count:
            break

    return slogans

# --------------------------------------------------
# FALLBACK SLOGANS
# --------------------------------------------------

def fallback_slogans(brand, description, count):
    product = description.strip().lower()
    product = re.sub(r"[.!?]+$", "", product)

    slogans = [
        f"{brand}: Better {product}, every day",
        f"Make every moment better with {brand}",
        f"{brand}: Made for moments that matter",
        f"Discover a better way with {brand}",
        f"{brand}: Quality you can count on",
        f"Bring more to your day with {brand}",
        f"{brand}: Your everyday, reimagined",
        f"Fresh ideas. Better experiences. {brand}",
        f"{brand}: Built for what's next",
        f"Make life better with {brand}"
    ]

    return slogans[:count]

# --------------------------------------------------
# GENERATE SLOGANS
# --------------------------------------------------

def generate_slogans(
    brand,
    category,
    description,
    tone,
    count
):
    try:
        model = load_model()

        prompt = f"""
Write {count} unique advertising slogans.

Brand name: {brand}
Business category: {category}
Product description: {description}
Tone: {tone}

Requirements:
- Make slogans directly relevant to the product.
- Use natural and meaningful English.
- Keep each slogan short and memorable.
- Avoid repeating the brand name in every slogan.
- Avoid generic slogans.
- Write one slogan per line.
"""

        result = model(
            prompt,
            max_new_tokens=150,
            do_sample=True,
            temperature=0.8,
            top_p=0.9
        )[0]["generated_text"]

        slogans = clean_slogans(result, count)

        if len(slogans) < count:
            backup = fallback_slogans(
                brand,
                description,
                count
            )

            for slogan in backup:
                if slogan.lower() not in [
                    item.lower() for item in slogans
                ]:
                    slogans.append(slogan)

                if len(slogans) >= count:
                    break

        return slogans[:count]

    except Exception:
        return fallback_slogans(
            brand,
            description,
            count
        )

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "user" not in st.session_state:
    st.session_state.user = None

if "slogans" not in st.session_state:
    st.session_state.slogans = []

if "brand_name" not in st.session_state:
    st.session_state.brand_name = ""

if "category" not in st.session_state:
    st.session_state.category = ""

if "description" not in st.session_state:
    st.session_state.description = ""

if "tone" not in st.session_state:
    st.session_state.tone = ""

# --------------------------------------------------
# LOGIN AND REGISTER
# --------------------------------------------------

with st.sidebar:
    st.header("👤 Account")

    if not supabase_connected:
        st.warning("Supabase connection not configured.")

    elif st.session_state.user:
        st.success(
            f"Logged in: {st.session_state.user.email}"
        )

        if st.button("Log out"):
            try:
                supabase.auth.sign_out()
            except Exception:
                pass

            st.session_state.user = None
            st.rerun()

    else:
        account_mode = st.radio(
            "Choose account option",
            ["Login", "Register"]
        )

        with st.form("account_form"):
            email = st.text_input("Email address")

            password = st.text_input(
                "Password",
                type="password"
            )

            account_submit = st.form_submit_button(
                account_mode
            )

        if account_submit:
            if not email.strip() or len(password) < 6:
                st.error(
                    "Enter a valid email and password "
                    "with at least 6 characters."
                )

            else:
                try:
                    if account_mode == "Login":
                        result = (
                            supabase.auth.sign_in_with_password({
                                "email": email.strip(),
                                "password": password
                            })
                        )

                        st.session_state.user = result.user

                        st.success("Login successful!")
                        st.rerun()

                    else:
                        result = supabase.auth.sign_up({
                            "email": email.strip(),
                            "password": password
                        })

                        if result.session:
                            st.session_state.user = result.user
                            st.success("Account created!")
                            st.rerun()
                        else:
                            st.success(
                                "Account created. Please confirm "
                                "your email, then log in."
                            )

                except Exception as error:
                    st.error(f"Account error: {error}")

    st.divider()
    st.caption("AI Model: google/flan-t5-base")

# --------------------------------------------------
# SLOGAN GENERATOR FORM
# --------------------------------------------------

left, right = st.columns([1, 1])

with left:
    st.subheader("Create your slogans")

    with st.form("slogan_generator_form"):

        brand_name = st.text_input(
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
                "Health & Fitness",
                "Beauty & Personal Care",
                "Travel",
                "Home & Living",
                "Other"
            ]
        )

        product_description = st.text_area(
            "Product or service description",
            placeholder="Describe your product and its features..."
        )

        tone = st.selectbox(
            "Slogan tone",
            [
                "Creative",
                "Professional",
                "Funny",
                "Emotional",
                "Modern"
            ]
        )

        count = st.slider(
            "Number of slogans",
            min_value=3,
            max_value=10,
            value=5
        )

        generate_button = st.form_submit_button(
            "✨ Generate slogans",
            use_container_width=True
        )

    if generate_button:
        if not brand_name.strip():
            st.error("Please enter your brand name.")

        elif not product_description.strip():
            st.error("Please describe your product.")

        else:
            with st.spinner("Generating slogans..."):
                generated = generate_slogans(
                    brand_name.strip(),
                    category,
                    product_description.strip(),
                    tone,
                    count
                )

            st.session_state.slogans = generated
            st.session_state.brand_name = brand_name.strip()
            st.session_state.category = category
            st.session_state.description = (
                product_description.strip()
            )
            st.session_state.tone = tone

# --------------------------------------------------
# DISPLAY SLOGANS
# --------------------------------------------------

with right:
    st.subheader("Your slogan ideas")

    if st.session_state.slogans:

        for index, slogan in enumerate(
            st.session_state.slogans,
            start=1
        ):
            st.markdown(
                f"""
                <div class="slogan-card">
                    <b>{index}.</b>
                    {html.escape(slogan)}
                </div>
                """,
                unsafe_allow_html=True
            )

        st.download_button(
            "⬇️ Download slogans",
            data="\n".join(st.session_state.slogans),
            file_name="slogans.txt",
            mime="text/plain"
        )

        if st.session_state.user:

            if st.button("💾 Save slogans to Supabase"):
                try:
                    rows = []

                    for slogan in st.session_state.slogans:
                        rows.append({
                            "user_id": st.session_state.user.id,
                            "brand_name": st.session_state.brand_name,
                            "category": st.session_state.category,
                            "product_description": (
                                st.session_state.description
                            ),
                            "tone": st.session_state.tone,
                            "slogan_text": slogan
                        })

                    supabase.table("slogans").insert(
                        rows
                    ).execute()

                    st.success(
                        "Slogans saved successfully to Supabase!"
                    )

                    st.rerun()

                except Exception as error:
                    st.error(f"Could not save slogans: {error}")

        else:
            st.info("Login to save your slogans.")

    else:
        st.info(
            "Enter your brand details and generate slogans."
        )

# --------------------------------------------------
# SUPABASE SAVED HISTORY
# --------------------------------------------------

st.divider()
st.subheader("🗂️ Saved Slogan History")

if not st.session_state.user:
    st.info("Login to view your saved slogans.")

elif supabase_connected:

    try:
        response = (
            supabase.table("slogans")
            .select("*")
            .eq("user_id", st.session_state.user.id)
            .order("created_at", desc=True)
            .limit(100)
            .execute()
        )

        saved_records = response.data or []

        if not saved_records:
            st.info("You haven't saved any slogans yet.")

        for record in saved_records:

            with st.expander(
                f"{record['brand_name']} — {record['tone']}"
            ):
                st.write(record["slogan_text"])

                st.caption(
                    f"Category: {record.get('category', '')}"
                )

                delete_button = st.button(
                    "Delete slogan",
                    key=f"delete_{record['id']}"
                )

                if delete_button:
                    (
                        supabase.table("slogans")
                        .delete()
                        .eq("id", record["id"])
                        .eq(
                            "user_id",
                            st.session_state.user.id
                        )
                        .execute()
                    )

                    st.success("Slogan deleted.")
                    st.rerun()

    except Exception as error:
        st.error(f"Could not load saved history: {error}")

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "SloganMaker AI | Streamlit | Hugging Face FLAN-T5 | "
    "Supabase PostgreSQL"
)