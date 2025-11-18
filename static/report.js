document.addEventListener("DOMContentLoaded", () => {

    const downloadCSV = document.getElementById("downloadCSV");
    const downloadPDF = document.getElementById("downloadPDF");

    function tableToCSV() {
        let csv = "";
        const tables = document.querySelectorAll(".report-table");
        tables.forEach(table => {
            csv += table.previousElementSibling.innerText + "\n"; // section title
            const rows = table.querySelectorAll("tr");
            rows.forEach(row => {
                const cols = row.querySelectorAll("th, td");
                const rowData = [];
                cols.forEach(col => rowData.push(col.innerText));
                csv += rowData.join(",") + "\n";
            });
            csv += "\n";
        });
        return csv;
    }

    downloadCSV.addEventListener("click", () => {
        const csv = tableToCSV();
        const blob = new Blob([csv], { type: "text/csv" });
        const link = document.createElement("a");
        link.href = URL.createObjectURL(blob);
        link.download = "inventory_report.csv";
        link.click();
    });

    downloadPDF.addEventListener("click", () => {
        const { jsPDF } = window.jspdf;
        const doc = new jsPDF();
        let y = 10;

        document.querySelectorAll(".report-section").forEach(section => {
            const title = section.querySelector("h3").innerText;
            doc.setFontSize(14);
            doc.text(title, 10, y);
            y += 6;

            const table = section.querySelector("table");
            const rows = table.querySelectorAll("tr");
            rows.forEach((row, i) => {
                const rowText = Array.from(row.querySelectorAll("th, td"))
                                     .map(td => td.innerText)
                                     .join(" | ");
                doc.setFontSize(i===0?12:10);
                doc.text(rowText, 10, y);
                y += 6;
                if(y > 280){ doc.addPage(); y = 10; }
            });
            y += 6;
        });

        doc.save("inventory_report.pdf");
    });

});
