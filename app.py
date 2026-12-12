from google import genai
from PIL import Image
import pandas as pd
import streamlit as st

# ---------------------------------------------------------
# 1. Page Setup
# ---------------------------------------------------------
st.set_page_config(
    page_title="KisanGrade AI",
    page_icon="🌾",
    layout="wide",
)

st.title("🌾 KisanGrade AI")
st.caption("Produce Quality Grading & Mandi Price Intelligence")

# ---------------------------------------------------------
# 2. Sidebar for API Key & Quick Instructions
# ---------------------------------------------------------
st.sidebar.header("Setup")
api_key = st.sidebar.text_input(
    "Gemini API Key",
    type="password",
    help="Create a free API key in Google AI Studio.",
)

st.sidebar.markdown("---")
st.sidebar.markdown(
    """
    **How to test:**
    1. Paste your Gemini API key in the sidebar.
    2. Choose a crop and upload or snap a photo.
    3. Click **Analyze Quality & Find Prices**.
    """
)

# ---------------------------------------------------------
# 3. Sample Mandi Price Table (Pandas)
# ---------------------------------------------------------
@st.cache_data
def load_mandi_data() -> pd.DataFrame:
    rows = [
        {"Commodity": "Tomatoes", "Mandi": "Central District Mandi", "Distance (km)": 12, "Grade A (₹/kg)": 32, "Grade B (₹/kg)": 24, "Grade C (₹/kg)": 15},
        {"Commodity": "Tomatoes", "Mandi": "Regional APMC Market", "Distance (km)": 35, "Grade A (₹/kg)": 38, "Grade B (₹/kg)": 28, "Grade C (₹/kg)": 18},
        {"Commodity": "Tomatoes", "Mandi": "Local Village Market", "Distance (km)": 4, "Grade A (₹/kg)": 28, "Grade B (₹/kg)": 20, "Grade C (₹/kg)": 12},
        {"Commodity": "Potatoes", "Mandi": "Central District Mandi", "Distance (km)": 12, "Grade A (₹/kg)": 24, "Grade B (₹/kg)": 18, "Grade C (₹/kg)": 11},
        {"Commodity": "Potatoes", "Mandi": "Regional APMC Market", "Distance (km)": 35, "Grade A (₹/kg)": 29, "Grade B (₹/kg)": 22, "Grade C (₹/kg)": 14},
        {"Commodity": "Potatoes", "Mandi": "Local Village Market", "Distance (km)": 4, "Grade A (₹/kg)": 20, "Grade B (₹/kg)": 15, "Grade C (₹/kg)": 9},
        {"Commodity": "Onions", "Mandi": "Central District Mandi", "Distance (km)": 12, "Grade A (₹/kg)": 26, "Grade B (₹/kg)": 19, "Grade C (₹/kg)": 11},
        {"Commodity": "Onions", "Mandi": "Regional APMC Market", "Distance (km)": 35, "Grade A (₹/kg)": 31, "Grade B (₹/kg)": 23, "Grade C (₹/kg)": 14},
        {"Commodity": "Onions", "Mandi": "Local Village Market", "Distance (km)": 4, "Grade A (₹/kg)": 22, "Grade B (₹/kg)": 16, "Grade C (₹/kg)": 9},
    ]
    return pd.DataFrame(rows)


mandi_df = load_mandi_data()

# ---------------------------------------------------------
# 4. Main Layout: Left = Inputs, Right = Results
# ---------------------------------------------------------
left_col, right_col = st.columns(2)

with left_col:
    st.subheader("1. Produce Input")
    commodity = st.selectbox("Select Crop", ["Tomatoes", "Potatoes", "Onions"])
    source_mode = st.radio(
        "Choose Image Source",
        ["Upload Image", "Use Camera"],
        horizontal=True,
    )

    image = None
    if source_mode == "Upload Image":
        uploaded = st.file_uploader(
            "Upload a photo of your produce",
            type=["jpg", "jpeg", "png"],
        )
        if uploaded is not None:
            image = Image.open(uploaded)
            st.image(image, caption="Selected Produce Photo", width="stretch")
    else:
        captured = st.camera_input("Take a photo of your produce")
        if captured is not None:
            image = Image.open(captured)
            st.image(image, caption="Captured Produce Photo", width="stretch")

    run_analysis = st.button(
        "🔍 Analyze Quality & Find Prices",
        type="primary",
        width="stretch",
    )

with right_col:
    st.subheader("2. Quality Report & Mandi Rates")

    if run_analysis:
        if not api_key.strip():
            st.error("Please enter your Gemini API key in the sidebar first.")
        elif image is None:
            st.warning("Please upload or capture an image before running analysis.")
        else:
            with st.spinner("Inspecting produce with Gemini..."):
                try:
                    client = genai.Client(api_key=api_key.strip())

                    prompt = f"""
                    You are an agricultural quality inspector evaluating {commodity}.
                    Examine the image carefully and provide:
                    1. **Overall Grade:** Classify as Grade A (Premium), Grade B (Standard), or Grade C (Lower/Damaged).
                    2. **Color & Ripeness:** Note color uniformity and maturity.
                    3. **Size & Defects:** Mention size consistency, spots, bruises, or skin damage.
                    4. **Sorting Advice:** Give a short note on whether sorting before market transport makes sense.
                    """

                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=[image, prompt],
                    )

                    st.success("Analysis complete!")
                    st.markdown(response.text)

                    st.markdown("### Nearby Mandi Price Comparison")
                    crop_prices = mandi_df[mandi_df["Commodity"] == commodity]
                    st.dataframe(crop_prices, hide_index=True, width="stretch")

                except Exception as err:
                    st.error(f"Could not complete analysis: {err}")
    else:
        st.info("Upload or take a photo on the left, then click **Analyze Quality & Find Prices**.")