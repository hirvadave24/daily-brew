const BAG_STORAGE_KEY = "daily_brew_bag_v1";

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
    if (!isOfferActive(offer, getEffectiveToday())) {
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
    banner.hidden = true;
  }
}

function calculateDiscountPercent(price, mrp) {
  if (!mrp || mrp <= price) {
    return 0;
  }
  return Math.round(((mrp - price) / mrp) * 100);
}

function loadBag() {
  try {
    const raw = localStorage.getItem(BAG_STORAGE_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

function saveBag(bag) {
  localStorage.setItem(BAG_STORAGE_KEY, JSON.stringify(bag));
}

function showToast(message) {
  const toast = document.getElementById("toast");
  if (!toast) {
    return;
  }
  toast.textContent = message;
  toast.hidden = false;
  clearTimeout(showToast._timer);
  showToast._timer = setTimeout(() => {
    toast.hidden = true;
  }, 2400);
}

function renderBagUI() {
  const bag = loadBag();
  const countEl = document.getElementById("bag-count");
  const itemsEl = document.getElementById("bag-items");
  const subtotalEl = document.getElementById("bag-subtotal");

  const totalQty = bag.reduce((sum, item) => sum + item.qty, 0);
  const subtotal = bag.reduce((sum, item) => sum + item.price * item.qty, 0);

  if (countEl) {
    countEl.textContent = String(totalQty);
  }
  if (subtotalEl) {
    subtotalEl.textContent = `₹${subtotal}`;
  }
  if (!itemsEl) {
    return;
  }

  itemsEl.innerHTML = "";
  if (bag.length === 0) {
    const empty = document.createElement("p");
    empty.className = "status-message";
    empty.textContent = "Your bag is empty. Add a cold brew pack to get started.";
    itemsEl.appendChild(empty);
    return;
  }

  bag.forEach((item) => {
    const row = document.createElement("div");
    row.className = "bag-item";

    const info = document.createElement("div");
    const title = document.createElement("div");
    title.className = "bag-item-title";
    title.textContent = item.name;

    const meta = document.createElement("div");
    meta.className = "bag-item-meta";
    meta.textContent = `Qty ${item.qty} × ₹${item.price}`;

    info.append(title, meta);

    const removeBtn = document.createElement("button");
    removeBtn.type = "button";
    removeBtn.className = "bag-remove";
    removeBtn.textContent = "Remove";
    removeBtn.addEventListener("click", () => {
      const updated = loadBag().filter((x) => x.slug !== item.slug);
      saveBag(updated);
      renderBagUI();
    });

    row.append(info, removeBtn);
    itemsEl.appendChild(row);
  });
}

function addToBag(product, qty = 1) {
  const bag = loadBag();
  const existing = bag.find((item) => item.slug === product.slug);
  if (existing) {
    existing.qty += qty;
  } else {
    bag.push({
      slug: product.slug,
      name: product.name,
      price: product.price,
      qty,
    });
  }
  saveBag(bag);
  renderBagUI();
  showToast(`Added ${qty} × ${product.name} to bag`);
}

function initBagDrawer() {
  const drawer = document.getElementById("bag-drawer");
  const toggleBtn = document.getElementById("bag-toggle");
  const closeBtn = document.getElementById("bag-close");
  const backdrop = document.getElementById("bag-backdrop");
  if (!drawer || !toggleBtn) {
    return;
  }

  const openDrawer = () => {
    renderBagUI();
    drawer.hidden = false;
  };
  const closeDrawer = () => {
    drawer.hidden = true;
  };

  toggleBtn.addEventListener("click", openDrawer);
  if (closeBtn) closeBtn.addEventListener("click", closeDrawer);
  if (backdrop) backdrop.addEventListener("click", closeDrawer);
  renderBagUI();
}

function createProductCard(product) {
  const card = document.createElement("article");
  card.className = "product-card";

  const detailUrl = `product.html?product=${encodeURIComponent(product.slug)}`;

  const mediaLink = document.createElement("a");
  mediaLink.className = "card-media-link";
  mediaLink.href = detailUrl;
  const img = document.createElement("img");
  img.src = product.image;
  img.alt = product.imageAlt;
  mediaLink.appendChild(img);

  const titleLink = document.createElement("a");
  titleLink.className = "card-title-link";
  titleLink.href = detailUrl;
  const title = document.createElement("h3");
  title.textContent = product.name;
  titleLink.appendChild(title);

  const desc = document.createElement("p");
  desc.className = "card-desc";
  desc.textContent = product.tagline;

  const priceRow = document.createElement("div");
  priceRow.className = "price-row";
  const price = document.createElement("span");
  price.className = "price";
  price.textContent = `₹${product.price}`;
  priceRow.appendChild(price);

  const discount = calculateDiscountPercent(product.price, product.mrp);
  if (discount > 0) {
    const mrp = document.createElement("span");
    mrp.className = "mrp";
    mrp.textContent = `₹${product.mrp}`;
    const badge = document.createElement("span");
    badge.className = "discount-badge";
    badge.textContent = `${discount}% OFF`;
    priceRow.append(mrp, badge);
  }

  const actions = document.createElement("div");
  actions.className = "card-actions";

  const viewBtn = document.createElement("a");
  viewBtn.className = "btn btn-secondary";
  viewBtn.href = detailUrl;
  viewBtn.textContent = "View Details";

  const addBtn = document.createElement("button");
  addBtn.type = "button";
  addBtn.className = "btn btn-primary";
  addBtn.textContent = "Add to Bag";
  addBtn.addEventListener("click", () => addToBag(product, 1));

  actions.append(viewBtn, addBtn);
  card.append(mediaLink, titleLink, desc, priceRow, actions);
  return card;
}

async function initHomePage() {
  const statusEl = document.getElementById("catalogue-status");
  const gridEl = document.getElementById("product-grid");
  if (!gridEl) {
    return;
  }

  statusEl.textContent = "Loading collection...";
  try {
    const indexRes = await fetch("products/index.json");
    if (!indexRes.ok) {
      throw new Error(`HTTP ${indexRes.status}`);
    }
    const slugs = await indexRes.json();
    const products = await Promise.all(
      slugs.map(async (slug) => {
        const res = await fetch(`products/${slug}.json`);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
    );

    statusEl.textContent = "";
    gridEl.innerHTML = "";
    products.forEach((product) => gridEl.appendChild(createProductCard(product)));
  } catch (err) {
    statusEl.textContent = `Could not load products (${err.message}).`;
  }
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

    const qSpan = document.createElement("span");
    qSpan.textContent = faq.question;
    const iconSpan = document.createElement("span");
    iconSpan.textContent = "+";
    iconSpan.setAttribute("aria-hidden", "true");
    button.append(qSpan, iconSpan);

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
  document.getElementById("reviews-summary").textContent =
    `${reviews.rating} / 5 (${reviews.count} reviews)`;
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

function renderProductDetail(product) {
  document.title = `${product.name} | Daily Brew`;
  const img = document.getElementById("product-image");
  img.src = product.image;
  img.alt = product.imageAlt;

  document.getElementById("product-pack").textContent = product.packInfo;
  document.getElementById("product-name").textContent = product.name;
  document.getElementById("product-tagline").textContent = product.tagline;
  document.getElementById("product-price").textContent = `₹${product.price}`;

  const mrpEl = document.getElementById("product-mrp");
  const discountEl = document.getElementById("product-discount");
  const discount = calculateDiscountPercent(product.price, product.mrp);
  if (discount > 0) {
    mrpEl.textContent = `₹${product.mrp}`;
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

  let qty = 1;
  const qtyEl = document.getElementById("qty-value");
  const minusBtn = document.getElementById("qty-minus");
  const plusBtn = document.getElementById("qty-plus");
  const addBtn = document.getElementById("add-to-cart");
  const feedbackEl = document.getElementById("cart-feedback");

  minusBtn.onclick = () => {
    if (qty > 1) {
      qty -= 1;
      qtyEl.textContent = String(qty);
    }
  };
  plusBtn.onclick = () => {
    qty += 1;
    qtyEl.textContent = String(qty);
  };
  addBtn.onclick = () => {
    addToBag(product, qty);
    feedbackEl.textContent = `Added ${qty} × "${product.name}" to your bag.`;
  };

  document.getElementById("status-message").textContent = "";
  document.getElementById("product-view").hidden = false;
}

async function initDetailPage() {
  const statusEl = document.getElementById("status-message");
  const params = new URLSearchParams(window.location.search);
  const slug = (params.get("product") || "cold-brew-classic").trim();

  statusEl.textContent = "Loading product details...";
  try {
    const indexRes = await fetch("products/index.json");
    const validSlugs = indexRes.ok ? await indexRes.json() : [];
    if (!validSlugs.includes(slug)) {
      statusEl.innerHTML =
        'Product not found. <a href="index.html#collection">Back to Products</a>.';
      return;
    }
    const res = await fetch(`products/${slug}.json`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const product = await res.json();
    renderProductDetail(product);
  } catch (err) {
    statusEl.textContent = `Could not load product (${err.message}).`;
  }
}

initOfferBanner();
initBagDrawer();
initChatWidget();
if (document.body.dataset.page === "home") {
  initHomePage();
} else if (document.body.dataset.page === "detail") {
  initDetailPage();
}

function initChatWidget() {
  const CHAT_KEY = "daily_brew_chat_v1";
  const WELCOME = "Hey! I'm Brew Buddy. How can I help you today?";
  const fab = document.getElementById("chat-fab");
  const win = document.getElementById("chat-window");
  const closeBtn = document.getElementById("chat-close");
  const messagesEl = document.getElementById("chat-messages");
  const typingEl = document.getElementById("chat-typing");
  const form = document.getElementById("chat-form");
  const input = document.getElementById("chat-input");
  const sendBtn = document.getElementById("chat-send");
  if (!fab || !win || !messagesEl || !form) return;

  const loadHistory = () => {
    try {
      const saved = sessionStorage.getItem(CHAT_KEY);
      return saved ? JSON.parse(saved) : [{ role: "bot", text: WELCOME }];
    } catch {
      return [{ role: "bot", text: WELCOME }];
    }
  };

  const saveHistory = (items) => {
    sessionStorage.setItem(CHAT_KEY, JSON.stringify(items));
  };

  const renderMessages = (items) => {
    messagesEl.innerHTML = "";
    items.forEach((msg) => {
      const bubble = document.createElement("div");
      bubble.className = `chat-bubble ${msg.role}`;
      bubble.textContent = msg.text;
      messagesEl.appendChild(bubble);
    });
    messagesEl.scrollTop = messagesEl.scrollHeight;
  };

  let history = loadHistory();
  renderMessages(history);

  fab.addEventListener("click", () => {
    win.hidden = !win.hidden;
    if (!win.hidden) input.focus();
  });
  closeBtn.addEventListener("click", () => {
    win.hidden = true;
  });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const question = input.value.trim();
    if (!question) return;

    history.push({ role: "user", text: question });
    saveHistory(history);
    renderMessages(history);
    input.value = "";
    sendBtn.disabled = true;
    typingEl.hidden = false;

    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
      history.push({ role: "bot", text: data.answer });
    } catch {
      history.push({
        role: "bot",
        text: "Sorry, I couldn't reach Brew Buddy right now. Please make sure serve.py is running and try again.",
      });
    } finally {
      typingEl.hidden = true;
      sendBtn.disabled = false;
      saveHistory(history);
      renderMessages(history);
    }
  });
}
