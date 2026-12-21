const activeWork = document.getElementById("active-work");
activeWork.addEventListener("change", () => {
    window.location.assign(activeWork.value);
});

const editHistory = document.getElementById("edit-history");
const historyArea = document.getElementById("history-area");
editHistory.addEventListener("click", () => {
    historyArea.hidden = !historyArea.hidden;
    editHistory.setAttribute("aria-expanded", String(!historyArea.hidden));
    if (!historyArea.hidden) document.getElementById("history-text").focus();
});

const statusSelect = document.getElementById("status");
const completedDate = document.getElementById("completed-date");
statusSelect.addEventListener("change", () => {
    if (statusSelect.value === "완료" && !completedDate.value) {
        const today = new Date();
        const dateParts = [
            today.getFullYear(),
            String(today.getMonth() + 1).padStart(2, "0"),
            String(today.getDate()).padStart(2, "0")
        ];
        completedDate.value = dateParts.join("-");
    }
});
