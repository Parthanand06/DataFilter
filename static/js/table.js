let currentFilters = {};     // { COLUMN: [values] }
let columnValues = {};      // { COLUMN: Set(values) }

/**
 * Initial load
 */
document.addEventListener("DOMContentLoaded", function () {
    loadData([]);
});


function loadData(filters = []) {
    fetch("/data", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ filters })
    })
    .then(res => res.json())
    .then(data => renderTable(data))
    .catch(err => {
        console.error("Error loading data:", err);
    });
}

/**
 * Render table + header filters
 */
function renderTable(data) {
    const table = document.getElementById("data-table");
    const thead = table.querySelector("thead");
    const tbody = table.querySelector("tbody");

    thead.innerHTML = "";
    tbody.innerHTML = "";

    if (!data || data.length === 0) {
        return;
    }

    const columns = Object.keys(data[0]);

    // Collect distinct values
    columnValues = {};
    columns.forEach(col => columnValues[col] = new Set());

    data.forEach(row => {
        columns.forEach(col => {
            if (row[col] !== null) {
                columnValues[col].add(String(row[col]));
            }
        });
    });

    // Header row
    const headerRow = document.createElement("tr");
    columns.forEach(col => {
        const th = document.createElement("th");
        th.style.position = "relative";
        th.innerHTML = `
            ${col}
            <span style="cursor:pointer; float:right;"
                  onclick="openFilter('${col}', this)">▼</span>
        `;
        headerRow.appendChild(th);
    });
    thead.appendChild(headerRow);

    // Data rows
    data.forEach(row => {
        const tr = document.createElement("tr");
        columns.forEach(col => {
            const td = document.createElement("td");
            td.textContent = row[col] ?? "";
            tr.appendChild(td);
        });
        tbody.appendChild(tr);
    });
}

/**
 * Open Excel-like filter popup
 */
function openFilter(column, iconEl) {

    closePopup();

    const popup = document.createElement("div");
    popup.addEventListener("click", function (e) {
    e.stopPropagation();
});
    popup.className = "filter-popup";
    popup.style.position = "absolute";
    popup.style.top = "100%";
    popup.style.right = "0";
    popup.style.background = "#fff";
    popup.style.border = "1px solid #ccc";
    popup.style.padding = "8px";
    popup.style.zIndex = 1000;
    popup.style.maxHeight = "220px";
    popup.style.overflow = "auto";

    const selected = currentFilters[column] || [];

    // Select all checkbox
    const selectAll = document.createElement("input");
    selectAll.type = "checkbox";
    selectAll.checked = selected.length === columnValues[column].size;

    selectAll.onchange = function () {
        popup.querySelectorAll("input.value-box").forEach(cb => {
            cb.checked = selectAll.checked;
        });
    };

    popup.appendChild(selectAll);
    popup.appendChild(document.createTextNode(" Select All"));
    popup.appendChild(document.createElement("hr"));

    // Values
    columnValues[column].forEach(val => {
        const label = document.createElement("label");
        label.style.display = "block";

        const checkbox = document.createElement("input");
        checkbox.type = "checkbox";
        checkbox.className = "value-box";
        checkbox.value = val;
        checkbox.checked = selected.includes(val);

        label.appendChild(checkbox);
        label.appendChild(document.createTextNode(" " + val));
        popup.appendChild(label);
    });

    const applyBtn = document.createElement("button");
    applyBtn.textContent = "Apply";
    applyBtn.style.marginTop = "6px";

    applyBtn.onclick = function () {
        const checked = [...popup.querySelectorAll(".value-box:checked")]
                            .map(cb => cb.value);

        if (checked.length > 0) {
            currentFilters[column] = checked;
        } else {
            delete currentFilters[column];
        }

        closePopup();
        applyFilters();
    };

    popup.appendChild(applyBtn);

    iconEl.parentElement.appendChild(popup);

    // Close on outside click
    setTimeout(() => {
        document.addEventListener("click", closePopup, { once: true });
    }, 0);
}

/**
 * Close any open popup
 */
function closePopup() {
    document.querySelectorAll(".filter-popup").forEach(e => e.remove());
}

/**
 * Apply all active filters
 */
function applyFilters() {
    const filters = Object.keys(currentFilters).map(col => ({
        column: col,
        operator: "IN",
        value: currentFilters[col]
    }));

    loadData(filters);
}

/**
 * Download CSV with same filters
 */
function downloadCSV() {
    const filters = Object.keys(currentFilters).map(col => ({
        column: col,
        operator: "IN",
        value: currentFilters[col]
    }));

    fetch("/download", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ filters })
    })
    .then(res => res.blob())
    .then(blob => {
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "data.csv";
        a.click();
        window.URL.revokeObjectURL(url);
    });
}
