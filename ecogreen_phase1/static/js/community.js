"use strict";

const communityForm = document.querySelector("#community-post-form");
const communityFeed = document.querySelector("#community-feed");
const messageInput = document.querySelector("#post-message");
const categoryInput = document.querySelector("#post-category");
const photoInput = document.querySelector("#post-photo");
const photoFileName = document.querySelector("#photo-file-name");
const communityFormStatus = document.querySelector("#community-form-status");
const csrfToken = document.querySelector('meta[name="csrf-token"]')?.content || "";

const categoryClasses = {
    "Tree Planting": "tree-planting",
    "Energy Saving": "energy-saving",
    "Waste Reduction": "waste-reduction",
    "Water Conservation": "water-conservation"
};

async function sendRequest(url, options = {}) {
    const response = await fetch(url, {
        ...options,
        headers: {
            "X-CSRF-Token": csrfToken,
            ...(options.headers || {})
        }
    });

    let result;
    try {
        result = await response.json();
    } catch (error) {
        throw new Error("The server returned an unexpected response. Refresh and try again.");
    }

    if (!response.ok) {
        throw new Error(result.error || "Something went wrong. Please try again.");
    }

    return result;
}

function createCommentElement(comment) {
    const article = document.createElement("article");
    article.className = "community-comment";

    const author = document.createElement("strong");
    author.textContent = comment.author_name;

    const body = document.createElement("p");
    body.textContent = comment.body;

    const time = document.createElement("small");
    time.textContent = comment.time_label;

    article.append(author, body, time);
    return article;
}

function createPostElement(post) {
    const article = document.createElement("article");
    article.className = "community-post";
    article.setAttribute("data-post-card", "");
    article.dataset.postId = String(post.id);

    const header = document.createElement("header");
    header.className = "post-header";

    const avatar = document.createElement("div");
    avatar.className = "post-avatar";
    avatar.setAttribute("aria-hidden", "true");
    avatar.textContent = post.initial;

    const author = document.createElement("div");
    author.className = "post-author";

    const authorName = document.createElement("strong");
    authorName.textContent = post.author_name;

    const time = document.createElement("small");
    time.textContent = post.time;

    author.append(authorName, time);

    const category = document.createElement("span");
    category.className = `category-pill category-${categoryClasses[post.category] || "tree-planting"}`;
    category.textContent = post.category;
    header.append(avatar, author, category);

    const message = document.createElement("p");
    message.className = "post-message";
    message.textContent = post.message;

    article.append(header, message);

    if (post.photo_url) {
        const photo = document.createElement("img");
        photo.className = "post-photo";
        photo.src = post.photo_url;
        photo.alt = `Photo attached to ${post.author_name}'s green action`;
        article.append(photo);
    }

    const footer = document.createElement("footer");
    footer.className = "post-footer";

    const likeButton = document.createElement("button");
    likeButton.className = "like-button";
    likeButton.type = "button";
    likeButton.setAttribute("data-like-button", "");
    likeButton.dataset.likeUrl = `/api/community/posts/${post.id}/like`;
    likeButton.setAttribute("aria-pressed", String(post.liked_by_user));

    const heart = document.createElement("span");
    heart.className = "like-heart";
    heart.setAttribute("aria-hidden", "true");
    heart.textContent = post.liked_by_user ? "♥" : "♡";

    const likeCount = document.createElement("span");
    likeCount.className = "like-count";
    likeCount.textContent = String(post.likes);
    likeButton.append(heart, likeCount);

    const commentToggle = document.createElement("button");
    commentToggle.className = "comment-toggle-button";
    commentToggle.type = "button";
    commentToggle.setAttribute("data-comment-toggle", "");
    commentToggle.setAttribute("aria-expanded", "false");
    commentToggle.innerHTML = '<span aria-hidden="true">▤</span>';

    const commentCount = document.createElement("span");
    commentCount.className = "comment-count";
    commentCount.textContent = String(post.comment_count);
    const commentsLabel = document.createElement("span");
    commentsLabel.textContent = "Comments";
    commentToggle.append(commentCount, commentsLabel);

    footer.append(likeButton, commentToggle);
    article.append(footer);

    const commentsPanel = document.createElement("section");
    commentsPanel.className = "post-comments";
    commentsPanel.setAttribute("data-comments-panel", "");
    commentsPanel.hidden = true;

    const commentsList = document.createElement("div");
    commentsList.className = "comments-list";
    commentsList.setAttribute("data-comments-list", "");
    commentsPanel.append(commentsList);

    const commentForm = document.createElement("form");
    commentForm.className = "comment-form";
    commentForm.setAttribute("data-comment-form", "");
    commentForm.dataset.commentUrl = `/api/community/posts/${post.id}/comments`;

    const commentInput = document.createElement("input");
    commentInput.type = "text";
    commentInput.name = "body";
    commentInput.maxLength = 500;
    commentInput.placeholder = "Write a comment...";
    commentInput.required = true;

    const commentButton = document.createElement("button");
    commentButton.type = "submit";
    commentButton.textContent = "Send";

    commentForm.append(commentInput, commentButton);

    const commentStatus = document.createElement("p");
    commentStatus.className = "comment-status";
    commentStatus.setAttribute("data-comment-status", "");
    commentStatus.setAttribute("role", "status");

    commentsPanel.append(commentForm, commentStatus);
    article.append(commentsPanel);

    return article;
}

