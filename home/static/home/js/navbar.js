const menuButton = document.getElementById("mobile-menu-button");
const mobileMenu = document.getElementById("mobile-menu");

const openIcon = document.getElementById("menu-open-icon");
const closeIcon = document.getElementById("menu-close-icon");

if (menuButton && mobileMenu) {

    menuButton.addEventListener("click", function () {

        const isOpen = !mobileMenu.classList.contains("hidden");

        mobileMenu.classList.toggle("hidden");

        openIcon.classList.toggle("hidden");
        closeIcon.classList.toggle("hidden");

        menuButton.setAttribute("aria-expanded", String(!isOpen));

        menuButton.setAttribute(
            "aria-label",
            isOpen ? "Open navigation menu" : "Close navigation menu"
        );
    });

    // Close menu after clicking a navigation link
    mobileMenu.querySelectorAll("a").forEach(function (link) {

        link.addEventListener("click", function () {
            mobileMenu.classList.add("hidden");
            openIcon.classList.remove("hidden");
            closeIcon.classList.add("hidden");

            menuButton.setAttribute("aria-expanded", "false");
            menuButton.setAttribute("aria-label", "Open navigation menu");
        });

    });

}