async function loadCheckout() {
    const cart = JSON.parse(localStorage.getItem("cart")) || [];
    const checkoutItems = document.getElementById("checkout-items");
    const itemCount = document.getElementById("item-count");
    const subtotal = document.getElementById("subtotal");
    const total = document.getElementById("total");
    let sum = 0;
    checkoutItems.innerHTML = cart.map(item => {
        const line = item.price * item.quantity;
        sum += line;
        return `<div class="checkout-item"><h3>${item.name}</h3><p>Price: $${item.price.toFixed(2)}</p><p>Quantity: ${item.quantity}</p></div>`;
    }).join("");
    itemCount.textContent = cart.reduce((n, item) => n + item.quantity, 0);
    subtotal.textContent = sum.toFixed(2);
    total.textContent = sum.toFixed(2);
    document.getElementById("checkout-btn").disabled = cart.length === 0;
    if (cart.length === 0) document.getElementById("status").textContent = "Your cart is empty.";
}

document.getElementById("checkout-btn").addEventListener("click", async () => {
    const button = document.getElementById("checkout-btn");
    const status = document.getElementById("status");
    const cart = JSON.parse(localStorage.getItem("cart")) || [];
    if (!cart.length) return;
    button.disabled = true;
    status.textContent = "Requesting inventory lock and validating stock...";
    const transactionId = (window.crypto && crypto.randomUUID) ? crypto.randomUUID() : `TX-${Date.now()}`;
    try {
        const response = await fetch("/api/checkout", {
            method: "POST", headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ transaction_id: transactionId, items: cart.map(i => ({ name: i.name, quantity: i.quantity })) })
        });
        const responseText = await response.text();

        console.log("HTTP status:", response.status);
        console.log("Backend response:", responseText);

        let result;

        try {
            result = JSON.parse(responseText);
        } catch (error) {
            throw new Error(
                `Backend returned invalid JSON (HTTP ${response.status}): ${responseText || "Empty response"}`
            );
        }
        if (!response.ok || !result.success) throw new Error(result.error || "Checkout failed.");
        localStorage.setItem("lastOrder", JSON.stringify(result));
        localStorage.removeItem("cart");
        status.textContent = `Transaction committed. Inventory replicated to: ${result.replicas_synchronized.join(", ") || "no online backups"}.`;
        setTimeout(() => { window.location.href = "confirmation.html"; }, 700);
    } catch (error) {
        status.textContent = `Checkout failed: ${error.message}`;
        button.disabled = false;
    }
});

loadCheckout();
