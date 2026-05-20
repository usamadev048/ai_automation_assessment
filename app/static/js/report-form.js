(function () {
  const layout = document.querySelector('.report-layout');
  if (!layout) return;

  const reportId = layout.dataset.reportId;
  const readonly = layout.dataset.readonly === 'true';

  function formatMoney(n) {
    return '$' + Number(n).toLocaleString('en-US', { maximumFractionDigits: 0 });
  }

  function updateTotals(totals) {
    document.getElementById('total-excess').textContent = formatMoney(totals.sacs.excess);
    document.getElementById('total-target').textContent = formatMoney(totals.sacs.private_reserve_target);
    document.getElementById('total-c1').textContent = formatMoney(totals.tcc.client1_retirement_total);
    document.getElementById('total-c2').textContent = formatMoney(totals.tcc.client2_retirement_total);
    document.getElementById('total-nonret').textContent = formatMoney(totals.tcc.non_retirement_total);
    document.getElementById('total-trust').textContent = formatMoney(totals.tcc.trust_value);
    document.getElementById('total-grand').textContent = formatMoney(totals.tcc.grand_total_net_worth);
    document.getElementById('total-liab').textContent = formatMoney(totals.tcc.liabilities_total);
  }

  async function saveField(payload) {
    const res = await fetch(`/api/reports/${reportId}/balances`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (data.totals) updateTotals(data.totals);
    return data;
  }

  function markIncomplete(input) {
    if (!input.classList.contains('required-field')) return;
    const empty = input.value === '' || input.value === null;
    input.classList.toggle('incomplete', empty);
  }

  document.querySelectorAll('.balance-input').forEach((input) => {
    markIncomplete(input);

    if (readonly) return;

    let debounce;
    input.addEventListener('input', () => {
      markIncomplete(input);
      clearTimeout(debounce);
      debounce = setTimeout(async () => {
        const accountId = input.dataset.accountId;
        const fieldKey = input.dataset.fieldKey || input.dataset.field;
        const payload = { amount: input.value };
        if (accountId) {
          payload.account_id = parseInt(accountId, 10);
        } else if (fieldKey) {
          payload.field_key = fieldKey;
        } else if (input.id === 'monthly_inflow') {
          payload.monthly_inflow = input.value;
        } else if (input.id === 'monthly_outflow') {
          payload.monthly_outflow = input.value;
        }
        await saveField(payload);
      }, 400);
    });
  });

  document.querySelectorAll('.use-last').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const targetId = btn.dataset.target;
      const input = document.getElementById(targetId);
      if (!input) return;
      input.value = btn.dataset.value;
      markIncomplete(input);
      const accountId = input.dataset.accountId;
      const fieldKey = input.dataset.fieldKey;
      const payload = { amount: input.value };
      if (accountId) payload.account_id = parseInt(accountId, 10);
      else if (fieldKey) payload.field_key = fieldKey;
      await saveField(payload);
    });
  });

  document.getElementById('complete-form')?.addEventListener('submit', (e) => {
    const incomplete = document.querySelectorAll('.required-field.incomplete');
    if (incomplete.length > 0) {
      e.preventDefault();
      alert('Please fill in all required fields before completing the report.');
      incomplete[0].focus();
    }
  });
})();
