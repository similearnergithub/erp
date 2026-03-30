async function getToken() {
  const response = await fetch('/auth/token');
  if (!response.ok) {
    window.location.href = '/login';
    return null;
  }
  const data = await response.json();
  return data.access_token;
}

async function loadOrders() {
  const token = await getToken();
  if (!token) return;

  const tableBody = document.getElementById('poTableBody');
  const message = document.getElementById('dashboardMessage');

  const response = await fetch('/api/purchase-orders', {
    headers: { Authorization: `Bearer ${token}` },
  });

  if (!response.ok) {
    message.textContent = 'Failed to load purchase orders.';
    return;
  }

  const rows = await response.json();
  if (!rows.length) {
    message.textContent = 'No purchase orders found. Create your first PO.';
    return;
  }

  tableBody.innerHTML = rows
    .map(
      (row) => `
      <tr>
        <td>${row.id}</td>
        <td>${row.reference_no}</td>
        <td>${row.vendor_name}</td>
        <td>${row.status}</td>
        <td class="text-end">${Number(row.total_amount).toFixed(2)}</td>
      </tr>
    `
    )
    .join('');

  message.textContent = `${rows.length} purchase order(s) loaded.`;
}

async function logout() {
  await fetch('/auth/logout', { method: 'POST' });
  window.location.href = '/login';
}

document.getElementById('logoutBtn').addEventListener('click', logout);
loadOrders();
