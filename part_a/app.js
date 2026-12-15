const DEFAULT_PRODUCT = "cold-brew-classic";
const KNOWN_PRODUCTS = new Set(["cold-brew-classic", "cold-brew-hazelnut"]);

function parseIsoDate(value) {
  if (typeof value !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(value.trim())) {
    return null;
  }
  const [y, m, d] = value.trim().split("-").map(Number);
  const dt = new Date(Date.UTC(y, m - 1, d));
  if (
    dt.getUTCFullYear() !== y ||
    dt.getUTCMonth() !== m - 1 ||
    dt.getUTCDate() !== d
  ) {
    return null;
  }
  return value.trim();
}

function getEffectiveToday() {
  const params = new URLSearchParams(window.location.search);
  const override = parseIsoDate(params.get("today"));
  if (override) {
    return override;
  }
  const now = new Date();
  const y = now.getFullYear();
  const m = String(now.getMonth() + 1).padStart(2, "0");
  const d = String(now.getDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}

function isOfferActive(offer, todayStr) {
  if (!offer || typeof offer.text !== "string" || !offer.text.trim()) {
    return false;
  }
  const start = parseIsoDate(offer.start);
  const end = parseIsoDate(offer.end);
  if (!start || !end || end < start) {
    return false;
  }
  return todayStr >= start && todayStr <= end;
}

async function initOfferBanner() {
  const banner = document.getElementById("offer-banner");
  const textEl = document.getElementById("offer-text");
  const codeEl = document.getElementById("offer-code");
  if (!banner || !textEl || !codeEl) {
    return;
  }

  try {
    const response = await fetch("config/offer.json");
    if (!response.ok) {
      return;
    }
    const offer = await response.json();
    const todayStr = getEffectiveToday();
    if (!isOfferActive(offer, todayStr)) {
      banner.hidden = true;
      return;
    }
    textEl.textContent = offer.text.trim();
    if (typeof offer.code === "string" && offer.code.trim()) {
      codeEl.textContent = offer.code.trim();
      codeEl.hidden = false;
    }
    banner.hidden = false;
  } catch {
    // Missing or malformed offer config leaves the banner hidden without crashing.
    banner.hidden = true;
  }
}

function getRequestedProductSlug() {
  const params = new URLSearchParams(window.location.search);
  const slug = (params.get("product") || DEFAULT_PRODUCT).trim();
  return KNOWN_PRODUCTS.has(slug) ? slug : null;
}

function calculateDiscountPercent(price, mrp) {
  if (!mrp || mrp <= price) {
    return 0;
  }
  return Math.round(((mrp - price) / mrp) * 100);
}

function highlightActiveNav(slug) {
  const navMap = {
    "cold-brew-classic": document.getElementById("nav-classic"),
    "cold-brew-hazelnut": document.getElementById("nav-hazelnut"),
  };
  Object.entries(navMap).forEach(([key, link]) => {
    if (link) {
      link.classList.toggle("active", key === slug);
    }
  });
}

function renderBenefits(benefits) {
  const list = document.getElementById("benefits-list");
  list.innerHTML = "";
  benefits.forEach((benefit) => {
    const item = document.createElement("li");
    item.className = "benefit-card";

    const title = document.createElement("h3");
    title.textContent = benefit.title;

    const detail = document.createElement("p");
    detail.textContent = benefit.detail;

    item.append(title, detail);
    list.appendChild(item);
  });
}

function renderServeSteps(steps) {
  const list = document.getElementById("serve-list");
  list.innerHTML = "";
  steps.forEach((step) => {
    const li = document.createElement("li");
    li.textContent = step;
    list.appendChild(li);
  });
}

function renderFaqAccordion(faqs) {
  const container = document.getElementById("faq-list");
  container.innerHTML = "";

  faqs.forEach((faq, index) => {
    const item = document.createElement("div");
    item.className = "faq-item";

    const button = document.createElement("button");
    button.type = "button";
    button.className = "faq-trigger";
    button.setAttribute("aria-expanded", "false");

    const questionSpan = document.createElement("span");
    questionSpan.textContent = faq.question;

    const iconSpan = document.createElement("span");
    iconSpan.textContent = "+";
    iconSpan.setAttribute("aria-hidden", "true");

    button.append(questionSpan, iconSpan);

    const answer = document.createElement("div");
    answer.className = "faq-answer";
    answer.id = `faq-answer-${index}`;
    answer.textContent = faq.answer;
    answer.hidden = true;
    button.setAttribute("aria-controls", answer.id);

    button.addEventListener("click", () => {
      const willOpen = answer.hidden;
      answer.hidden = !willOpen;
      button.setAttribute("aria-expanded", String(willOpen));
      iconSpan.textContent = willOpen ? "−" : "+";
    });

    item.append(button, answer);
    container.appendChild(item);
  });
}

function renderReviews(reviews) {
  const summary = document.getElementById("reviews-summary");
  summary.textContent = `${reviews.rating} / 5 (${reviews.count} reviews)`;

  const container = document.getElementById("reviews-list");
  container.innerHTML = "";
  reviews.items.forEach((review) => {
    const card = document.createElement("div");
    card.className = "review-card";

    const meta = document.createElement("div");
    meta.className = "review-meta";

    const author = document.createElement("span");
    author.textContent = review.author;

    const stars = document.createElement("span");
    stars.textContent = `${"★".repeat(review.rating)}${"☆".repeat(5 - review.rating)}`;

    const comment = document.createElement("p");
    comment.textContent = review.comment;

    meta.append(author, stars);
    card.append(meta, comment);
    container.appendChild(card);
  });
}

function renderProduct(product) {
  document.title = `${product.name} | Daily Brew`;

  const img = document.getElementById("product-image");
  img.src = product.image;
  img.alt = product.imageAlt;

  document.getElementById("product-pack").textContent = product.packInfo;
  document.getElementById("product-name").textContent = product.name;
  document.getElementById("product-tagline").textContent = product.tagline;

  const currency = product.currency || "Rs";
  document.getElementById("product-price").textContent = `${currency} ${product.price}`;

  const mrpEl = document.getElementById("product-mrp");
  const discountEl = document.getElementById("product-discount");
  const discount = calculateDiscountPercent(product.price, product.mrp);

  if (discount > 0) {
    mrpEl.textContent = `${currency} ${product.mrp}`;
    mrpEl.hidden = false;
    discountEl.textContent = `${discount}% OFF`;
    discountEl.hidden = false;
  } else {
    mrpEl.hidden = true;
    discountEl.hidden = true;
  }

  document.getElementById("product-ingredients").textContent = product.ingredients;
  renderBenefits(product.benefits);
  renderServeSteps(product.howToServe);
  renderFaqAccordion(product.faqs);
  renderReviews(product.reviews);

  const addButton = document.getElementById("add-to-cart");
  const feedback = document.getElementById("cart-feedback");
  addButton.onclick = () => {
    feedback.textContent = `Added "${product.name}" to your bag.`;
  };

  document.getElementById("status-message").textContent = "";
  document.getElementById("product-view").hidden = false;
}

async function initProductPage() {
  const statusEl = document.getElementById("status-message");
  const slug = getRequestedProductSlug();

  if (!slug) {
    statusEl.innerHTML =
      'Product not found. <a href="?product=cold-brew-classic">View Classic Cold Brew</a>.';
    return;
  }

  highlightActiveNav(slug);
  statusEl.textContent = "Loading product details...";

  try {
    const response = await fetch(`products/${slug}.json`);
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    const product = await response.json();
    renderProduct(product);
  } catch (err) {
    statusEl.textContent = `Could not load product data (${err.message}).`;
  }
}

initOfferBanner();
initProductPage();

