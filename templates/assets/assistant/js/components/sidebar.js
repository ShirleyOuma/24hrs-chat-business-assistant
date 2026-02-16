// sidebar.js
document.addEventListener("DOMContentLoaded", () => {
    const links = document.querySelectorAll(".db-sidebar a");
    links.forEach(link => {
        link.addEventListener("click", (e) => {
            e.preventDefault();
            alert(`Clicked: ${link.textContent}`);
        });
    });
});
