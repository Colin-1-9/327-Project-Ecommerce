function loadConfirmation() {
    const order = JSON.parse(localStorage.getItem("lastOrder") || "null");
    const orderItems = document.getElementById("order-items");
    const total = document.getElementById("total");
    if (!order) {
        document.querySelector(".confirmation-card h2").textContent = "No completed order found";
        document.querySelector(".confirmation-card p").textContent = "Return to the catalogue and complete checkout first.";
        document.getElementById("order-status").textContent = "Not completed";
        orderItems.innerHTML = "";
        total.textContent = "0.00";
        return;
    }
    document.getElementById("transaction-id").textContent = order.transaction_id;
    document.getElementById("order-status").textContent = "Completed";
    orderItems.innerHTML = order.items.map(item => `<div><p>${item.name} x${item.quantity} - $${item.line_total.toFixed(2)}</p></div>`).join("");
    total.textContent = Number(order.total).toFixed(2);
    const summary = document.querySelector(".system-summary");
    summary.innerHTML = `<h3>System Status</h3><p>Inventory updated ✓</p><p>Primary: ${order.primary}</p><p>Replicas synchronized: ${order.replicas_synchronized.join(", ") || "None"}</p><p>Transaction committed ✓</p>`;
}
loadConfirmation();
