// ==============================
// Plant Disease Detection
// script.js
// ==============================

// ---------- Elements ----------
const imageInput = document.getElementById("image");
const form = document.querySelector("form");
const button = document.querySelector("button");
const hero = document.querySelector(".hero");

// ==============================
// Create Image Preview
// ==============================
const preview = document.createElement("img");
preview.style.width = "250px";
preview.style.marginTop = "20px";
preview.style.display = "none";
preview.style.borderRadius = "15px";
preview.style.boxShadow = "0 5px 15px rgba(0,0,0,.2)";
imageInput.parentNode.appendChild(preview);

// ==============================
// Image Preview
// ==============================
imageInput.addEventListener("change", function () {
    const file = this.files[0];
    if (!file) return;
    // File Validation
    const allowed = ["image/jpeg", "image/png", "image/jpg"];
    if (!allowed.includes(file.type)) {
        alert("Please upload JPG or PNG image.");
        imageInput.value = "";
        preview.style.display = "none";
        return;
    }
    // Max Size = 5MB
    if (file.size > 5 * 1024 * 1024) {
        alert("Image size should be below 5 MB.");
        imageInput.value = "";
        preview.style.display = "none";
        return;
    }
    const reader = new FileReader();
    reader.onload = function (e) {
        preview.src = e.target.result;
        preview.style.display = "block";
    };
    reader.readAsDataURL(file);
});

// ==============================
// Drag & Drop
// ==============================
const uploadBox = document.querySelector(".upload");
uploadBox.addEventListener("dragover", function (e) {
    e.preventDefault();
    uploadBox.style.background = "#d8ffd8";
});

uploadBox.addEventListener("dragleave", function () {
    uploadBox.style.background = "white";
});

uploadBox.addEventListener("drop", function (e) {
    e.preventDefault();
    uploadBox.style.background = "white";
    imageInput.files = e.dataTransfer.files;
    imageInput.dispatchEvent(new Event("change"));
});

// ==============================
// Loading Button
// ==============================
form.addEventListener("submit", function () {
    button.disabled = true;
    button.innerHTML = "Detecting Disease...";
});

// ==============================
// Fade Animation
// ==============================
window.onload = function () {
    hero.style.opacity = "0";
    hero.style.transform = "translateY(30px)";
    setTimeout(() => {
        hero.style.transition = "1s";
        hero.style.opacity = "1";
        hero.style.transform = "translateY(0px)";
    }, 200);
};

// ==============================
// Hover Animation
// ==============================
button.addEventListener("mouseover", function () {
    button.style.transform = "scale(1.03)";
});

button.addEventListener("mouseleave", function () {
    button.style.transform = "scale(1)";
});