if (photoInput && photoFileName) {
    photoInput.addEventListener("change", function () {
        const selectedFile = photoInput.files[0];
        photoFileName.textContent = selectedFile ? selectedFile.name : "";
    });
}

if (communityFeed) {
    communityFeed.addEventListener("click", async function (event) {
        const likeButton = event.target.closest("[data-like-button]");
        if (likeButton) {
            if (likeButton.disabled) {
                return;
            }

            likeButton.disabled = true;
            try {
                const result = await sendRequest(likeButton.dataset.likeUrl, {
                    method: "POST"
                });
                likeButton.setAttribute("aria-pressed", String(result.liked));
                likeButton.querySelector(".like-count").textContent = String(result.like_count);
                likeButton.querySelector(".like-heart").textContent = result.liked ? "♥" : "♡";
            } catch (error) {
                window.alert(error.message);
            } finally {
                likeButton.disabled = false;
            }
            return;
        }

        const commentToggle = event.target.closest("[data-comment-toggle]");
        if (commentToggle) {
            const post = commentToggle.closest("[data-post-card]");
            const panel = post.querySelector("[data-comments-panel]");
            const isExpanded = commentToggle.getAttribute("aria-expanded") === "true";
            commentToggle.setAttribute("aria-expanded", String(!isExpanded));
            panel.hidden = isExpanded;
        }
    });

    communityFeed.addEventListener("submit", async function (event) {
        const commentForm = event.target.closest("[data-comment-form]");
        if (!commentForm) {
            return;
        }

        event.preventDefault();
        const input = commentForm.querySelector('input[name="body"]');
        const submitButton = commentForm.querySelector('button[type="submit"]');
        const status = commentForm.parentElement.querySelector("[data-comment-status]");
        const body = input.value.trim();

        if (!body) {
            input.focus();
            return;
        }

        submitButton.disabled = true;
        if (status) {
            status.textContent = "Sending comment...";
        }

        try {
            const result = await sendRequest(commentForm.dataset.commentUrl, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ body })
            });

            const list = commentForm.parentElement.querySelector("[data-comments-list]");
            list.append(createCommentElement(result.comment));
            const post = commentForm.closest("[data-post-card]");
            post.querySelector(".comment-count").textContent = String(result.comment_count);
            input.value = "";
            if (status) {
                status.textContent = "Comment saved.";
            }
        } catch (error) {
            if (status) {
                status.textContent = error.message;
            }
        } finally {
            submitButton.disabled = false;
        }
    });
}

if (communityForm && communityFeed && messageInput && categoryInput) {
    communityForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const message = messageInput.value.trim();
        if (!message) {
            messageInput.focus();
            return;
        }

        const submitButton = communityForm.querySelector('button[type="submit"]');
        submitButton.disabled = true;
        if (communityFormStatus) {
            communityFormStatus.textContent = "Saving your post...";
        }

        try {
            const result = await sendRequest(communityForm.dataset.createUrl, {
                method: "POST",
                body: new FormData(communityForm)
            });

            const emptyMessage = communityFeed.querySelector(".community-empty");
            if (emptyMessage) {
                emptyMessage.remove();
            }

            communityFeed.prepend(createPostElement(result.post));
            communityForm.reset();
            if (photoFileName) {
                photoFileName.textContent = "";
            }
            if (communityFormStatus) {
                communityFormStatus.textContent = "Your action has been saved.";
            }
            messageInput.focus();
        } catch (error) {
            if (communityFormStatus) {
                communityFormStatus.textContent = error.message;
            }
        } finally {
            submitButton.disabled = false;
        }
    });
}
