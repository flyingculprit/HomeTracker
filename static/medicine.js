document.addEventListener("DOMContentLoaded", () => {

  const addModal = document.getElementById("addModal");
  const editModal = document.getElementById("editModal");
  const openAdd = document.getElementById("openAdd");
  const closeAdd = document.getElementById("closeAdd");
  const closeEdit = document.getElementById("closeEdit");
  const searchBox = document.getElementById("searchBox");
  const tableBody = document.querySelector("#itemsTable tbody");

  // Open Add Modal
  openAdd.addEventListener("click", () => {
    addModal.setAttribute("aria-hidden","false");
  });
  closeAdd.addEventListener("click", () => {
    addModal.setAttribute("aria-hidden","true");
  });

  // Open Edit Modal
  document.querySelectorAll(".edit-btn").forEach(btn => {
    btn.addEventListener("click", (e) => {
      const row = e.target.closest("tr");
      const id = row.dataset.id;
      const name = row.querySelector(".name").innerText.trim();
      const qty = row.querySelector(".qty").innerText.trim();
      const expiry = row.querySelector(".expiry").innerText.trim();

      document.getElementById("editId").value = id;
      document.getElementById("editName").value = name;
      document.getElementById("editStock").value = qty === '-' ? '' : qty;
      document.getElementById("editExpiry").value = expiry === '-' ? '' : expiry;

      editModal.setAttribute("aria-hidden","false");
    });
  });

  closeEdit.addEventListener("click", () => {
    editModal.setAttribute("aria-hidden","true");
  });

  // Edit submit (AJAX)
  document.getElementById("editForm").addEventListener("submit", async (e) => {
    e.preventDefault();

    const id = document.getElementById("editId").value;

    const data = {
      name : document.getElementById("editName").value,
      stock: document.getElementById("editStock").value,
      expiry: document.getElementById("editExpiry").value
    };

    const res = await fetch(`/edit-medicine/${id}`, {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify(data)
    });

    if(res.ok) {
      // Update UI
      const row = document.querySelector(`tr[data-id="${id}"]`);
      row.querySelector(".name").innerText = data.name;
      row.querySelector(".qty").innerText = data.stock || "-";
      row.querySelector(".expiry").innerText = data.expiry || "-";

      editModal.setAttribute("aria-hidden","true");
    } else {
      alert("Failed to update medicine");
    }
  });

  // Search filter
  searchBox.addEventListener("input", () => {
    const q = searchBox.value.toLowerCase();

    Array.from(tableBody.rows).forEach(row => {
      const name = row.querySelector(".name").innerText.toLowerCase();
      const qty = row.querySelector(".qty").innerText.toLowerCase();
      const expiry = row.querySelector(".expiry").innerText.toLowerCase();

      row.style.display =
        name.includes(q) || qty.includes(q) || expiry.includes(q)
        ? ""
        : "none";
    });
  });

  // Confirm delete
  document.querySelectorAll(".delete-link").forEach(a => {
    a.addEventListener("click", (e) => {
      if(!confirm("Delete this medicine?")) {
        e.preventDefault();
      }
    });
  });

});
