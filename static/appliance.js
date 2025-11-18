document.addEventListener("DOMContentLoaded", () => {

    const addModal = document.getElementById("addModal");
    const editModal = document.getElementById("editModal");

    // Open/Close Add Modal
    document.getElementById("openAdd").onclick = () => addModal.setAttribute("aria-hidden", "false");
    document.getElementById("closeAdd").onclick = () => addModal.setAttribute("aria-hidden", "true");
    document.getElementById("closeEdit").onclick = () => editModal.setAttribute("aria-hidden", "true");

    // Edit button
    document.querySelectorAll(".edit-btn").forEach(btn => {
        btn.onclick = (e) => {
            const row = e.target.closest("tr");
            document.getElementById("editId").value = row.dataset.id;
            document.getElementById("editName").value = row.querySelector(".name").innerText;
            document.getElementById("editPurchase").value = row.querySelector(".purchase").innerText === "-" ? "" : row.querySelector(".purchase").innerText;
            document.getElementById("editWarranty").value = row.querySelector(".warranty").innerText === "-" ? "" : row.querySelector(".warranty").innerText;

            editModal.setAttribute("aria-hidden", "false");
        };
    });

    // Save edit via AJAX
    document.getElementById("editForm").onsubmit = async (e) => {
        e.preventDefault();

        const id = document.getElementById("editId").value;
        const data = {
            name: document.getElementById("editName").value,
            purchase: document.getElementById("editPurchase").value,
            warranty: document.getElementById("editWarranty").value
        };

        const res = await fetch(`/edit-appliance/${id}`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data)
        });

        if (res.ok) location.reload();
        else alert("Failed to update appliance");
    };

    // Search filter
    document.getElementById("searchBox").addEventListener("input", () => {
        const q = document.getElementById("searchBox").value.toLowerCase();
        document.querySelectorAll("#itemsTable tbody tr").forEach(row => {
            row.style.display = row.innerText.toLowerCase().includes(q) ? "" : "none";
        });
    });

    // Confirm delete
    document.querySelectorAll(".delete-link").forEach(a => {
        a.onclick = (e) => {
            if (!confirm("Delete this appliance?")) e.preventDefault();
        };
    });
});
