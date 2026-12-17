
import streamlit as st
import requests

# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Pakistan House Price Prediction",
    page_icon="🏠",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"

# =====================================
# CUSTOM DESIGN
# =====================================

st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}
.header-box {
    background: linear-gradient(120deg, #123c35, #16856b);
    padding: 30px;
    border-radius: 15px;
    color: white;
    text-align: center;
}
.stButton > button {
    background-color: #16856b;
    color: white;
    border-radius: 8px;
    width: 100%;
    height: 48px;
    font-size: 18px;
}
</style>
""", unsafe_allow_html=True)

# =====================================
# HEADER
# =====================================

st.markdown("""
<div class="header-box">
    <h1>🏠 Pakistan House Price Prediction</h1>
    <p>Cloud AI Model Endpoint and Inference Serving</p>
    <p>Predict property prices across Pakistan using Machine Learning</p>
</div>
""", unsafe_allow_html=True)

st.write("")

# =====================================
# API CONNECTION
# =====================================

try:
    metadata_response = requests.get(
        f"{API_URL}/metadata",
        timeout=10
    )

    metadata_response.raise_for_status()
    metadata = metadata_response.json()

    cities = metadata["cities"]
    purposes = metadata["purposes"]

    api_connected = True

except requests.RequestException:
    api_connected = False

# =====================================
# API STATUS
# =====================================

if api_connected:
    st.success("🟢 Cloud AI API Connected Successfully")
else:
    st.error(
        "🔴 API is not connected. "
        "Please start the FastAPI server first."
    )

# =====================================
# PROPERTY INPUT FORM
# =====================================

st.subheader("🏡 Enter Property Details")

with st.form("house_prediction_form"):

    col1, col2 = st.columns(2)

    with col1:

        city = st.selectbox(
            "Select City",
            cities if api_connected else ["Lahore"]
        )

        location = st.text_input(
            "Enter Location",
            placeholder="Example: G-10, DHA, Bahria Town"
        )

        bedrooms = st.number_input(
            "Number of Bedrooms",
            min_value=0,
            max_value=30,
            value=3
        )

    with col2:

        baths = st.number_input(
            "Number of Bathrooms",
            min_value=0,
            max_value=30,
            value=2
        )

        area = st.number_input(
            "Area in Marla",
            min_value=0.1,
            max_value=1000.0,
            value=5.0,
            step=0.5
        )

        purpose = st.selectbox(
            "Property Purpose",
            purposes if api_connected else ["For Sale", "For Rent"]
        )

    submitted = st.form_submit_button(
        "🔍 Predict House Price"
    )

# =====================================
# PREDICTION REQUEST
# =====================================

if submitted:

    if not api_connected:
        st.error("Please start the API server first.")

    elif not location.strip():
        st.warning("Please enter the property location.")

    else:

        input_data = {
            "location": location.strip(),
            "city": city,
            "baths": int(baths),
            "purpose": purpose,
            "bedrooms": int(bedrooms),
            "Area_in_Marla": float(area)
        }

        try:

            with st.spinner("AI Model is predicting house price..."):

                response = requests.post(
                    f"{API_URL}/predict",
                    json=input_data,
                    timeout=60
                )

                response.raise_for_status()
                result = response.json()

            # Display result
            st.success("Prediction Generated Successfully!")

            st.markdown("---")

            st.subheader("💰 Estimated Property Price")

            st.metric(
                label="Predicted House Price",
                value=result["formatted_price"]
            )

            st.info(
                f"Prediction Model: {result['model']}"
            )

            st.caption(
                "This is an AI-generated estimate, "
                "not a guaranteed market valuation."
            )

            with st.expander("View Prediction Details"):
                st.json(result)

        except requests.RequestException as error:
            st.error(f"API Request Failed: {error}")

        except (KeyError, ValueError) as error:
            st.error(f"Invalid API response: {error}")

# =====================================
# FOOTER
# =====================================

st.markdown("---")

st.markdown("""
<center>
    <h4>Cloud AI Model Endpoint & Inference Serving</h4>
    <p>Pakistan House Price Prediction Project</p>
    <p>Developed using Python, FastAPI, Streamlit and Machine Learning</p>
</center>
""", unsafe_allow_html=True)
