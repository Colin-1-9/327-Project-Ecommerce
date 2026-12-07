function addToCart(name, price)
{
    let cart = JSON.parse(localStorage.getItem("cart")) || [];

    let existing = cart.find(item => item.name === name);

    if (existing)
    {
        existing.quantity++;
    }
    else
    {
        cart.push({
            name: name,
            price: price,
            quantity: 1
        });
    }

    localStorage.setItem("cart", JSON.stringify(cart));

    alert(name + " added to cart!");
}

function renderCart()
{
    const cart = JSON.parse(localStorage.getItem("cart")) || [];

    const cartItems = document.getElementById("cart-items");
    const itemCount = document.getElementById("item-count");
    const subtotal = document.getElementById("subtotal");
    const total = document.getElementById("total");

    let html = "";
    let sum = 0;

    cart.forEach((item, index) =>
    {
        sum += item.price * item.quantity;

        html += `
        <div class="cart-item">
            <h3>${item.name}</h3>
            <p>Price: $${item.price.toFixed(2)}</p>
            <p>Quantity: ${item.quantity}</p>

            <button onclick="removeFromCart(${index})">
                Remove
            </button>
        </div>
        `;
    });

    cartItems.innerHTML = html;

    itemCount.textContent = cart.length;
    subtotal.textContent = sum.toFixed(2);
    total.textContent = sum.toFixed(2);
}

function removeFromCart(index)
{
    let cart = JSON.parse(localStorage.getItem("cart")) || [];

    cart.splice(index, 1);

    localStorage.setItem("cart", JSON.stringify(cart));

    renderCart();
}

renderCart();

let total = 0;

cart.forEach(item =>
{
    total += item.price * item.quantity;
});

document.getElementById("total").textContent =
    "$" + total.toFixed(2);

addToCart()
renderCart()
