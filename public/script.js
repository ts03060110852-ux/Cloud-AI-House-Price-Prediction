
// =====================================
// API CONFIGURATION
// =====================================

// Local testing API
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

    statusBox.classList.remove("online", "offline");

    statusBox.classList.add(online ? "online" : "offline");

    statusText.textContent = message;
}

// =====================================
// LOAD CITIES AND PURPOSES
// =====================================

async function loadMetadata() {

    try {

        const response = await fetch(`${API_URL}/metadata`);

        if (!response.ok) {
            throw new Error("Metadata request failed");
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

        updateStatus(false, "API Connection Failed - Start FastAPI Server");

        citySelect.innerHTML = '<option value="">API unavailable</option>';
        purposeSelect.innerHTML = '<option value="">API unavailable</option>';

        console.error(error);

    }
}

// =====================================
// HOUSE PRICE PREDICTION
// =====================================

predictionForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    errorMessage.classList.add("hidden");
    resultSection.classList.add("hidden");

    const location = document.getElementById("location").value.trim();

    const city = citySelect.value;

    const bedrooms = Number(document.getElementById("bedrooms").value);

    const baths = Number(document.getElementById("baths").value);

    const area = Number(document.getElementById("area").value);

    const purpose = purposeSelect.value;

    if (!location || !city || !purpose) {

        showError("Please complete all property details.");

        return;
    }

    if (area <= 0 || !Number.isFinite(area)) {

        showError("Please enter a valid property area.");

        return;
    }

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
        predictButton.textContent = "AI Model is Predicting...";

        const response = await fetch(`${API_URL}/predict`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(inputData)

        });

        const result = await response.json();

        if (!response.ok) {

            throw new Error(
                result.detail || "Prediction request failed."
            );

        }

        if (!result.success) {

            throw new Error("Prediction was unsuccessful.");

        }

        predictedPrice.textContent = result.formatted_price;

        modelName.textContent = result.model;

        resultSection.classList.remove("hidden");

        resultSection.scrollIntoView({
            behavior: "smooth",
            block: "center"
        });

        updateStatus(true, "Cloud AI API Connected Successfully");

    } catch (error) {

        showError(error.message);

        console.error("Prediction error:", error);

    } finally {

        predictButton.disabled = false;

        predictButton.innerHTML = "🔍 Predict House Price";

    }

});

// =====================================
// ERROR HANDLING
// =====================================

function showError(message) {

    errorMessage.textContent = message;

    errorMessage.classList.remove("hidden");

}

// =====================================
// INITIALIZE APPLICATION
// =====================================

loadMetadata();
