"use strict";

const communityForm = document.querySelector("#community-post-form");
const communityFeed = document.querySelector("#community-feed");
const messageInput = document.querySelector("#post-message");
const categoryInput = document.querySelector("#post-category");
const photoInput = document.querySelector("#post-photo");
const photoFileName = document.querySelector("#photo-file-name");

const currentUsername = "raymondkioko2010";

const categoryClasses = {
    "Tree Planting": "tree-planting",
    "Energy Saving": "energy-saving",
    "Waste Reduction": "waste-reduction",
    "Water Conservation": "water-conservation"
};

if (photoInput && photoFileName) {
    photoInput.addEventListener("change", function () {
        const selectedFile = photoInput.files[0];
        photoFileName.textContent = selectedFile ? selectedFile.name : "";
    });
}

if (communityFeed) {
    communityFeed.addEventListener("click", function (event) {
        const likeButton = event.target.closest("[data-like-button]");

        if (!likeButton) {
            return;
        }

        const countElement = likeButton.querySelector(".like-count");
        const heartElement = likeButton.querySelector(".like-heart");
        const currentlyLiked = likeButton.getAttribute("aria-pressed") === "true";
        const currentCount = Number.parseInt(countElement.textContent, 10) || 0;
        const nextLikedState = !currentlyLiked;
        const nextCount = nextLikedState ? currentCount + 1 : Math.max(0, currentCount - 1);

        likeButton.setAttribute("aria-pressed", String(nextLikedState));
        countElement.textContent = String(nextCount);
        heartElement.textContent = nextLikedState ? "♥" : "♡";
    });
}

function createPostElement(post) {
    const article = document.createElement("article");
    article.className = "community-post";
    article.setAttribute("data-post-card", "");

    const header = document.createElement("header");
    header.className = "post-header";

    const avatar = document.createElement("div");
    avatar.className = "post-avatar";
    avatar.setAttribute("aria-hidden", "true");
    avatar.textContent = post.name.charAt(0).toUpperCase();

    const author = document.createElement("div");
    author.className = "post-author";

    const authorName = document.createElement("strong");
    authorName.textContent = post.name;

    const time = document.createElement("small");
    time.textContent = "Just now";

    author.append(authorName, time);

    const category = document.createElement("span");
    category.className = `category-pill category-${categoryClasses[post.category]}`;
    category.textContent = post.category;

    header.append(avatar, author, category);

    const message = document.createElement("p");
    message.className = "post-message";
    message.textContent = post.message;

    article.append(header, message);

    if (post.photoUrl) {
        const photo = document.createElement("img");
        photo.className = "post-photo";
        photo.src = post.photoUrl;
        photo.alt = `Photo attached to ${post.name}'s green action`;
        article.append(photo);
    }

    const footer = document.createElement("footer");
    footer.className = "post-footer";

    const likeButton = document.createElement("button");
    likeButton.className = "like-button";
    likeButton.type = "button";
    likeButton.setAttribute("data-like-button", "");
    likeButton.setAttribute("aria-pressed", "false");

    const heart = document.createElement("span");
    heart.className = "like-heart";
    heart.setAttribute("aria-hidden", "true");
    heart.textContent = "♡";

    const count = document.createElement("span");
    count.className = "like-count";
    count.textContent = "0";

    likeButton.append(heart, count);
    footer.append(likeButton);
    article.append(footer);

    return article;
}

if (communityForm && communityFeed && messageInput && categoryInput) {
    communityForm.addEventListener("submit", function (event) {
        event.preventDefault();

        const message = messageInput.value.trim();

        if (!message) {
            messageInput.focus();
            return;
        }

        const selectedPhoto = photoInput ? photoInput.files[0] : null;
        const photoUrl = selectedPhoto ? URL.createObjectURL(selectedPhoto) : null;

        const newPost = createPostElement({
            name: currentUsername,
            category: categoryInput.value,
            message: message,
            photoUrl: photoUrl
        });

        communityFeed.prepend(newPost);
        communityForm.reset();

        if (photoFileName) {
            photoFileName.textContent = "";
        }

        messageInput.focus();
    });
}
