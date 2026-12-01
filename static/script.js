
// =====================================
// AI PROJECT MANAGEMENT HUB
// SEARCH AND PRIORITY FILTER
// =====================================

document.addEventListener("DOMContentLoaded", function () {

    const searchInput = document.getElementById("searchInput");
    const priorityFilter = document.getElementById("priorityFilter");

    function filterTasks() {

        const searchText = searchInput
            ? searchInput.value.toLowerCase().trim()
            : "";

        const selectedPriority = priorityFilter
            ? priorityFilter.value
            : "all";

        const taskCards = document.querySelectorAll(".task-card");

        taskCards.forEach(card => {

            const cardText = card.innerText.toLowerCase();
            const cardPriority = card.dataset.priority;

            const matchesSearch = cardText.includes(searchText);

            const matchesPriority =
                selectedPriority === "all" ||
                cardPriority === selectedPriority;

            card.style.display =
                matchesSearch && matchesPriority ? "flex" : "none";
        });
    }

    if (searchInput) {
        searchInput.addEventListener("input", filterTasks);
    }

    if (priorityFilter) {
        priorityFilter.addEventListener("change", filterTasks);
    }

});
