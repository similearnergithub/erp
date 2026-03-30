let products = [];

async function getToken() {
  const response = await fetch('/auth/token');
  if (!response.ok) {
    window.location.href = '/login';
    return null;
  }
  const data = await response.json();
  return data.access_token;
}

async function loadDropdowns() {
  try {
    const token = await getToken();
    if (!token) return;

    const [vendorsRes, productsRes] = await Promise.all([
      fetch('/api/vendors', { headers: { Authorization: `Bearer ${token}` } }),
      fetch('/api/products', { headers: { Authorization: `Bearer ${token}` } }),
    ]);

    if (!vendorsRes.ok || !productsRes.ok) {
      document.getElementById('formMessage').textContent = 'Failed to load vendors/products.';
      return;
    }

    const vendors = await vendorsRes.json();
    products = await productsRes.json();

    if (!vendors.length || !products.length) {
      document.getElementById('formMessage').textContent = 'Add at least one vendor and product first.';
      return;
    }

    const vendorSelect = document.getElementById('vendorSelect');
    vendorSelect.innerHTML = vendors.map(v => `<option value="${v.id}">${v.name}</option>`).join('');

    addRow();
  } catch (_) {
    document.getElementById('formMessage').textContent = 'Network error while loading form data.';
  }
}

function productOptions() {
  return products.map(p => `<option value="${p.id}">${p.name} (${p.sku})</option>`).join('');
}

function addRow() {
  const tbody = document.getElementById('itemsBody');
  const tr = document.createElement('tr');
  tr.innerHTML = `
    <td><select class="form-select product-select">${productOptions()}</select></td>
    <td><input type="number" min="1" value="1" class="form-control qty-input" /></td>
    <td class="unit-price">0.00</td>
    <td class="line-total">0.00</td>
    <td>
      <button type="button" class="btn btn-sm btn-outline-secondary ai-btn">Auto-Description</button>
      <div class="small text-muted mt-1 ai-text"></div>
    </td>
    <td><button type="button" class="btn btn-sm btn-outline-danger remove-btn">X</button></td>
  `;
  tbody.appendChild(tr);
  bindRowEvents(tr);
  updateTotals();
}

function bindRowEvents(row) {
  row.querySelector('.product-select').addEventListener('change', updateTotals);
  row.querySelector('.qty-input').addEventListener('input', updateTotals);
  row.querySelector('.remove-btn').addEventListener('click', () => {
    const totalRows = document.querySelectorAll('#itemsBody tr').length;
    if (totalRows <= 1) {
      document.getElementById('formMessage').textContent = 'At least one item row is required.';
      return;
    }
    row.remove();
    updateTotals();
  });
  row.querySelector('.ai-btn').addEventListener('click', () => autoDescription(row));
}

async function autoDescription(row) {
  const token = await getToken();
  if (!token) return;

  const productId = Number(row.querySelector('.product-select').value);
  const product = products.find(p => p.id === productId);
  const response = await fetch('/api/products/auto-description', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({ name: product.name, category: product.category }),
  });

  const textEl = row.querySelector('.ai-text');
  if (!response.ok) {
    textEl.textContent = 'Description failed.';
    return;
  }

  const data = await response.json();
  textEl.textContent = data.description;
}

function updateTotals() {
  let subtotal = 0;
  document.querySelectorAll('#itemsBody tr').forEach((row) => {
    const productId = Number(row.querySelector('.product-select').value);
    const qty = Number(row.querySelector('.qty-input').value || 0);
    const product = products.find((p) => p.id === productId);
    const unit = product ? Number(product.unit_price) : 0;
    const line = unit * qty;

    row.querySelector('.unit-price').textContent = unit.toFixed(2);
    row.querySelector('.line-total').textContent = line.toFixed(2);
    subtotal += line;
  });

  const tax = subtotal * 0.05;
  const total = subtotal + tax;

  document.getElementById('subtotalLabel').textContent = subtotal.toFixed(2);
  document.getElementById('taxLabel').textContent = tax.toFixed(2);
  document.getElementById('totalLabel').textContent = total.toFixed(2);
}

async function submitForm(event) {
  event.preventDefault();
  const msg = document.getElementById('formMessage');
  try {
    const token = await getToken();
    if (!token) return;

    const payload = {
      reference_no: document.getElementById('referenceNo').value.trim(),
      vendor_id: Number(document.getElementById('vendorSelect').value),
      status: document.getElementById('statusSelect').value,
      items: Array.from(document.querySelectorAll('#itemsBody tr')).map((row) => ({
        product_id: Number(row.querySelector('.product-select').value),
        quantity: Number(row.querySelector('.qty-input').value),
      })),
    };

    const response = await fetch('/api/purchase-orders', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const err = await response.json();
      msg.textContent = err.detail || 'Failed to create PO.';
      msg.classList.add('text-danger');
      return;
    }

    msg.textContent = 'Purchase order created successfully.';
    msg.classList.remove('text-danger');
    setTimeout(() => {
      window.location.href = '/';
    }, 600);
  } catch (_) {
    msg.textContent = 'Network error while creating purchase order.';
    msg.classList.add('text-danger');
  }
}

document.getElementById('addRowBtn').addEventListener('click', addRow);
document.getElementById('poForm').addEventListener('submit', submitForm);
loadDropdowns();
