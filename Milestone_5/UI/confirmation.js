function loadConfirmation()
{
    const cart = JSON.parse(localStorage.getItem("cart")) || [];

    const orderItems = document.getElementById("order-items");
    const total = document.getElementById("total");

    let html = "";
    let orderTotal = 0;

    cart.forEach(item =>
    {
        const itemTotal =
            item.price * item.quantity;

        orderTotal += itemTotal;

        html += `
        <div>
            <p>
                ${item.name}
                x${item.quantity}
                - $${itemTotal.toFixed(2)}
            </p>
        </div>
        `;
    });

    orderItems.innerHTML = html;

    total.textContent =
        orderTotal.toFixed(2);
}

loadConfirmation();
