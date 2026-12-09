// EcoGreen dashboard interactions for the frontend demonstration.
// These interactions do not save data or process real transactions.

document.addEventListener("DOMContentLoaded", () => {
    const toast = document.getElementById("toast-message");
    let toastTimeout;

    function showToast(message) {
        if (!toast) {
            return;
        }

        toast.textContent = message;
        toast.classList.add("visible");
        window.clearTimeout(toastTimeout);
        toastTimeout = window.setTimeout(() => {
            toast.classList.remove("visible");
        }, 3500);
    }

    // Impact chart: the buttons switch between three demonstration datasets.
    const chartSeries = {
        points: {
            values: [0, 0, 0, 0, 0, 0, 0],
            summary: "This week: 0 pts",
            maximum: 6
        },
        distance: {
            values: [0.2, 0.4, 0.8, 0.8, 1.1, 1.3, 1.6],
            summary: "This week: 6.2 km",
            maximum: 6
        },
        co2: {
            values: [0.05, 0.1, 0.18, 0.2, 0.27, 0.32, 0.4],
            summary: "This week: 1.52 kg CO₂",
            maximum: 6
        }
    };

    const chartLine = document.getElementById("trend-line");
    const chartDots = document.getElementById("trend-dots");
    const chartSummary = document.getElementById("trend-summary");
    const chartButtons = document.querySelectorAll("[data-series]");
    const svgNamespace = "http://www.w3.org/2000/svg";

    function drawTrend(seriesName) {
        const selectedSeries = chartSeries[seriesName];

        if (!selectedSeries || !chartLine || !chartDots || !chartSummary) {
            return;
        }

        const startX = 34;
        const endX = 580;
        const topY = 24;
        const bottomY = 156;
        const rangeY = bottomY - topY;
        const highestValue = Math.max(...selectedSeries.values, 1);
        const points = selectedSeries.values.map((value, index) => {
            const x = startX + ((endX - startX) / 6) * index;
            const y = bottomY - ((value / highestValue) * rangeY * 0.82);
            return { x, y };
        });

        chartLine.setAttribute(
            "points",
            points.map((point) => `${point.x},${point.y}`).join(" ")
        );

        chartDots.replaceChildren();

        points.forEach((point) => {
            const circle = document.createElementNS(svgNamespace, "circle");
            circle.setAttribute("class", "chart-dot");
            circle.setAttribute("cx", point.x);
            circle.setAttribute("cy", point.y);
            circle.setAttribute("r", "4");
            chartDots.appendChild(circle);
        });

        chartSummary.textContent = selectedSeries.summary;
    }

    chartButtons.forEach((button) => {
        button.addEventListener("click", () => {
            const seriesName = button.dataset.series;

            chartButtons.forEach((tab) => {
                const isActive = tab === button;
                tab.classList.toggle("active", isActive);
                tab.setAttribute("aria-pressed", String(isActive));
            });

            drawTrend(seriesName);
        });
    });

    drawTrend("points");

    // Buttons that are visual previews show a clear message rather than
    // pretending that a trip, payment, or redemption has been processed.
    document.querySelectorAll("[data-demo-message]").forEach((button) => {
        button.addEventListener("click", () => {
            showToast(button.dataset.demoMessage);
        });
    });

    document.querySelectorAll("[data-trip]").forEach((button) => {
        button.addEventListener("click", () => {
            const tripType = button.dataset.trip;
            showToast(`${tripType} tracking is a visual preview. Real trip tracking will be added after the frontend is complete.`);
        });
    });

    document.querySelectorAll("[data-reward]").forEach((button) => {
        button.addEventListener("click", () => {
            showToast(`${button.dataset.reward}: redemption is not connected yet. This is sample catalogue data.`);
        });
    });

    // Transfer form validation is local only. No points are transferred.
    const transferForm = document.getElementById("transfer-form");
    const transferAmount = document.getElementById("transfer-amount");
    const transferButton = document.getElementById("transfer-submit");
    const transferHint = document.getElementById("transfer-hint");

    if (transferForm && transferAmount && transferButton && transferHint) {
        const availablePoints = Number(transferAmount.dataset.available);

        function validateTransferAmount() {
            const amount = Number(transferAmount.value);
            const isValid = Number.isInteger(amount) && amount > 0 && amount <= availablePoints;

            transferButton.disabled = !isValid;

            if (amount > availablePoints) {
                transferHint.textContent = `You only have ${availablePoints} demo points available.`;
            } else if (amount <= 0 || !Number.isInteger(amount)) {
                transferHint.textContent = "Enter a whole number greater than zero.";
            } else {
                transferHint.textContent = "Amount is within the available demo balance.";
            }

            return isValid;
        }

        transferAmount.addEventListener("input", validateTransferAmount);
        validateTransferAmount();

        transferForm.addEventListener("submit", (event) => {
            event.preventDefault();

            if (!validateTransferAmount()) {
                return;
            }

            const recipient = document.getElementById("recipient-email");

            if (!recipient.checkValidity()) {
                recipient.reportValidity();
                return;
            }

            showToast("Demo only: no EcoPoints have been transferred. Backend transfer functionality comes later.");
        });
    }

    // Share the sample impact summary using the browser's native share option
    // where available, with a clipboard fallback.
    const shareButton = document.getElementById("share-impact-button");

    if (shareButton) {
        shareButton.addEventListener("click", async () => {
            const shareText = "My EcoGreen demo impact: 55 EcoPoints, 11.6 km green distance, and 1.7 kg CO₂ saved.";

            if (navigator.share) {
                try {
                    await navigator.share({
                        title: "My EcoGreen impact",
                        text: shareText
                    });
                    return;
                } catch (error) {
                    if (error.name === "AbortError") {
                        return;
                    }
                }
            }

            if (navigator.clipboard && window.isSecureContext) {
                try {
                    await navigator.clipboard.writeText(shareText);
                    showToast("Demo impact summary copied to your clipboard.");
                    return;
                } catch (error) {
                    showToast("Sharing is unavailable in this browser session.");
                    return;
                }
            }

            showToast(shareText);
        });
    }

    // Leaflet map centred on Nairobi. The markers are deliberately labelled
    // as demonstration markers rather than real partner locations.
    const mapElement = document.getElementById("impact-map");

    if (mapElement && window.L) {
        const map = L.map(mapElement, {
            scrollWheelZoom: false
        }).setView([-1.2864, 36.8172], 12);

        L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
            maxZoom: 19,
            attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        }).addTo(map);

        const demoMarkers = [
            {
                coordinates: [-1.2864, 36.8172],
                label: "Demo reward marker 1 — sample location"
            },
            {
                coordinates: [-1.2921, 36.8219],
                label: "Demo reward marker 2 — sample location"
            }
        ];

        demoMarkers.forEach((marker) => {
            L.circleMarker(marker.coordinates, {
                radius: 8,
                color: "#eafff5",
                weight: 2,
                fillColor: "#00b981",
                fillOpacity: 0.95
            })
                .addTo(map)
                .bindPopup(marker.label);
        });

        window.setTimeout(() => {
            map.invalidateSize();
        }, 100);
    } else if (mapElement) {
        mapElement.textContent = "The map library could not load. Check your internet connection and refresh the page.";
    }
});
