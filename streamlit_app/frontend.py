
import streamlit as st
import requests
import os
from databricks.sdk import WorkspaceClient

w = WorkspaceClient()

backend_name = os.environ["BACKEND_APP"]
backend = w.apps.get(name=backend_name)

API_URL = backend.url + "/predict"
headers = w.config.authenticate()

st.title("Insurance Premium Category Predictor")
st.markdown("Enter your details below:")

age = st.number_input("Age", min_value=1, max_value=119, value=30)
weight = st.number_input("Weight (kg)", min_value=1.0, value=65.0)
height = st.number_input("Height (m)", min_value=0.5, max_value=2.5, value=1.7)
income_lpa = st.number_input("Annual Income (LPA)", min_value=0.1, value=10.0)
smoker = st.selectbox("Are you a smoker?", options=[True, False])
city = st.text_input("City", value="Mumbai")

occupation = st.selectbox(
    "Occupation",
    ['retired', 'freelancer', 'student', 'government_job',
     'business_owner', 'unemployed', 'private_job']
)

if st.button("Predict Premium Category"):

    input_data = {
        "age": age,
        "weight": weight,
        "height": height,
        "income_lpa": income_lpa,
        "smoker": smoker,
        "city": city,
        "occupation": occupation
    }

    try:
        response = requests.post(
            API_URL,
            json=input_data,
            headers=headers,
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()

            if "response" in result:
                prediction = result["response"]

                st.success(
                    f"Predicted Insurance Premium Category: "
                    f"**{prediction['predicted_category']}**"
                )

                st.write("Confidence:", prediction["confidence"])
                st.write("Class Probabilities:")
                st.json(prediction["class_probabilities"])

            else:
                st.error("Unexpected API response")
                st.write(result)

        else:
            st.error(f"API Error: {response.status_code}")
            st.write(response.text)

    except requests.exceptions.RequestException as e:
        st.error(f"Could not connect to FastAPI: {e}")
