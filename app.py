
import streamlit as st
import re
import html
import random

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
# MIDNIGHT NEON THEME
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(circle at 10% 0%, #123b45 0%, transparent 30%),
        radial-gradient(circle at 90% 10%, #172d4c 0%, transparent 30%),
        linear-gradient(135deg, #07111f, #0b1728, #101c30);
    color: #e6f7ff;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #06101c, #0b2233, #103747);
    border-right: 1px solid #164653;
}

[data-testid="stSidebar"] * {
    color: #e6f7ff !important;
}

.hero {
    padding: 52px 30px;
    border-radius: 28px;
    background:
        radial-gradient(circle at 20% 20%, #1a6c76 0%, transparent 35%),
        linear-gradient(120deg, #0c2337, #124956, #087f8c);
    border: 1px solid #236d78;
    color: white;
    margin-bottom: 32px;
    text-align: center;
    box-shadow: 0 15px 50px rgba(0, 220, 230, .12);
}

.hero h1 {
    font-size: 46px;
    font-weight: 850;
    color: white !important;
    margin: 14px 0;
}

.hero p {
    color: #d4faff !important;
    font-size: 17px;
    line-height: 1.8;
}

.hero-tag {
    display: inline-block;
    padding: 8px 17px;
    border-radius: 30px;
    background: rgba(0, 255, 220, .10);
    border: 1px solid rgba(0, 255, 220, .35);
    color: #8dfcf0;
    font-size: 12px;
    font-weight: 750;
    letter-spacing: 1.5px;
}

h1, h2, h3 {
    color: #e8fbff;
    font-weight: 750;
}

.stMarkdown p,
.stMarkdown li {
    color: #c7dce8;
}

[data-testid="stForm"] {
    background: rgba(13, 29, 46, .92);
    border: 1px solid #1c4054;
    padding: 25px;
    border-radius: 22px;
    box-shadow: 0 12px 35px rgba(0, 0, 0, .20);
}

.stTextInput label,
.stTextArea label,
.stSelectbox label,
.stSlider label,
.stRadio label {
    color: #9deaf0 !important;
    font-weight: 650 !important;
}

.stTextInput input,
.stTextArea textarea {
    background: #081725 !important;
    color: #e6f7ff !important;
    border: 1px solid #245064 !important;
    border-radius: 12px !important;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #7896a8 !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: #20d9d0 !important;
    box-shadow: 0 0 0 3px rgba(32, 217, 208, .13) !important;
}

.stSelectbox [data-baseweb="select"] > div {
    background: #081725;
    border: 1px solid #245064;
    border-radius: 12px;
    color: #e6f7ff;
}

.stButton button,
.stFormSubmitButton button,
.stDownloadButton button {
    background: linear-gradient(110deg, #087f8c, #16c6bd) !important;
    color: #04131d !important;
    border: 1px solid #36e7dc !important;
    border-radius: 12px !important;
    padding: 12px 20px !important;
    font-weight: 800 !important;
    transition: all .2s ease;
    box-shadow: 0 5px 20px rgba(0, 220, 220, .12);
}

.stButton button:hover,
.stFormSubmitButton button:hover,
.stDownloadButton button:hover {
    transform: translateY(-2px);
    box-shadow: 0 9px 28px rgba(0, 220, 220, .25);
}

.info-panel {
    background: linear-gradient(145deg, #102538, #0b1b2b);
    border: 1px solid #1c4657;
    border-radius: 22px;
    padding: 25px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, .20);
    margin-bottom: 15px;
    color: #c7dce8;
    line-height: 1.9;
}

.info-panel strong {
    color: #4de7dc;
}

.slogan-card {
    background: linear-gradient(110deg, #102638, #102032);
    border: 1px solid #1d4658;
    border-left: 5px solid #20d9d0;
    border-radius: 17px;
    padding: 20px 23px;
    margin: 14px 0 8px;
    box-shadow: 0 7px 25px rgba(0, 0, 0, .18);
    color: #e8fbff;
    font-size: 19px;
    font-weight: 750;
    transition: all .2s ease;
}

.slogan-card:hover {
    transform: translateY(-3px);
    border-color: #2ddbd2;
    box-shadow: 0 12px 30px rgba(0, 220, 220, .10);
}

[data-testid="stCode"] {
    border-radius: 11px;
    border: 1px solid #1c4657;
}

.stAlert {
    border-radius: 13px;
}

.small-note {
    color: #7896a8;
    font-size: 13px;
    text-align: center;
    padding: 15px;
}

hr {
    border-color: #1c4054;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# TEXT PROCESSING
# --------------------------------------------------

def get_words(text):
    """Extract useful words from text."""

    stop_words = {
        "the", "and", "for", "with", "from", "that", "this",
        "your", "you", "our", "are", "is", "to", "of", "in",
        "on", "a", "an", "by", "it", "we", "be", "as", "at",
        "or", "will", "can", "helps", "help", "provides",
        "offering", "offers", "made", "make", "makes", "its",
        "their", "them", "they", "have", "has", "into", "more",
        "every", "all", "about", "what", "how", "who", "which"
    }

    words = re.findall(r"[a-zA-Z]+", text.lower())

    return {
        word for word in words
        if len(word) > 2 and word not in stop_words
    }


def product_words_for_check(description, category):
    """Return product-related words for relevance checking."""

    return get_words(description).union(get_words(category))


# --------------------------------------------------
# CLEAN AI OUTPUT
# --------------------------------------------------

def clean_slogans(text, count=1):
    """Clean and reject instructions or meaningless output."""

    if not text:
        return []

    text = text.replace("\r", "\n")
    lines = re.split(r"[\n;]+", text)

    results = []

    rejected_phrases = [
        "welcome to",
        "achieve your goals",
        "be memorable",
        "easy to understand",
        "here are",
        "here is",
        "you can use",
        "the following",
        "as an ai",
        "i suggest",
        "these slogans",
        "slogan ideas",
        "write one",
        "create a slogan",
        "return only",
        "product description",
        "brand name",
        "business category",
        "customer benefit",
        "write a slogan",
        "one slogan",
        "slogan:"
    ]

    generic_phrases = [
        "your success",
        "best in the world",
        "we are the best",
        "quality you can trust",
        "the best choice",
        "good things happen",
        "make your dreams",
        "achieve your dreams",
        "the future starts",
        "welcome to our"
    ]

    for line in lines:

        line = line.strip()

        line = re.sub(
            r"^\s*(?:\d+[\.\)\:]|[-*•])\s*",
            "",
            line
        )

        line = re.sub(
            r"^(slogan|tagline)\s*:\s*",
            "",
            line,
            flags=re.IGNORECASE
        )

        line = line.strip().strip('"').strip("'")
        line = line.strip("“”")

        if not line:
            continue

        lower_line = line.lower()

        if any(
            phrase in lower_line
            for phrase in rejected_phrases
        ):
            continue

        if any(
            phrase in lower_line
            for phrase in generic_phrases
        ):
            continue

        if re.search(
            r"\b(write|create|generate|explain|describe)\b",
            lower_line
        ):
            continue

        words = line.split()

        if len(words) < 3 or len(words) > 9:
            continue

        if len(line) > 70:
            continue

        if not re.search(r"[a-zA-Z]", line):
            continue

        # Reject outputs with too few distinct words.
        if len(set(word.lower() for word in words)) < 3:
            continue

        if line.lower() not in [
            slogan.lower() for slogan in results
        ]:
            results.append(line)

        if len(results) >= count:
            break

    return results


# --------------------------------------------------
# PRODUCT TYPE DETECTION
# --------------------------------------------------

def detect_product_type(description, category):

    words = get_words(description + " " + category)

    if words.intersection({
        "juice", "drink", "beverage", "fruit",
        "smoothie", "orange", "lemonade"
    }):
        return "drink"

    if words.intersection({
        "food", "snack", "meal", "restaurant",
        "bakery", "cake", "bread", "chocolate"
    }):
        return "food"

    if words.intersection({
        "shoe", "shoes", "sneaker", "footwear",
        "boots", "sandal"
    }):
        return "shoes"

    if words.intersection({
        "learn", "learning", "course", "education",
        "study", "student", "school", "teaching"
    }):
        return "learning"

    if words.intersection({
        "skin", "beauty", "cream", "skincare",
        "glow", "moisturizer", "cosmetic"
    }):
        return "beauty"

    if words.intersection({
        "fitness", "gym", "workout", "exercise",
        "training", "sport"
    }):
        return "fitness"

    if words.intersection({
        "technology", "software", "app", "digital",
        "online", "computer", "website", "tech"
    }):
        return "technology"

    if words.intersection({
        "travel", "tour", "holiday", "vacation",
        "hotel", "trip"
    }):
        return "travel"

    if words.intersection({
        "clothing", "fashion", "dress", "shirt",
        "wear", "style", "apparel"
    }):
        return "fashion"

    return "product"


# --------------------------------------------------
# PRODUCT-RELATED OFFLINE SLOGANS
# --------------------------------------------------

def fallback_slogans(
    brand,
    category,
    description,
    tone,
    count
):

    product_type = detect_product_type(
        description,
        category
    )

    templates = {

        "drink": [
            "Real Fruit. Refreshing Goodness.",
            "Refresh Your Day, Naturally.",
            "A Fresh Sip of Happiness.",
            "Fruitful Flavour in Every Sip.",
            "Bring Freshness to Every Day.",
            "Real Refreshment, Real Goodness.",
            "Fresh Taste for a Better Day.",
            "Every Sip Brings Freshness."
        ],

        "food": [
            "Freshly Made, Happily Enjoyed.",
            "Bring More Flavour to Every Day.",
            "Good Food, Great Moments.",
            "A Little More Taste in Life.",
            "Made Fresh for Your Happiness.",
            "Every Bite Brings a Smile.",
            "Taste the Goodness in Every Bite.",
            "Made with Care. Served with Flavour."
        ],

        "shoes": [
            "Comfort That Moves With You.",
            "Every Step Feels Better.",
            "Move Forward in Comfort.",
            "Made for Every Step of Life.",
            "Step Into Your Best Day.",
            "Comfort for Wherever You Go.",
            "Take Every Step with Confidence.",
            "Made to Keep You Moving."
        ],

        "learning": [
            "Learn Better. Grow Every Day.",
            "Knowledge That Moves You Forward.",
            "Turn Learning Into Achievement.",
            "Build Skills. Shape Your Future.",
            "Your Next Step Starts with Learning.",
            "Learn Today. Create Tomorrow.",
            "Discover More with Every Lesson.",
            "Make Every Lesson Count."
        ],

        "beauty": [
            "Let Your Natural Beauty Shine.",
            "Care That Brings Out Your Glow.",
            "Feel Good in Your Own Skin.",
            "Everyday Care. Beautiful Confidence.",
            "Your Glow Begins with Care.",
            "Beauty That Feels Like You.",
            "Nourish Your Skin. Reveal Your Glow.",
            "Gentle Care for Glowing Skin."
        ],

        "fitness": [
            "Stronger Every Day, One Move at a Time.",
            "Make Every Workout Count.",
            "Move More. Feel Stronger.",
            "Your Fitness. Your Progress.",
            "Small Steps. A Stronger You.",
            "Build Strength. Build Confidence.",
            "Every Move Brings You Closer.",
            "Train Strong. Live Strong."
        ],

        "technology": [
            "Technology That Makes Life Easier.",
            "Smart Solutions for Everyday Needs.",
            "Make Every Click Count.",
            "Simple Technology. Smarter Living.",
            "Helping You Do More, Easily.",
            "A Better Way to Get Things Done.",
            "Technology That Works for You.",
            "Less Effort. More Possibilities."
        ],

        "travel": [
            "Discover More. Travel Further.",
            "Make Every Journey Memorable.",
            "Your Next Adventure Starts Here.",
            "See the World a Little Differently.",
            "Find New Places. Create New Memories.",
            "Travel More. Worry Less.",
            "Every Journey Has a Story.",
            "Go Beyond the Ordinary."
        ],

        "fashion": [
            "Wear Your Confidence Every Day.",
            "Style That Speaks for You.",
            "Make Every Outfit Your Own.",
            "Feel Good. Look Your Best.",
            "Your Style. Your Statement.",
            "Designed for Your Everyday Style.",
            "Dress Bold. Feel Beautiful.",
            "Everyday Style, Made Better."
        ],

        "product": [
            "Made to Make Your Day Better.",
            "A Better Choice for Everyday Life.",
            "Designed Around What Matters.",
            "Simple Benefits. Everyday Value.",
            "Make More of Every Day.",
            "Thoughtfully Made for You.",
            "Useful by Design. Better by Nature.",
            "Everyday Products. Meaningful Benefits."
        ]
    }

    options = templates[product_type].copy()

    # Add the brand naturally to a few options.
    if brand.strip():
        branded_options = [
            f"{brand}: {slogan}"
            for slogan in options[:3]
        ]

        options = branded_options + options

    # Select different slogans on repeated generations.
    random.shuffle(options)

    output = []

    for slogan in options:

        if slogan.lower() not in [
            item.lower() for item in output
        ]:
            output.append(slogan)

        if len(output) >= count:
            break

    return output


# --------------------------------------------------
# LOAD AI MODEL
# --------------------------------------------------

@st.cache_resource(show_spinner="Loading the AI model...")
def load_model():

    from transformers import pipeline

    generator = pipeline(
        "text2text-generation",
        model="google/flan-t5-base",
        tokenizer="google/flan-t5-base"
    )

    return generator


# --------------------------------------------------
# AI SLOGAN GENERATION
# --------------------------------------------------

def generate_with_ai(
    brand,
    category,
    description,
    tone,
    count
):

    generator = load_model()

    slogans = []

    product_words = product_words_for_check(
        description,
        category
    )

    brand_words = get_words(brand)

    product_words = product_words - brand_words

    prompt = f"""
You are a professional advertising copywriter.

Write exactly ONE short advertising slogan.

Brand: {brand}
Category: {category}
Product: {description}
Brand style: {tone}

Understand the product and its customer benefit.

The slogan must:
- Be directly related to the product.
- Communicate a real customer benefit.
- Use natural and correct English.
- Sound like a real advertisement.
- Be memorable and easy to understand.
- Match the requested style.
- Contain 4 to 8 words.

Do not write instructions.
Do not write a greeting.
Do not repeat the brand name alone.
Do not write generic motivational sentences.
Do not use random words.
Do not explain your answer.
Do not write numbering.

Examples:

Product: Fresh orange juice made from real fruit.
Slogan: Real Fruit. Refreshing Goodness.

Product: Shoes designed for comfortable walking.
Slogan: Comfort That Goes Every Step.

Product: Skincare cream for dry skin.
Slogan: Give Dry Skin the Care It Needs.

Product: Online courses for students.
Slogan: Learn Today. Lead Tomorrow.

Now write one original slogan for the product above.

Return only the slogan.
"""

    max_attempts = count * 4

    for _ in range(max_attempts):

        if len(slogans) >= count:
            break

        try:

            result = generator(
                prompt,
                max_new_tokens=30,
                do_sample=True,
                temperature=0.65,
                top_p=0.85,
                repetition_penalty=1.5,
                no_repeat_ngram_size=2
            )

            generated_text = result[0]["generated_text"]

            cleaned = clean_slogans(
                generated_text,
                count=1
            )

            if not cleaned:
                continue

            slogan = cleaned[0]

            slogan_words = get_words(slogan)

            # Check relevance to the actual product.
            overlap = slogan_words.intersection(
                product_words
            )

            if not overlap:
                continue

            # Reject slogans that are only the brand name.
            if slogan.lower().strip(" .!,:;") == brand.lower():
                continue

            if slogan.lower() not in [
                item.lower() for item in slogans
            ]:
                slogans.append(slogan)

        except Exception as e:
            print("AI generation error:", e)

    return slogans


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.title("✨ SloganMaker AI")

    st.caption("AI-Powered Brand Slogan Generator")

    st.markdown("---")

    st.subheader("About this project")

    st.write(
        "SloganMaker AI creates brand slogans using "
        "product information, customer benefits and "
        "an AI text-generation model."
    )

    st.markdown("---")

    st.subheader("Generation Mode")

    mode = st.radio(
        "Choose generation method",
        [
            "AI model (recommended)",
            "Offline demo (no download)"
        ]
    )

    st.markdown("---")

    st.caption("AI Model: google/flan-t5-base")
    st.caption("Framework: Streamlit")
    st.caption("Language: Python")


# --------------------------------------------------
# HERO SECTION
# --------------------------------------------------

st.markdown("""
<div class="hero">

    <div class="hero-tag">
        ✦ INTELLIGENT BRANDING STUDIO
    </div>

    <h1>✨ SloganMaker AI</h1>

    <p>
        Give your brand a voice that stands out.
        <br>
        Powerful ideas. Meaningful words. Memorable slogans.
    </p>

</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# INPUT SECTION
# --------------------------------------------------

left, right = st.columns(
    [1.2, 0.8],
    gap="large"
)

with left:

    st.subheader("🎯 Create Your Brand Slogan")

    with st.form("slogan_form"):

        brand = st.text_input(
            "Brand Name *",
            placeholder="Example: FreshGlow"
        )

        category = st.selectbox(
            "Business Category",
            [
                "Food & Beverage",
                "Technology",
                "Fashion",
                "Education",
                "Health & Fitness",
                "Beauty",
                "Travel",
                "E-commerce",
                "Environment",
                "Other"
            ]
        )

        description = st.text_area(
            "Product or Service Description *",
            placeholder=(
                "Explain what your product does, "
                "what it offers and how it helps customers..."
            ),
            height=120
        )

        tone = st.selectbox(
            "Choose Slogan Tone",
            [
                "Creative",
                "Professional",
                "Funny",
                "Emotional",
                "Modern",
                "Luxury",
                "Friendly",
                "Bold"
            ]
        )

        count = st.slider(
            "Number of Slogans",
            min_value=3,
            max_value=10,
            value=5
        )

        submitted = st.form_submit_button(
            "✨ Generate Slogans",
            use_container_width=True
        )


# --------------------------------------------------
# HOW IT WORKS
# --------------------------------------------------

with right:

    st.subheader("💡 How It Works")

    st.markdown("""
    <div class="info-panel">

        <strong>01 — Describe Your Brand</strong><br>
        Enter your brand name and product details.

        <br><br>

        <strong>02 — Explain the Benefit</strong><br>
        Tell the AI what makes your product useful.

        <br><br>

        <strong>03 — Generate Ideas</strong><br>
        AI creates slogans based on your brand information.

        <br><br>

        <strong>04 — Copy and Download</strong><br>
        Select your favourite slogan and save your results.

    </div>
    """, unsafe_allow_html=True)

    st.info(
        "💡 Tip: Instead of writing only 'juice', write "
        "'fresh fruit juice made from real fruit that "
        "refreshes customers'."
    )


# --------------------------------------------------
# GENERATE SLOGANS
# --------------------------------------------------

if submitted:

    if not brand.strip() or not description.strip():

        st.error(
            "Please enter both your brand name "
            "and product description."
        )

    else:

        slogans = []
        ai_succeeded = False

        if mode == "AI model (recommended)":

            try:

                with st.spinner(
                    "✨ Creating meaningful slogans..."
                ):

                    slogans = generate_with_ai(
                        brand.strip(),
                        category,
                        description.strip(),
                        tone,
                        count
                    )

                if slogans:
                    ai_succeeded = True

                # Add relevant offline suggestions if AI
                # does not produce enough valid slogans.
                if len(slogans) < count:

                    backup = fallback_slogans(
                        brand.strip(),
                        category,
                        description.strip(),
                        tone,
                        count * 2
                    )

                    for slogan in backup:

                        if slogan.lower() not in [
                            item.lower() for item in slogans
                        ]:
                            slogans.append(slogan)

                        if len(slogans) >= count:
                            break

                if ai_succeeded:

                    st.success(
                        "Meaningful slogan ideas generated. "
                        "AI results are shown first."
                    )

                else:

                    st.warning(
                        "The AI did not generate enough relevant "
                        "slogans. Product-related suggestions "
                        "are displayed instead."
                    )

            except Exception as exc:

                st.error(
                    "The AI model could not generate slogans. "
                    "Showing product-related suggestions instead."
                )

                slogans = fallback_slogans(
                    brand.strip(),
                    category,
                    description.strip(),
                    tone,
                    count
                )

                with st.expander("Technical Details"):
                    st.code(str(exc))

        else:

            slogans = fallback_slogans(
                brand.strip(),
                category,
                description.strip(),
                tone,
                count
            )

            st.success(
                "Product-related offline slogans generated."
            )

        st.session_state["last_slogans"] = slogans[:count]
        st.session_state["last_brand"] = brand.strip()

        st.session_state["generation_source"] = (
            "AI + Product-related suggestions"
            if ai_succeeded
            else "Product-related suggestions"
        )


# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

if "last_slogans" in st.session_state:

    st.markdown("---")

    st.subheader(
        f"🎉 Slogan Ideas for {st.session_state['last_brand']}"
    )

    st.caption(
        "Use the copy icon below each slogan to copy it."
    )

    slogans = st.session_state["last_slogans"]

    for index, slogan in enumerate(slogans, start=1):

        safe_slogan = html.escape(slogan)

        st.markdown(
            f"""
            <div class="slogan-card">
                <span style="color:#38e7d9;">
                    {index:02d}.
                </span>
                {safe_slogan}
            </div>
            """,
            unsafe_allow_html=True
        )

        st.code(slogan, language=None)

    text_to_copy = "\n".join(
        f"{i}. {s}"
        for i, s in enumerate(slogans, start=1)
    )

    st.download_button(
        label="⬇️ Download All Slogans",
        data=text_to_copy,
        file_name="generated_slogans.txt",
        mime="text/plain",
        use_container_width=True
    )

    st.caption(
        "Generated slogans are suggestions. Check trademark "
        "availability before using a slogan commercially."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("---")

st.markdown("""
<p class="small-note">
    ✨ SloganMaker AI | Capstone Project |
    Built with Python, Streamlit and Hugging Face
</p>
""", unsafe_allow_html=True)
