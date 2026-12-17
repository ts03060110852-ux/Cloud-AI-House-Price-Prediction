
// =====================================
// API CONFIGURATION
// =====================================

const API_URL =
    window.location.hostname === "localhost" ||
    window.location.hostname === "127.0.0.1"
        ? "http://127.0.0.1:8000"
        : "/api";

// =====================================
// HTML ELEMENTS
// =====================================

const statusBox = document.getElementById("apiStatus");
const statusText = document.getElementById("statusText");

const citySelect = document.getElementById("city");
const purposeSelect = document.getElementById("purpose");

const predictionForm = document.getElementById("predictionForm");
const predictButton = document.getElementById("predictButton");

const resultSection = document.getElementById("resultSection");
const predictedPrice = document.getElementById("predictedPrice");
const modelName = document.getElementById("modelName");

const errorMessage = document.getElementById("errorMessage");

// =====================================
// API STATUS
// =====================================

function updateStatus(online, message) {

    if (statusBox) {
        statusBox.classList.remove("online", "offline");
        statusBox.classList.add(online ? "online" : "offline");
    }

    if (statusText) {
        statusText.textContent = message;
    }
}

// =====================================
// ERROR HANDLING
// =====================================

function showError(message) {

    errorMessage.textContent = message;
    errorMessage.classList.remove("hidden");

}

function hideError() {

    errorMessage.classList.add("hidden");

}

// =====================================
// LOAD CITIES AND PURPOSES
// =====================================

async function loadMetadata() {

    try {

        const response = await fetch(`${API_URL}/metadata`);

        if (!response.ok) {
            throw new Error(`Metadata API Error: ${response.status}`);
        }

        const data = await response.json();

        citySelect.innerHTML = "";
        purposeSelect.innerHTML = "";

        data.cities.forEach(city => {

            const option = document.createElement("option");

            option.value = city;
            option.textContent = city;

            citySelect.appendChild(option);

        });

        data.purposes.forEach(purpose => {

            const option = document.createElement("option");

            option.value = purpose;
            option.textContent = purpose;

            purposeSelect.appendChild(option);

        });

        updateStatus(true, "Cloud AI API Connected Successfully");

    } catch (error) {

        updateStatus(false, "API Connection Failed");

        citySelect.innerHTML =
            '<option value="">API unavailable</option>';

        purposeSelect.innerHTML =
            '<option value="">API unavailable</option>';

        console.error("Metadata Error:", error);

    }

}

// =====================================
// HOUSE PRICE PREDICTION
// =====================================

predictionForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    hideError();
    resultSection.classList.add("hidden");

    const location =
        document.getElementById("location").value.trim();

    const city = citySelect.value;

    const bedrooms =
        Number(document.getElementById("bedrooms").value);

    const baths =
        Number(document.getElementById("baths").value);

    const area =
        Number(document.getElementById("area").value);

    const purpose = purposeSelect.value;

    // Validate inputs

    if (!location || !city || !purpose) {

        showError("Please complete all property details.");

        return;

    }

    if (
        !Number.isFinite(area) ||
        area <= 0 ||
        !Number.isFinite(bedrooms) ||
        bedrooms <= 0 ||
        !Number.isFinite(baths) ||
        baths <= 0
    ) {

        showError("Please enter valid property details.");

        return;

    }

    // Prepare API data

    const inputData = {

        location: location,
        city: city,
        baths: baths,
        purpose: purpose,
        bedrooms: bedrooms,
        Area_in_Marla: area

    };

    try {

        predictButton.disabled = true;

        predictButton.textContent =
            "AI Model is Predicting...";

        console.log("Sending prediction request:", inputData);

        const response = await fetch(`${API_URL}/predict`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(inputData)

        });

        const result = await response.json();

        console.log("Prediction API Response:", result);

        // Check HTTP response

        if (!response.ok) {

            throw new Error(
                result.detail || "Prediction request failed."
            );

        }

        // IMPORTANT:
        // Backend returns status: "success"
        // NOT success: true

        if (result.status !== "success") {

            throw new Error(
                result.detail || "Prediction was unsuccessful."
            );

        }

        // Display predicted price

        const price =
            result.formatted_price ||
            `${result.currency || "PKR"} ${Number(
                result.predicted_price
            ).toLocaleString("en-PK", {
                maximumFractionDigits: 0
            })}`;

        predictedPrice.textContent = price;

        // Model name is optional in API response

        if (modelName) {

            modelName.textContent =
                result.model || "Random Forest Machine Learning Model";

        }

        // Show result section

        resultSection.classList.remove("hidden");

        resultSection.scrollIntoView({

            behavior: "smooth",

            block: "center"

        });

        updateStatus(
            true,
            "Cloud AI API Connected Successfully"
        );

    } catch (error) {

        console.error("Prediction Error:", error);

        showError(error.message || "Something went wrong.");

    } finally {

        predictButton.disabled = false;

        predictButton.innerHTML =
            "🔍 Predict House Price";

    }

});

// =====================================
// INITIALIZE APPLICATION
// =====================================

loadMetadata();
