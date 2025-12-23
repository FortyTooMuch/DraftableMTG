let sortDirection = {};

function sortTable(columnIndex) {
    const table = document.querySelector("table");
    const tbody = table.tBodies[0];
    const rows = Array.from(tbody.rows);

    // Toggle sort direction
    sortDirection[columnIndex] = !sortDirection[columnIndex];
    const direction = sortDirection[columnIndex] ? 1 : -1;

    const sortedRows = rows.sort((a, b) => {
        let A = a.cells[columnIndex].innerText.trim();
        let B = b.cells[columnIndex].innerText.trim();

        let numA = parseFloat(A.replace(",", "."));
        let numB = parseFloat(B.replace(",", "."));

        if (!isNaN(numA) && !isNaN(numB)) {
            return (numA - numB) * direction;
        }

        return A.localeCompare(B) * direction;
    });

    tbody.innerHTML = "";
    sortedRows.forEach(row => tbody.appendChild(row));
}
