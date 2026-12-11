const root = document.documentElement;
const themeKey = "student-success-theme";
let savedTheme;
try {
    savedTheme = localStorage.getItem(themeKey) ?? localStorage.getItem("theme");
} catch {
    // Storage may be blocked by the browser.
}
root.dataset.theme = ["light", "dark"].includes(savedTheme)
    ? savedTheme
    : matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";

document.addEventListener("DOMContentLoaded", () => {
    const button = document.querySelector("#theme");
    function update() {
        button.textContent = root.dataset.theme === "dark" ? button.dataset.light : button.dataset.dark;
    }
    button.addEventListener("click", () => {
        root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
        try {
            localStorage.setItem(themeKey, root.dataset.theme);
        } catch {
            // The toggle still applies to this page.
        }
        update();
    });
    update();
});
