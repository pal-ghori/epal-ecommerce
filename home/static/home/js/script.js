
let currentSlide = 0;

const slides = document.querySelectorAll(".slide");

function showSlide(index) {

    if (slides.length === 0) return;

    currentSlide = (index + slides.length) % slides.length;

    slides.forEach((slide, i) => {

        const isActive = i === currentSlide;

        slide.classList.toggle("active", isActive);

        slide.style.opacity = isActive ? "1" : "0";

        slide.style.pointerEvents = isActive ? "auto" : "none";
    });
}

function changeSlide(direction) {
    showSlide(currentSlide + direction);
}

// Show first slide
showSlide(0);

// Automatically change slide every 4 seconds
setInterval(() => {
    changeSlide(1);
}, 4000);
