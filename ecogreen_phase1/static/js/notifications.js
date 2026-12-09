document.addEventListener("DOMContentLoaded", () => {
    const notificationList = document.querySelector("#notifications-list");

    if (!notificationList) {
        return;
    }

    notificationList.addEventListener("click", (event) => {
        const deleteButton = event.target.closest("[data-delete-notification]");

        if (!deleteButton) {
            return;
        }

        const notificationCard = deleteButton.closest(".notification-card");

        if (!notificationCard) {
            return;
        }

        notificationCard.remove();

        const remainingNotifications = notificationList.querySelectorAll(".notification-card");

        if (remainingNotifications.length === 0) {
            const emptyMessage = document.createElement("p");
            emptyMessage.className = "notifications-empty";
            emptyMessage.id = "notifications-empty";
            emptyMessage.textContent = "No notifications right now.";
            notificationList.appendChild(emptyMessage);
        }
    });
});
