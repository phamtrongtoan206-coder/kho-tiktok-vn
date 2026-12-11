document.addEventListener("DOMContentLoaded", () => {
    const loader = document.getElementById("page-loader");
    if (loader) {
        setTimeout(() => loader.classList.add("hidden"), 250);
    }

    const menuToggle = document.getElementById("menu-toggle");
    const navLinks = document.getElementById("nav-links");
    if (menuToggle && navLinks) {
        menuToggle.addEventListener("click", () => navLinks.classList.toggle("open"));
    }

    document.querySelectorAll(".fav-form").forEach((form) => {
        form.addEventListener("submit", async (e) => {
            e.preventDefault();
            try {
                const res = await fetch(form.action, {
                    method: "POST",
                    headers: { "X-Requested-With": "XMLHttpRequest" },
                });
                if (res.redirected) {
                    window.location.href = res.url;
                    return;
                }
                const data = await res.json();
                const btn = form.querySelector(".fav-btn");
                if (btn) btn.classList.toggle("active", data.favorited);
            } catch (err) {
                form.submit();
            }
        });
    });
});

function openEditModal(id, category, followers, likes, price, status, available, featured, description,username) {
    const modal = document.getElementById("edit-modal");
    const form = document.getElementById("edit-form");
    form.action = `/admin/products/edit/${id}`;
    document.getElementById("edit-category").value = category;
    document.getElementById("edit-followers").value = followers;
    document.getElementById("edit-likes").value = likes;
    document.getElementById("edit-price").value = price;
    document.getElementById("edit-status").value = status;
    document.getElementById("edit-available").checked = available;
    document.getElementById("edit-featured").checked = featured;
    document.getElementById("edit-description").value = description;
    document.getElementById("edit-username").value = username;
    modal.classList.add("open");
}

function closeEditModal() {
    const modal = document.getElementById("edit-modal");
    if (modal) modal.classList.remove("open");
}