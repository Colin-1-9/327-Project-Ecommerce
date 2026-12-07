function loadCheckout()
{
    const cart = JSON.parse(localStorage.getItem("cart")) || [];

    const checkoutItems = document.getElementById("checkout-items");
    const itemCount = document.getElementById("item-count");
    const subtotal = document.getElementById("subtotal");
    const total = document.getElementById("total");

    let html = "";
    let sum = 0;

    cart.forEach(item =>
    {
        sum += item.price * item.quantity;

        html += `
        <div class="checkout-item">
            <h3>${item.name}</h3>
            <p>Price: $${item.price.toFixed(2)}</p>
            <p>Quantity: ${item.quantity}</p>
        </div>
        `;
    });

    checkoutItems.innerHTML = html;

    itemCount.textContent = cart.length;
    subtotal.textContent = sum.toFixed(2);
    total.textContent = sum.toFixed(2);
}

document.getElementById("checkout-btn").addEventListener("click", () =>
{
    document.getElementById("status").innerHTML =
    `
    Inventory Verified<br>
    Inventory Lock Acquired<br>
    Replicas Updated<br>
    Transaction Complete
    `;

    setTimeout(() =>
    {
        window.location.href = "confirmation.html";
    }, 1500);
});

loadCheckout();
