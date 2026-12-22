const vehicleModels = {
    "Hyundai": ["i20", "Creta", "Venue"],
    "Tata": ["Nexon", "Punch", "Altroz"],
    "Maruti Suzuki": ["Swift", "Baleno", "Brezza"],
    "Honda": ["City", "Amaze", "Elevate"]
};

function updateModels() {
    const brand = document.getElementById("brand").value;
    const model = document.getElementById("model");

    model.innerHTML = '<option value="">Select Model</option>';

    if (vehicleModels[brand]) {
        vehicleModels[brand].forEach(function(name) {
            const option = document.createElement("option");
            option.value = name;
            option.textContent = name;
            model.appendChild(option);
        });
    }
}

async function findVehicle() {
    const brand = document.getElementById("brand").value;
    const model = document.getElementById("model").value;
    const year = document.getElementById("year").value;
    const result = document.getElementById("vehicle-result");

    if (!brand || !model || !year) {
        result.textContent = "Please select brand, model and year.";
        return;
    }

    result.textContent = "Checking compatible parts...";

    try {
        const response = await fetch("/compatible_parts", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({brand, model, year})
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message);
        }

        result.textContent = data.parts.length
            ? "Found " + data.parts.length + " compatible parts!"
            : "No compatible parts found.";

        displayParts(data.parts);
        await loadAIRecommendations(brand, model);

    } catch (error) {
        result.textContent = "Error: " + error.message;
    }
}

async function loadAIRecommendations(brand, model) {
    try {
        const response = await fetch("/ai_recommendations", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                category: "Air Filter",
                brand: brand,
                model: model
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message);
        }

        displayAIRecommendations(data.recommendations);

    } catch (error) {
        console.error("AI Recommendation Error:", error);
    }
}

function displayParts(parts) {
    const container = document.getElementById("parts-container");

    const oldAISection = document.getElementById("ai-recommendations-section");

    if (oldAISection) {
        oldAISection.remove();
    }

    container.innerHTML = "";

    if (!parts.length) {
        container.innerHTML = "<p>No compatible parts found.</p>";
        return;
    }

    parts.forEach(function(part) {
        const card = document.createElement("div");
        card.className = "part-card";

        card.innerHTML = `
            <h3>${part.part_name}</h3>
            <p>Category: ${part.category}</p>
            <h4>₹${part.price}</h4>
            <p>Stock: ${part.stock}</p>
            <button onclick="addToCart(${part.id})">
                Add to Cart 🛒
            </button>
        `;

        container.appendChild(card);
    });
}

function displayAIRecommendations(recommendations) {
    const container = document.getElementById("parts-container");

    const oldAISection = document.getElementById("ai-recommendations-section");

    if (oldAISection) {
        oldAISection.remove();
    }

    if (!recommendations || !recommendations.length) {
        return;
    }

    const section = document.createElement("section");
    section.className = "section";
    section.id = "ai-recommendations-section";

    const heading = document.createElement("h2");
    heading.textContent = "🤖 AI Recommended Products";

    const note = document.createElement("p");
    note.textContent =
        "AI relevance suggestions. Vehicle compatibility is not verified.";
    note.style.color = "#aaaaaa";

    const cardsContainer = document.createElement("div");
    cardsContainer.className = "parts-container";

    recommendations.forEach(function(product) {
        const card = document.createElement("div");
        card.className = "part-card";

        const score = Number(product.similarity || 0);

        const title = document.createElement("h3");
        title.textContent = product.part_name;

        const category = document.createElement("p");
        category.textContent = "Category: " + product.category;

        const brand = document.createElement("p");
        brand.textContent = "Brand: " + product.brand;

        const model = document.createElement("p");
        model.textContent = "Compatible Model: " + product.compatible_model;

        const price = document.createElement("h4");
        price.textContent = "Price: ₹" + Number(product.price).toFixed(2);

        const stock = document.createElement("p");
        stock.textContent = "Available Stock: " + product.stock;

        const scoreText = document.createElement("p");
        scoreText.textContent =
            "AI Relevance Score: " + (score * 100).toFixed(1) + "%";

        const reason = document.createElement("p");
        reason.textContent =
            "Why recommended: " +
            (product.recommendation_reason || "Text similarity");

        card.appendChild(title);
        card.appendChild(category);
        card.appendChild(brand);
        card.appendChild(model);
        card.appendChild(price);
        card.appendChild(stock);
        card.appendChild(scoreText);
        card.appendChild(reason);

        cardsContainer.appendChild(card);
    });

    section.appendChild(heading);
    section.appendChild(note);
    section.appendChild(cardsContainer);

    const parentSection = container.parentElement;
    parentSection.insertAdjacentElement("afterend", section);
}

async function addToCart(partId) {
    try {
        const response = await fetch("/add_to_cart", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                part_id: partId,
                quantity: 1
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message);
        }

        alert(data.message);

    } catch (error) {
        alert("Error: " + error.message);
    }
}
