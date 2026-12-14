const app = document.getElementById("app");

// ?product=hazelnut loads data/hazelnut.json. Only safe names are allowed.
const asked = new URLSearchParams(location.search).get("product") || "classic";
const productFile = /^[a-z0-9-]+$/.test(asked) ? asked : "classic";

const rupee = (n) => "₹" + n.toLocaleString("en-IN");

function esc(s) {                       // stops text from being read as HTML
  const d = document.createElement("div");
  d.textContent = s;
  return d.innerHTML;
}

async function loadJSON(path) {
  const r = await fetch(path);
  if (!r.ok) throw new Error("Could not load " + path);
  return r.json();
}

function showOffer(offer) {
  const banner = document.getElementById("offer-banner");
  if (!offer.enabled) return;
  const now = new Date();
  const start = new Date(offer.start + "T00:00:00");
  const end = new Date(offer.end + "T23:59:59");   // the end day counts fully
  if (now >= start && now <= end) {
    banner.textContent = offer.message;
    banner.hidden = false;
  }
}

function stars(n) {
  const full = Math.round(n);
  return "★".repeat(full) + "☆".repeat(5 - full);
}

function renderProduct(p) {
  const discount = Math.round((1 - p.price / p.mrp) * 100);
  const perBottle = Math.round(p.price / p.bottles);     // price of one bottle inside the pack
  const saving = p.single_price - perBottle;             // saved per bottle vs buying one bottle
  document.title = p.name + " | Daily Brew";
  document.documentElement.style.setProperty("--accent", p.accent);

  app.innerHTML = `
    <section class="hero">
      <h1>${esc(p.name)}</h1>
      <p class="variant">${esc(p.variant)}</p>
      <p class="tagline">${esc(p.tagline)}</p>
      <div class="price">
        <span class="now">${rupee(p.price)}</span>
        <s class="mrp">${rupee(p.mrp)}</s>
        <span class="off">${discount}% off</span>
      </div>
      <p class="bottle-note">${rupee(perBottle)} per bottle in the pack${saving > 0 ? ` (save ${rupee(saving)} per bottle)` : ""}. Single bottle: ${rupee(p.single_price)}</p>
      <button class="buy" type="button">Add to cart</button>
    </section>

    <section>
      <h2>Why you'll love it</h2>
      <ul>${p.benefits.map((b) => `<li>${esc(b)}</li>`).join("")}</ul>
    </section>

    <section>
      <h2>Ingredients</h2>
      <p>${esc(p.ingredients)}</p>
    </section>

    <section>
      <h2>How to serve</h2>
      <ol>${p.how_to_serve.map((s) => `<li>${esc(s)}</li>`).join("")}</ol>
    </section>

    <section id="faq">
      <h2>FAQs</h2>
      ${p.faqs.map((f) => `<details><summary>${esc(f.q)}</summary><p>${esc(f.a)}</p></details>`).join("")}
    </section>

    <section id="reviews">
      <h2>Reviews</h2>
      <p class="rating">${stars(p.reviews.rating)} ${p.reviews.rating} (${p.reviews.count} reviews)</p>
      ${p.reviews.items.map((r) => `
        <article class="review">
          <p class="stars">${stars(r.rating)}</p>
          <p>${esc(r.text)}</p>
          <p class="who">${esc(r.name)}</p>
        </article>`).join("")}
    </section>`;
}

async function init() {
  try {
    const [product, offer] = await Promise.all([
      loadJSON(`data/${productFile}.json`),
      loadJSON("config/offer.json"),
    ]);
    renderProduct(product);
    showOffer(offer);
  } catch (e) {
    app.innerHTML = `<p class="error">Sorry, this product could not be loaded.</p>`;
    console.error(e);
  }
}

init();