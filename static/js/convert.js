(() => {
    "use strict";

    const pointsInput = document.getElementById("points-input");
    const currencyOutput = document.getElementById("currency-output");
    const availablePointsElement = document.getElementById("available-points");
    const convertError = document.getElementById("convert-error");
    const buyFreezeButton = document.getElementById("buy-freeze");
    const streakFeedback = document.getElementById("streak-feedback");

    if (!pointsInput || !currencyOutput || !availablePointsElement) {
        return;
    }

    const exchangeRate = 1.45;
    const freezeCost = Number(buyFreezeButton?.dataset.cost || 20);
    let availablePoints = Number(availablePointsElement.textContent.trim());
    let freezePurchased = false;

    const formatMoney = (amount) => amount.toLocaleString("en-KE", {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    });

    const updateConverter = () => {
        const rawValue = pointsInput.value.trim();
        const points = Number(rawValue);

        if (rawValue === "" || !Number.isFinite(points) || points < 0) {
            convertError.textContent = "Enter a valid number of EcoPoints (zero or more).";
            convertError.hidden = false;
            currencyOutput.textContent = "—";
            return;
        }

        convertError.hidden = true;
        currencyOutput.textContent = formatMoney(points * exchangeRate);
    };

    const updateBalance = () => {
        availablePointsElement.textContent = String(availablePoints);

        if (buyFreezeButton) {
            buyFreezeButton.disabled = freezePurchased || availablePoints < freezeCost;
            buyFreezeButton.textContent = freezePurchased
                ? "Purchased"
                : availablePoints < freezeCost
                    ? "Not enough points"
                    : `Buy · ${freezeCost} pts`;
        }
    };

    pointsInput.addEventListener("input", updateConverter);

    if (buyFreezeButton) {
        buyFreezeButton.addEventListener("click", () => {
            if (freezePurchased || availablePoints < freezeCost) {
                return;
            }

            availablePoints -= freezeCost;
            freezePurchased = true;
            availablePointsElement.textContent = String(availablePoints);
            streakFeedback.textContent = "Streak Freeze added to your demo inventory. Your balance has been updated for this session only.";
            updateBalance();
            updateConverter();
        });
    }

    updateConverter();
    updateBalance();
})();
