// grocery.js - simple modal + search + edit helpers

document.addEventListener("DOMContentLoaded", () => {
  // Elements
  const addModal = document.getElementById("addModal");
  const editModal = document.getElementById("editModal");
  const openAdd = document.getElementById("openAdd");
  const closeAdd = document.getElementById("closeAdd");
  const closeEdit = document.getElementById("closeEdit");
  const searchBox = document.getElementById("searchBox");
  const itemsTable = document.getElementById("itemsTable").querySelector("tbody");

  // Open / close add modal
  openAdd.addEventListener("click", () => addModal.setAttribute("aria-hidden", "false"));
  closeAdd.addEventListener("click", () => addModal.setAttribute("aria-hidden", "true"));

  // Open / close edit modal
  closeEdit.addEventListener("click", () => editModal.setAttribute("aria-hidden", "true"));

  // Click Edit -> populate edit modal
  document.querySelectorAll(".edit-btn").forEach(btn => {
    btn.addEventListener("click", (e) => {
      const tr = e.target.closest("tr");
      const id = tr.dataset.id;
      const name = tr.querySelector(".name").innerText.trim();
      const qty = tr.querySelector(".qty").innerText.trim();
      const expiry = tr.querySelector(".expiry").innerText.trim();
      // set fields
      document.getElementById("editId").value = id;
      document.getElementById("editItem").value = name;
      document.getElementById("editQty").value = qty === '-' ? '' : qty;
      // expiry may be '-' or formatted; if it's YYYY-MM-DD then set
      document.getElementById("editExpiry").value = expiry === '-' ? '' : expiry;
      editModal.setAttribute("aria-hidden", "false");
    });
  });

  // Handle edit form submit via AJAX (requires backend /edit-grocery/<id>)
  document.getElementById("editForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const id = document.getElementById("editId").value;
    const data = {
      item: document.getElementById("editItem").value,
      quantity: document.getElementById("editQty").value,
      expiry: document.getElementById("editExpiry").value
    };

    try {
      const res = await fetch(`/edit-grocery/${id}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data)
      });
      const j = await res.json();
      if (res.ok) {
        // update row in table (client side)
        const row = document.querySelector(`tr[data-id="${id}"]`);
        if (row) {
          row.querySelector(".name").innerText = data.item;
          row.querySelector(".qty").innerText = data.quantity || '-';
          row.querySelector(".expiry").innerText = data.expiry || '-';
        }
        editModal.setAttribute("aria-hidden", "true");
      } else {
        alert(j.error || "Failed to update");
      }
    } catch (err) {
      console.error(err);
      alert("Network error");
    }
  });

  // Client-side search filter
  searchBox.addEventListener("input", () => {
    const q = searchBox.value.trim().toLowerCase();
    Array.from(itemsTable.rows).forEach(row => {
      const name = row.querySelector(".name").innerText.toLowerCase();
      const qty = row.querySelector(".qty").innerText.toLowerCase();
      const expiry = row.querySelector(".expiry").innerText.toLowerCase();
      const matches = name.includes(q) || qty.includes(q) || expiry.includes(q);
      row.style.display = matches ? "" : "none";
    });
  });

  // Confirm delete (for links)
  document.querySelectorAll(".delete-link").forEach(a => {
    a.addEventListener("click", (e) => {
      const ok = confirm("Delete this item? This action cannot be undone.");
      if (!ok) e.preventDefault();
    });
  });
});
