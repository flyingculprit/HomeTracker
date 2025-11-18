document.addEventListener("DOMContentLoaded", () => {
  
  const addModal = document.getElementById("addModal");
  const editModal = document.getElementById("editModal");

  document.getElementById("openAdd").onclick = () =>
    addModal.setAttribute("aria-hidden", "false");

  document.getElementById("closeAdd").onclick = () =>
    addModal.setAttribute("aria-hidden", "true");

  document.getElementById("closeEdit").onclick = () =>
    editModal.setAttribute("aria-hidden", "true");

  // Edit buttons
  document.querySelectorAll(".edit-btn").forEach(btn => {
    btn.onclick = e => {
      const row = e.target.closest("tr");

      document.getElementById("editId").value = row.dataset.id;
      document.getElementById("editName").value = row.querySelector(".name").innerText.trim();
      document.getElementById("editQty").value = row.querySelector(".qty").innerText.trim();

      editModal.setAttribute("aria-hidden", "false");
    };
  });

  // Edit submit
  document.getElementById("editForm").onsubmit = async e => {
    e.preventDefault();

    const id = document.getElementById("editId").value;
    const data = {
      item: document.getElementById("editName").value,
      qty: document.getElementById("editQty").value
    };

    const res = await fetch(`/edit-ration/${id}`, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(data)
    });

    if (res.ok) {
      const row = document.querySelector(`tr[data-id="${id}"]`);
      row.querySelector(".name").innerText = data.item;
      row.querySelector(".qty").innerText = data.qty;
      editModal.setAttribute("aria-hidden", "true");
    } else {
      alert("Update failed");
    }
  };

  // Search
  document.getElementById("searchBox").oninput = e => {
    const q = e.target.value.toLowerCase();

    document.querySelectorAll("#itemsTable tbody tr").forEach(row => {
      const name = row.querySelector(".name").innerText.toLowerCase();
      const qty = row.querySelector(".qty").innerText.toLowerCase();

      row.style.display = name.includes(q) || qty.includes(q) ? "" : "none";
    });
  };

  // Confirm delete
  document.querySelectorAll(".delete-link").forEach(a => {
    a.onclick = e => {
      if (!confirm("Delete this item?")) e.preventDefault();
    };
  });

});
