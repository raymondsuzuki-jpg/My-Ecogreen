(() => {
    "use strict";

    const toast = document.getElementById("settings-toast");
    let toastTimeout;

    function showToast(message) {
        if (!toast) {
            return;
        }

        toast.textContent = message;
        toast.classList.add("is-visible");
        window.clearTimeout(toastTimeout);
        toastTimeout = window.setTimeout(() => {
            toast.classList.remove("is-visible");
        }, 3200);
    }

    const appearanceButtons = document.querySelectorAll("[data-appearance]");
    const appearanceStatus = document.getElementById("appearance-status");
    const themeColor = document.querySelector('meta[name="theme-color"]');

    function setAppearance(appearance) {
        if (!["light", "dark"].includes(appearance)) {
            return;
        }

        appearanceButtons.forEach((button) => {
            const selected = button.dataset.appearance === appearance;
            button.setAttribute("aria-pressed", String(selected));
        });

        document.documentElement.dataset.ecogreenAppearance = appearance;

        if (themeColor) {
            themeColor.content = appearance === "light" ? "#FAF9F6" : "#090d0b";
        }

        if (appearanceStatus) {
            appearanceStatus.textContent = `${appearance[0].toUpperCase()}${appearance.slice(1)} appearance selected. This preference is saved on this device.`;
        }

        try {
            localStorage.setItem("ecogreenAppearance", appearance);
        } catch (error) {
            showToast("Appearance changed for this session, but could not be saved on this device.");
        }
    }

    let savedAppearance = "light";
    try {
        const storedAppearance = localStorage.getItem("ecogreenAppearance");
        if (["light", "dark"].includes(storedAppearance)) {
            savedAppearance = storedAppearance;
        }
    } catch (error) {
        // Keep the default preference when browser storage is unavailable.
    }
    setAppearance(savedAppearance);

    appearanceButtons.forEach((button) => {
        button.addEventListener("click", () => {
            setAppearance(button.dataset.appearance);
        });
    });

    const trackingToggle = document.getElementById("auto-tracking-toggle");
    const trackingStatus = document.getElementById("tracking-status");

    if (trackingToggle) {
        try {
            trackingToggle.checked = localStorage.getItem("ecogreenAutoTracking") === "true";
        } catch (error) {
            trackingToggle.checked = false;
        }

        function updateTrackingStatus() {
            const enabled = trackingToggle.checked;
            if (trackingStatus) {
                trackingStatus.textContent = enabled
                    ? "Auto-tracking preference is on. GPS trip tracking is not connected yet."
                    : "Auto-tracking is off.";
            }

            try {
                localStorage.setItem("ecogreenAutoTracking", String(enabled));
            } catch (error) {
                showToast("The preference changed for this session, but could not be saved.");
            }
        }

        updateTrackingStatus();
        trackingToggle.addEventListener("change", updateTrackingStatus);
    }

    const ratingButtons = document.querySelectorAll("[data-rating]");
    let selectedRating = 0;

    ratingButtons.forEach((button) => {
        button.addEventListener("click", () => {
            selectedRating = Number(button.dataset.rating);
            ratingButtons.forEach((ratingButton) => {
                const active = Number(ratingButton.dataset.rating) <= selectedRating;
                ratingButton.classList.toggle("is-selected", active);
                ratingButton.textContent = active ? "★" : "☆";
                ratingButton.setAttribute("aria-pressed", String(Number(ratingButton.dataset.rating) === selectedRating));
            });
        });
    });

    const feedbackForm = document.getElementById("settings-feedback-form");
    const feedbackStatus = document.getElementById("feedback-status");
    const csrfToken = document.querySelector('meta[name="csrf-token"]')?.content || "";

    if (feedbackForm) {
        feedbackForm.addEventListener("submit", async (event) => {
            event.preventDefault();

            const message = document.getElementById("feedback-message");
            const publicFeedback = document.getElementById("feedback-public");
            if (!selectedRating && !message.value.trim()) {
                showToast("Choose a star rating or enter feedback first.");
                return;
            }

            const submitButton = feedbackForm.querySelector('button[type="submit"]');
            submitButton.disabled = true;
            if (feedbackStatus) {
                feedbackStatus.textContent = "Saving your feedback...";
            }

            try {
                const response = await fetch("/api/feedback", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "X-CSRF-Token": csrfToken
                    },
                    body: JSON.stringify({
                        rating: selectedRating || null,
                        message: message.value.trim(),
                        is_public: publicFeedback.checked
                    })
                });
                const result = await response.json();
                if (!response.ok) {
                    throw new Error(result.error || "Feedback could not be saved.");
                }

                if (feedbackStatus) {
                    feedbackStatus.textContent = result.message;
                }
                feedbackForm.reset();
                selectedRating = 0;
                ratingButtons.forEach((button) => {
                    button.classList.remove("is-selected");
                    button.textContent = "☆";
                    button.setAttribute("aria-pressed", "false");
                });
                showToast("Your feedback has been saved.");
            } catch (error) {
                if (feedbackStatus) {
                    feedbackStatus.textContent = error.message;
                }
                showToast(error.message);
            } finally {
                submitButton.disabled = false;
            }
        });
    }

    document.querySelectorAll("[data-settings-action]").forEach((button) => {
        button.addEventListener("click", () => {
            const action = button.dataset.settingsAction;
            showToast(`${action} will be connected when account and support features are built.`);
        });
    });

    const deleteAccountButton = document.getElementById("delete-account-button");
    const deleteAccountStatus = document.getElementById("delete-account-status");

    if (deleteAccountButton) {
        deleteAccountButton.addEventListener("click", () => {
            const confirmed = window.confirm("Account deletion is not connected in this frontend demo. Continue to see the status message?");
            if (!confirmed) {
                return;
            }

            if (deleteAccountStatus) {
                deleteAccountStatus.textContent = "No account was deleted. Account deletion requires the authentication and database backend.";
            }
            showToast("Account deletion is not available in the frontend demo.");
        });
    }
})();
